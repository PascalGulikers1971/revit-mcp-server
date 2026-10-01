"""Helpers for IFC workset naming and resolution."""

DEFAULT_IFC_WORKSET_NAME = "IfcExport"


def canonical_ifc_workset_name(workset_name):
    """Normalize common IFC workset aliases to the canonical Revit workset name.

    Revit worksets are usually named "IfcExport" in IFC workflows, but users
    often type variations like "IFC Export" or simply "IFC". This helper keeps
    that user input stable while preserving custom workset names.
    """
    if workset_name is None:
        return DEFAULT_IFC_WORKSET_NAME

    value = str(workset_name).strip()
    if not value:
        return DEFAULT_IFC_WORKSET_NAME

    normalized = "".join(ch.lower() for ch in value if ch.isalnum())
    alias_map = {
        "ifcexport": DEFAULT_IFC_WORKSET_NAME,
        "ifcexportworkset": DEFAULT_IFC_WORKSET_NAME,
        "ifcworkset": DEFAULT_IFC_WORKSET_NAME,
        "ifc": DEFAULT_IFC_WORKSET_NAME,
    }

    return alias_map.get(normalized, value)
