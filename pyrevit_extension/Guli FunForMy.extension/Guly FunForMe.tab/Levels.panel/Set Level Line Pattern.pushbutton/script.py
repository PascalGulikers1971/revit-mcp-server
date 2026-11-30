# -*- coding: utf-8 -*-
import clr

clr.AddReference('System.Drawing')
clr.AddReference('System.Windows.Forms')

from System.Drawing import Color
from System.Windows.Forms import ColorDialog, DialogResult
from pyrevit import DB, forms, revit, script


def _id_value(element_id):
    try:
        return int(element_id.Value)
    except (AttributeError, TypeError):
        return int(element_id.IntegerValue)


def _element_name(element):
    try:
        return DB.Element.Name.__get__(element)
    except AttributeError:
        return ''


def _color_from_rgb_value(value):
    return Color.FromArgb(
        (value >> 16) & 255,
        (value >> 8) & 255,
        value & 255,
    )


doc = revit.doc
if doc is None:
    forms.alert('Er is geen actief Revit-model geopend.', title='Level Line Pattern')
    script.exit()

levels = list(
    DB.FilteredElementCollector(doc)
    .OfCategory(DB.BuiltInCategory.OST_Levels)
    .WhereElementIsNotElementType()
    .ToElements()
)
if not levels:
    forms.alert('Er zijn geen levels in het actieve model.', title='Level Line Pattern')
    script.exit()

patterns_by_name = {}
for candidate in DB.FilteredElementCollector(doc).OfClass(DB.LinePatternElement):
    pattern_name = _element_name(candidate)
    if pattern_name:
        patterns_by_name[pattern_name] = candidate

if not patterns_by_name:
    forms.alert(
        'Er zijn geen lijnpatronen in dit model gevonden.',
        title='Level Line Pattern',
    )
    script.exit()

selected_pattern_name = forms.SelectFromList.show(
    sorted(patterns_by_name.keys()),
    title='Kies een lijnpatroon uit het project',
    button_name='Selecteer lijnpatroon',
)
if selected_pattern_name is None:
    script.exit()

target_pattern = patterns_by_name[selected_pattern_name]

level_types = {}
for level in levels:
    level_type = doc.GetElement(level.GetTypeId())
    if level_type:
        type_id = _id_value(level_type.Id)
        if type_id not in level_types:
            level_types[type_id] = [level_type, 0]
        level_types[type_id][1] += 1

if not level_types:
    forms.alert('Er zijn geen leveltypes gevonden.', title='Level Line Pattern')
    script.exit()

updates = []
for type_id, type_data in level_types.items():
    level_type = type_data[0]
    type_name = _element_name(level_type)
    pattern_parameter = level_type.LookupParameter('Line Pattern')
    color_parameter = level_type.LookupParameter('Color')
    if pattern_parameter is None or color_parameter is None:
        forms.alert(
            'Leveltype "{}" heeft geen instelbare parameters "Line Pattern" en '
            '"Color". Er is niets gewijzigd.'.format(type_name),
            title='Level Line Pattern',
        )
        script.exit()
    if pattern_parameter.IsReadOnly or color_parameter.IsReadOnly:
        forms.alert(
            'De lijnpatroon- of kleurparameter is alleen-lezen op leveltype "{}". '
            'Er is niets gewijzigd.'.format(type_name),
            title='Level Line Pattern',
        )
        script.exit()
    if (
        pattern_parameter.StorageType != DB.StorageType.ElementId
        or color_parameter.StorageType != DB.StorageType.Integer
    ):
        forms.alert(
            'De lijnpatroon- of kleurparameter heeft een onverwacht type op '
            'leveltype "{}". Er is niets gewijzigd.'.format(type_name),
            title='Level Line Pattern',
        )
        script.exit()

    current_pattern_id = (
        _id_value(pattern_parameter.AsElementId())
        if pattern_parameter.HasValue
        else None
    )
    current_color_value = (
        color_parameter.AsInteger() if color_parameter.HasValue else 0
    )
    updates.append(
        (
            type_name,
            pattern_parameter,
            current_pattern_id,
            color_parameter,
            current_color_value,
        )
    )

if not updates:
    forms.alert(
        'Er zijn geen leveltypes om aan te passen.',
        title='Level Line Pattern',
    )
    script.exit()

color_dialog = ColorDialog()
color_dialog.FullOpen = True
color_dialog.Color = _color_from_rgb_value(updates[0][4])
if color_dialog.ShowDialog() != DialogResult.OK:
    script.exit()

selected_color = color_dialog.Color
target_color_value = (
    (int(selected_color.R) << 16)
    | (int(selected_color.G) << 8)
    | int(selected_color.B)
)
color_text = '#{:02X}{:02X}{:02X}'.format(
    int(selected_color.R),
    int(selected_color.G),
    int(selected_color.B),
)
changed_types = [
    item
    for item in updates
    if item[2] != _id_value(target_pattern.Id)
    or item[4] != target_color_value
]

if not changed_types:
    forms.alert(
        'Alle leveltypes gebruiken al lijnpatroon "{}" en kleur {}.'.format(
            selected_pattern_name, color_text
        ),
        title='Level Line Pattern',
        exitscript=False,
    )
    script.exit()

if not forms.alert(
    'Dit wijzigt {} leveltype(s), van toepassing op {} levels.\n\n'
    'Lijnpatroon: {}\n'
    'Lijnkleur: {}\n\nDoorgaan?'.format(
        len(changed_types),
        len(levels),
        selected_pattern_name,
        color_text,
    ),
    title='Level Line Pattern',
    yes=True,
    no=True,
):
    script.exit()

try:
    with revit.Transaction('Set level line pattern and color'):
        for (
            type_name,
            pattern_parameter,
            current_pattern_id,
            color_parameter,
            current_color_value,
        ) in changed_types:
            if current_pattern_id != _id_value(target_pattern.Id):
                pattern_parameter.Set(target_pattern.Id)
            if current_color_value != target_color_value:
                color_parameter.Set(target_color_value)
except Exception as error:
    forms.alert(
        'Het lijnpatroon en de lijnkleur konden niet op alle leveltypes '
        'worden ingesteld:\n{}'.format(error),
        title='Level Line Pattern',
    )
    script.exit()

script.get_output().print_md(
    '# Level lijnweergave bijgewerkt\n\n'
    '- Aangepaste leveltypes: {}\n'
    '- Levels: {}\n'
    '- Lijnpatroon: {}\n'
    '- Lijnkleur: {}'.format(
        len(changed_types),
        len(levels),
        selected_pattern_name,
        color_text,
    )
)
forms.alert(
    'Lijnpatroon "{}" en kleur {} ingesteld voor {} leveltype(s) '
    'en {} levels.'.format(
        selected_pattern_name,
        color_text,
        len(changed_types),
        len(levels),
    ),
    title='Level Line Pattern',
    exitscript=False,
)
