# -*- coding: utf-8 -*-
from datetime import datetime

from pyrevit import DB, forms, revit, script
from System.Collections.Generic import List


doc = revit.doc
if doc is None:
    forms.alert('Er is geen actief Revit-model geopend.', title='Revisiebeheer')
    script.exit()


def _id_value(element_id):
    try:
        return int(element_id.Value)
    except (AttributeError, TypeError):
        return int(element_id.IntegerValue)


def _revision_sheet_map(revisions, sheets):
    revision_ids = set(_id_value(revision.Id) for revision in revisions)
    sheets_by_id = dict((_id_value(sheet.Id), sheet) for sheet in sheets)
    assigned = dict((revision_id, set()) for revision_id in revision_ids)

    for sheet in sheets:
        try:
            for revision_id in sheet.GetAdditionalRevisionIds():
                key = _id_value(revision_id)
                if key in assigned:
                    assigned[key].add(_id_value(sheet.Id))
        except Exception:
            continue

    view_sheets = {}
    for sheet in sheets:
        try:
            for viewport in DB.FilteredElementCollector(doc, sheet.Id).OfClass(DB.Viewport):
                view_sheets.setdefault(_id_value(viewport.ViewId), set()).add(
                    _id_value(sheet.Id)
                )
        except Exception:
            continue

    for cloud in DB.FilteredElementCollector(doc).OfClass(DB.RevisionCloud):
        try:
            revision_id = _id_value(cloud.RevisionId)
            if revision_id not in assigned:
                continue
            owner_id = _id_value(cloud.OwnerViewId)
            if owner_id in sheets_by_id:
                assigned[revision_id].add(owner_id)
            else:
                assigned[revision_id].update(view_sheets.get(owner_id, set()))
        except Exception:
            continue

    return assigned, sheets_by_id


def _show_overview():
    revisions = list(DB.FilteredElementCollector(doc).OfClass(DB.Revision))
    revisions.sort(key=lambda revision: revision.SequenceNumber)
    sheets = list(DB.FilteredElementCollector(doc).OfClass(DB.ViewSheet))
    assigned, sheets_by_id = _revision_sheet_map(revisions, sheets)

    output = script.get_output()
    output.print_md('# Revisies - {}'.format(doc.Title))
    output.print_md(
        '| Volgnummer | Revisienummer | Datum | Omschrijving | Uitgegeven | Sheets |'
    )
    output.print_md('|---:|---|---|---|---|---|')
    for revision in revisions:
        sheet_names = []
        for sheet_id in assigned.get(_id_value(revision.Id), set()):
            sheet = sheets_by_id.get(sheet_id)
            if sheet:
                sheet_names.append('{} - {}'.format(sheet.SheetNumber, sheet.Name))
        sheet_names.sort()
        description = (revision.Description or '').replace('|', '\\|').replace('\n', ' ')
        output.print_md(
            '| {} | {} | {} | {} | {} | {} |'.format(
                revision.SequenceNumber,
                revision.RevisionNumber or '-',
                revision.RevisionDate or '-',
                description or '-',
                'Ja' if revision.Issued else 'Nee',
                ', '.join(sheet_names) if sheet_names else '-',
            )
        )
    forms.alert(
        'Overzicht van {} revisies staat in het pyRevit-uitvoervenster.'.format(
            len(revisions)
        ),
        title='Revisiebeheer',
        exitscript=False,
    )


def _add_revision():
    description = forms.ask_for_string(
        prompt='Omschrijving van de revisie:',
        title='Revisie toevoegen',
    )
    if description is None or not description.strip():
        script.exit()

    revision_date = forms.ask_for_string(
        prompt='Revisiedatum (dd-MM-jjjj):',
        title='Revisie toevoegen',
        default=datetime.now().strftime('%d-%m-%Y'),
    )
    if revision_date is None:
        script.exit()
    try:
        datetime.strptime(revision_date, '%d-%m-%Y')
    except ValueError:
        forms.alert(
            'Gebruik een geldige datum in dd-MM-jjjj-formaat.',
            title='Ongeldige revisiedatum',
        )
        script.exit()

    sheets = list(DB.FilteredElementCollector(doc).OfClass(DB.ViewSheet))
    sheets.sort(key=lambda sheet: sheet.SheetNumber)
    no_sheet_label = '(Revisie aanmaken zonder sheets)'
    labels = ['{} - {}'.format(sheet.SheetNumber, sheet.Name) for sheet in sheets]
    sheet_by_label = dict(
        ('{} - {}'.format(sheet.SheetNumber, sheet.Name), sheet) for sheet in sheets
    )
    selected = forms.SelectFromList.show(
        [no_sheet_label] + labels,
        title='Kies sheets voor de revisie',
        button_name='Revisie aanmaken',
        multiselect=True,
    )
    if selected is None:
        script.exit()
    if no_sheet_label in selected and len(selected) > 1:
        forms.alert(
            'Kies sheets of de optie om zonder sheets aan te maken, niet beide.',
            title='Revisiebeheer',
        )
        script.exit()
    if not selected:
        forms.alert(
            'Kies ten minste een sheet of de optie zonder sheets.',
            title='Revisiebeheer',
        )
        script.exit()

    target_sheets = [
        sheet_by_label[label] for label in selected if label in sheet_by_label
    ]
    with revit.Transaction('Revisie aanmaken'):
        revision = DB.Revision.Create(doc)
        revision.Description = description.strip()
        revision.RevisionDate = revision_date

        for sheet in target_sheets:
            revision_ids = List[DB.ElementId]()
            existing_ids = list(sheet.GetAdditionalRevisionIds())
            for existing_id in existing_ids:
                revision_ids.Add(existing_id)
            if not any(
                _id_value(existing_id) == _id_value(revision.Id)
                for existing_id in existing_ids
            ):
                revision_ids.Add(revision.Id)
                sheet.SetAdditionalRevisionIds(revision_ids)

    output = script.get_output()
    output.print_md(
        '# Revisie aangemaakt\n\n'
        '- Volgnummer: {}\n'
        '- Revisienummer: {}\n'
        '- Datum: {}\n'
        '- Omschrijving: {}\n'
        '- Sheets: {}'.format(
            revision.SequenceNumber,
            revision.RevisionNumber or '-',
            revision.RevisionDate,
            revision.Description,
            ', '.join(sheet.SheetNumber for sheet in target_sheets) or 'geen',
        )
    )
    forms.alert(
        'Revisie {} aangemaakt ({}).'.format(
            revision.SequenceNumber, revision.RevisionDate
        ),
        title='Revisiebeheer',
        exitscript=False,
    )


action = forms.CommandSwitchWindow.show(
    ['Revisieoverzicht', 'Revisie toevoegen'],
    message='Kies een revisiebeheeractie voor: {}'.format(doc.Title),
)
if action == 'Revisieoverzicht':
    _show_overview()
elif action == 'Revisie toevoegen':
    _add_revision()
