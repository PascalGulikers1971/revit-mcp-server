# -*- coding: UTF-8 -*-
"""Revision listing and creation routes for Revit."""

import json
import logging

from pyrevit import routes, DB
from System.Collections.Generic import List

from utils import get_element_id_value, sanitize_string, suppress_warnings
from revit_mcp.revision_utils import STRING_TYPES, validate_revision_date

logger = logging.getLogger(__name__)


def _revision_sheets(doc, revisions, sheets):
    """Map revision IDs to sheets using additional revisions and clouds."""
    revision_ids = set(get_element_id_value(revision.Id) for revision in revisions)
    sheet_by_id = dict((get_element_id_value(sheet.Id), sheet) for sheet in sheets)
    assigned = dict((revision_id, set()) for revision_id in revision_ids)

    for sheet in sheets:
        try:
            for revision_id in sheet.GetAdditionalRevisionIds():
                revision_key = get_element_id_value(revision_id)
                if revision_key in assigned:
                    assigned[revision_key].add(get_element_id_value(sheet.Id))
        except Exception:
            logger.debug(
                "Could not read additional revisions for sheet %s", sheet.SheetNumber
            )

    view_to_sheets = {}
    for sheet in sheets:
        try:
            for viewport in DB.FilteredElementCollector(doc, sheet.Id).OfClass(DB.Viewport):
                view_to_sheets.setdefault(
                    get_element_id_value(viewport.ViewId), set()
                ).add(get_element_id_value(sheet.Id))
        except Exception:
            continue

    for cloud in DB.FilteredElementCollector(doc).OfClass(DB.RevisionCloud):
        try:
            revision_id = get_element_id_value(cloud.RevisionId)
            if revision_id not in assigned:
                continue
            owner_id = get_element_id_value(cloud.OwnerViewId)
            if owner_id in sheet_by_id:
                assigned[revision_id].add(owner_id)
            else:
                assigned[revision_id].update(view_to_sheets.get(owner_id, set()))
        except Exception:
            continue

    return assigned, sheet_by_id


def register_revision_routes(api):
    """Register revision query and create endpoints."""

    @api.route("/revisions/", methods=["GET"])
    def list_revisions(doc):
        try:
            if not doc:
                return routes.make_response(
                    data={"error": "No active Revit document"}, status=503
                )

            revisions = list(DB.FilteredElementCollector(doc).OfClass(DB.Revision))
            revisions.sort(key=lambda revision: revision.SequenceNumber)
            sheets = list(DB.FilteredElementCollector(doc).OfClass(DB.ViewSheet))
            assigned, sheet_by_id = _revision_sheets(doc, revisions, sheets)

            result = []
            for revision in revisions:
                revision_id = get_element_id_value(revision.Id)
                assigned_sheets = [
                    sheet_by_id[sheet_id]
                    for sheet_id in assigned.get(revision_id, set())
                    if sheet_id in sheet_by_id
                ]
                assigned_sheets.sort(key=lambda sheet: sheet.SheetNumber)
                result.append(
                    {
                        "element_id": get_element_id_value(revision),
                        "sequence_number": revision.SequenceNumber,
                        "revision_number": revision.RevisionNumber,
                        "date": revision.RevisionDate,
                        "description": sanitize_string(revision.Description),
                        "issued": revision.Issued,
                        "sheets": [
                            {
                                "sheet_number": sheet.SheetNumber,
                                "sheet_name": sheet.Name,
                                "element_id": get_element_id_value(sheet),
                            }
                            for sheet in assigned_sheets
                        ],
                    }
                )

            return routes.make_response(
                data={
                    "status": "success",
                    "document": doc.Title,
                    "revision_count": len(result),
                    "revisions": result,
                }
            )
        except Exception as exc:
            logger.error("Failed to list revisions: %s", str(exc))
            return routes.make_response(data={"error": str(exc)}, status=500)

    @api.route("/add_revision/", methods=["POST"])
    def add_revision(doc, request):
        try:
            if not doc:
                return routes.make_response(
                    data={"error": "No active Revit document"}, status=503
                )
            if not request or not request.data:
                return routes.make_response(data={"error": "No data provided"}, status=400)

            data = json.loads(request.data) if isinstance(request.data, STRING_TYPES) else request.data
            if not isinstance(data, dict):
                return routes.make_response(
                    data={"error": "Request body must be an object"}, status=400
                )
            description = data.get("description")
            revision_date = validate_revision_date(data.get("revision_date"))
            if not isinstance(description, STRING_TYPES) or not description.strip():
                return routes.make_response(
                    data={"error": "description is required"}, status=400
                )

            sheet_numbers = data.get("sheet_numbers") or []
            if not isinstance(sheet_numbers, list):
                return routes.make_response(
                    data={"error": "sheet_numbers must be a list"}, status=400
                )
            if any(
                not isinstance(number, STRING_TYPES) or not number.strip()
                for number in sheet_numbers
            ):
                return routes.make_response(
                    data={"error": "sheet_numbers must contain non-empty strings"},
                    status=400,
                )

            all_sheets = list(DB.FilteredElementCollector(doc).OfClass(DB.ViewSheet))
            sheets_by_number = dict((sheet.SheetNumber, sheet) for sheet in all_sheets)
            missing = sorted(set(sheet_numbers) - set(sheets_by_number))
            if missing:
                return routes.make_response(
                    data={
                        "error": "Unknown sheet number(s): {}".format(", ".join(missing)),
                        "missing_sheet_numbers": missing,
                    },
                    status=404,
                )

            transaction = DB.Transaction(doc, "Add Revit Revision via MCP")
            transaction.Start()
            suppress_warnings(transaction)

            try:
                revision = DB.Revision.Create(doc)
                revision.Description = description.strip()
                revision.RevisionDate = revision_date

                for sheet_number in sheet_numbers:
                    sheet = sheets_by_number[sheet_number]
                    existing_ids = list(sheet.GetAdditionalRevisionIds())
                    revision_ids = List[DB.ElementId]()
                    for revision_id in existing_ids:
                        revision_ids.Add(revision_id)
                    if not any(
                        get_element_id_value(revision_id)
                        == get_element_id_value(revision.Id)
                        for revision_id in existing_ids
                    ):
                        revision_ids.Add(revision.Id)
                        sheet.SetAdditionalRevisionIds(revision_ids)

                transaction.Commit()
            except Exception:
                if transaction.HasStarted() and not transaction.HasEnded():
                    transaction.RollBack()
                raise

            return routes.make_response(
                data={
                    "status": "success",
                    "revision": {
                        "element_id": get_element_id_value(revision),
                        "sequence_number": revision.SequenceNumber,
                        "revision_number": revision.RevisionNumber,
                        "date": revision.RevisionDate,
                        "description": sanitize_string(revision.Description),
                    },
                    "assigned_sheets": [
                        {
                            "sheet_number": sheets_by_number[number].SheetNumber,
                            "sheet_name": sheets_by_number[number].Name,
                        }
                        for number in sheet_numbers
                    ],
                    "message": "Revision {} created".format(revision.SequenceNumber),
                }
            )
        except ValueError as exc:
            return routes.make_response(data={"error": str(exc)}, status=400)
        except Exception as exc:
            logger.error("Failed to add revision: %s", str(exc))
            return routes.make_response(data={"error": str(exc)}, status=500)
