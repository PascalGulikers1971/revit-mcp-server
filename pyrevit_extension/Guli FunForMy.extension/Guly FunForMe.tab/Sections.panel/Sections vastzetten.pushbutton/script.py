# -*- coding: utf-8 -*-
from pyrevit import DB, forms, revit, script


def _element_name(element):
    try:
        return DB.Element.Name.__get__(element)
    except AttributeError:
        return ''


def _id_value(element_id):
    try:
        return int(element_id.Value)
    except (AttributeError, TypeError):
        return int(element_id.IntegerValue)


doc = revit.doc
if doc is None:
    forms.alert('Er is geen actief Revit-model geopend.', title='Sections')
    script.exit()

section_type_by_view_name = {}
for view in DB.FilteredElementCollector(doc).OfClass(DB.ViewSection):
    if not view.IsTemplate and view.ViewType == DB.ViewType.Section:
        type_id = _id_value(view.GetTypeId())
        section_type_by_view_name[_element_name(view)] = type_id

type_elements = {}
for section_type in DB.FilteredElementCollector(doc).OfClass(DB.ViewFamilyType):
    if section_type.ViewFamily == DB.ViewFamily.Section:
        type_elements[_id_value(section_type.Id)] = section_type

if not type_elements:
    forms.alert('Er zijn geen Section-types in het actieve model.', title='Sections')
    script.exit()

section_type_counts = dict((type_id, 0) for type_id in type_elements)
for type_id in section_type_by_view_name.values():
    if type_id in section_type_counts:
        section_type_counts[type_id] += 1

type_name_counts = {}
for section_type in type_elements.values():
    type_name = _element_name(section_type) or 'Section-type'
    type_name_counts[type_name] = type_name_counts.get(type_name, 0) + 1

type_label_to_id = {}
for type_id, section_type in type_elements.items():
    type_name = _element_name(section_type) or 'Section-type'
    label = '{} ({} Sections)'.format(type_name, section_type_counts[type_id])
    if type_name_counts[type_name] > 1:
        label = '{} [Id: {}]'.format(label, type_id)
    type_label_to_id[label] = type_id

selected_type_labels = forms.SelectFromList.show(
    sorted(type_label_to_id.keys()),
    title='Selecteer Section-type(s) in {}'.format(doc.Title),
    button_name='Volgende',
    multiselect=True,
)
if not selected_type_labels:
    script.exit()
if isinstance(selected_type_labels, str):
    selected_type_labels = [selected_type_labels]
selected_type_ids = set(
    type_label_to_id[label] for label in selected_type_labels
)

action = forms.CommandSwitchWindow.show(
    ['Sections vastzetten', 'Sections unpinnen'],
    message='Kies een actie voor de geselecteerde Section-types.',
)
if action is None:
    script.exit()

target_pinned = action == 'Sections vastzetten'
selected_view_names = set(
    name
    for name, type_id in section_type_by_view_name.items()
    if type_id in selected_type_ids
)
section_markers = []
for marker in (
    DB.FilteredElementCollector(doc)
    .OfCategory(DB.BuiltInCategory.OST_Viewers)
    .WhereElementIsNotElementType()
):
    if _element_name(marker) in selected_view_names:
        section_markers.append(marker)

if not section_markers:
    forms.alert(
        'Er zijn geen Section-markeringen voor de geselecteerde types gevonden.',
        title='Sections',
    )
    script.exit()

changed_count = 0
try:
    with revit.Transaction(
        'Sections {}'.format('vastzetten' if target_pinned else 'unpinnen')
    ):
        for marker in section_markers:
            if marker.Pinned != target_pinned:
                marker.Pinned = target_pinned
                changed_count += 1
except Exception as error:
    forms.alert(
        'De Section-markeringen konden niet worden bijgewerkt:\n{}'.format(error),
        title='Sections',
    )
    script.exit()

result = 'vastgezet' if target_pinned else 'losgemaakt'
forms.alert(
    '{} Section-markeringen van {} geselecteerde type(s) {}. {} gewijzigd.'.format(
        len(section_markers), len(selected_type_ids), result, changed_count
    ),
    title='Sections',
    exitscript=False,
)
