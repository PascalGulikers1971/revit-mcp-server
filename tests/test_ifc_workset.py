from revit_mcp.ifc_workset import canonical_ifc_workset_name


def test_canonical_ifc_workset_name():
    assert canonical_ifc_workset_name(None) == "IfcExport"
    assert canonical_ifc_workset_name("") == "IfcExport"
    assert canonical_ifc_workset_name("IFC Export") == "IfcExport"
    assert canonical_ifc_workset_name("IfcExport") == "IfcExport"
    assert canonical_ifc_workset_name("ifc") == "IfcExport"


def test_canonical_ifc_workset_name_keeps_custom_name():
    assert canonical_ifc_workset_name("My Export Workset") == "My Export Workset"
