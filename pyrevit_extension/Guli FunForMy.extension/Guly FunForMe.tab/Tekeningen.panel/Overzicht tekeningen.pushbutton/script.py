# -*- coding: utf-8 -*-

from pyrevit import DB, forms, revit, script


doc = revit.doc
if doc is None:
    forms.alert(
        'Er is geen actief Revit-model geopend.',
        title='Overzicht tekeningen',
    )
    script.exit()


def _markdown_text(value):
    return (value or '').replace('|', '\\|').replace('\n', ' ')


def _placed_views(sheet):
    views = []
    for viewport in DB.FilteredElementCollector(doc, sheet.Id).OfClass(DB.Viewport):
        view = doc.GetElement(viewport.ViewId)
        if view:
            views.append('{} ({})'.format(view.Name, view.ViewType))
    views.sort()
    return views


sheets = list(DB.FilteredElementCollector(doc).OfClass(DB.ViewSheet))
sheets.sort(key=lambda sheet: (str(sheet.SheetNumber), str(sheet.Name)))

output = script.get_output()
output.print_md('# Overzicht tekeningen - {}'.format(_markdown_text(doc.Title)))
output.print_md('**Aantal sheets:** {}'.format(len(sheets)))
output.print_md('')
output.print_md('| Sheetnummer | Naam | Geplaatste views |')
output.print_md('|---|---|---|')

for sheet in sheets:
    placed_views = _placed_views(sheet)
    output.print_md(
        '| {} | {} | {} |'.format(
            _markdown_text(sheet.SheetNumber),
            _markdown_text(sheet.Name),
            _markdown_text(', '.join(placed_views) if placed_views else '-'),
        )
    )

forms.alert(
    'Overzicht van {} sheets staat in het pyRevit-uitvoervenster.'.format(
        len(sheets)
    ),
    title='Overzicht tekeningen',
    exitscript=False,
)
