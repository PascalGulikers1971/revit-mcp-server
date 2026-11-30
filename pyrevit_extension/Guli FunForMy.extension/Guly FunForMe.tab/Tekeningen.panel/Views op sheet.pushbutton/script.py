# -*- coding: utf-8 -*-
"""Plaats geselecteerde views op nieuwe sheets met een gekozen kader."""
from pyrevit import DB, forms, revit

doc = revit.doc

DEFAULT_KADER = u"00_TB_kaders | A3-Liggend"
INFO_BLOCK = u"00_TB_titleblock_Detail | Default"
PLACEABLE = (
    DB.ViewType.Detail, DB.ViewType.FloorPlan, DB.ViewType.CeilingPlan,
    DB.ViewType.EngineeringPlan, DB.ViewType.AreaPlan, DB.ViewType.Section,
    DB.ViewType.Elevation, DB.ViewType.ThreeD, DB.ViewType.DraftingView,
    DB.ViewType.Legend,
)


def sym_name(sym):
    return u"{} | {}".format(sym.FamilyName, DB.Element.Name.__get__(sym))


def collect_views():
    placed = set(vp.ViewId.ToString() for vp in
                 DB.FilteredElementCollector(doc).OfClass(DB.Viewport))
    items = {}
    for v in DB.FilteredElementCollector(doc).OfClass(DB.View):
        if v.IsTemplate or v.ViewType not in PLACEABLE:
            continue
        if v.Id.ToString() in placed:
            continue
        items[u"{}  [{}]".format(v.Name, v.ViewType)] = v
    return items


def next_number(existing, start=8000):
    n = start
    while str(n) in existing:
        n += 1
    existing.add(str(n))
    return str(n)


def main():
    views = collect_views()
    if not views:
        forms.alert("Geen views gevonden die nog niet op een sheet staan.")
        return
    picked = forms.SelectFromList.show(
        sorted(views.keys()), multiselect=True,
        title="Selecteer views", button_name="Verder")
    if not picked:
        return

    symbols = {}
    for s in DB.FilteredElementCollector(doc)\
            .OfCategory(DB.BuiltInCategory.OST_TitleBlocks)\
            .WhereElementIsElementType():
        symbols[sym_name(s)] = s
    names = sorted(symbols.keys())
    if DEFAULT_KADER in names:
        names.remove(DEFAULT_KADER)
        names.insert(0, DEFAULT_KADER)
    kader_name = forms.SelectFromList.show(
        names, multiselect=False, title="Kies kader (title block)",
        button_name="Kader gebruiken")
    if not kader_name:
        return
    kader = symbols[kader_name]

    info = symbols.get(INFO_BLOCK)
    add_info = False
    if info is not None and kader.FamilyName == u"00_TB_kaders":
        add_info = forms.alert(
            "Ook het detail-titelblok toevoegen?", yes=True, no=True)

    existing = set(s.SheetNumber for s in
                   DB.FilteredElementCollector(doc).OfClass(DB.ViewSheet))
    created, failed = [], []

    with revit.Transaction("Views op sheets plaatsen"):
        if not kader.IsActive:
            kader.Activate()
        if add_info and not info.IsActive:
            info.Activate()
        doc.Regenerate()
        for label in picked:
            view = views[label]
            try:
                sheet = DB.ViewSheet.Create(doc, kader.Id)
                sheet.SheetNumber = next_number(existing)
                sheet.Name = u"Detail {}".format(view.Name)
                doc.Regenerate()
                if not DB.Viewport.CanAddViewToSheet(doc, sheet.Id, view.Id):
                    doc.Delete(sheet.Id)
                    failed.append(view.Name)
                    continue
                outline = sheet.Outline
                if add_info:
                    doc.Create.NewFamilyInstance(
                        DB.XYZ(outline.Max.U, outline.Min.V, 0), info, sheet)
                cx = (outline.Min.U + outline.Max.U) / 2.0
                cy = (outline.Min.V + outline.Max.V) / 2.0
                DB.Viewport.Create(doc, sheet.Id, view.Id, DB.XYZ(cx, cy, 0))
                created.append(u"{} -> {}".format(sheet.SheetNumber, view.Name))
            except Exception as ex:
                failed.append(u"{} ({})".format(view.Name, ex))

    msg = u"Aangemaakt: {}\n{}".format(len(created), u"\n".join(created))
    if failed:
        msg += u"\n\nMislukt: {}\n{}".format(len(failed), u"\n".join(failed))
    forms.alert(msg)


main()
