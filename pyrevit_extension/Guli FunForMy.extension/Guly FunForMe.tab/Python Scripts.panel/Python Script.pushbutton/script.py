# -*- coding: utf-8 -*-

import os
import subprocess
import sys
import traceback
from StringIO import StringIO

import clr
clr.AddReference('System.Drawing')
clr.AddReference('System.Windows.Forms')

from System.Drawing import Color, Font, FontStyle, Rectangle, Size, SolidBrush
from System.Windows.Forms import (
    AnchorStyles,
    BorderStyle,
    Button,
    Cursors,
    FlatStyle,
    TabDrawMode,
    TabSizeMode,
    TextFormatFlags,
    TextRenderer,
    ComboBox,
    ComboBoxStyle,
    DialogResult,
    DockStyle,
    FlowDirection,
    FlowLayoutPanel,
    FolderBrowserDialog,
    Form,
    FormStartPosition,
    Label,
    ListBox,
    MessageBox,
    MessageBoxButtons,
    MessageBoxIcon,
    OpenFileDialog,
    Orientation,
    Padding,
    RichTextBox,
    RichTextBoxScrollBars,
    RowStyle,
    SaveFileDialog,
    SizeType,
    SplitContainer,
    FixedPanel,
    TabControl,
    TabPage,
    TableLayoutPanel,
    TextBox,
    Timer,
    Panel,
)
from pyrevit import DB, UI, forms, revit, script

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import history_store  # noqa: E402
import syntax_highlight  # noqa: E402


doc = revit.doc
if doc is None:
    forms.alert(
        'Er is geen actief Revit-model geopend.',
        title='Python Script',
    )
    script.exit()

store = history_store.HistoryStore()
store.load()


def _make_button(text):
    button = Button()
    button.Text = text
    button.AutoSize = True
    button.Height = 28
    button.Margin = Padding(0, 7, 6, 7)
    return button


def _make_flow(direction=FlowDirection.LeftToRight):
    panel = FlowLayoutPanel()
    panel.Dock = DockStyle.Fill
    panel.FlowDirection = direction
    panel.WrapContents = True
    panel.AutoSize = True
    return panel


def _make_button_bar(direction=FlowDirection.LeftToRight):
    """Knoppenbalk met vaste hoogte, links en rechts gelijk uitgelijnd."""
    panel = FlowLayoutPanel()
    panel.Dock = DockStyle.Fill
    panel.FlowDirection = direction
    panel.WrapContents = False
    panel.Margin = Padding(0)
    panel.Padding = Padding(0)
    return panel


BUTTON_BAR_HEIGHT = 42


# ----------------------------------------------------------------- theme ---
# VS Code "Dark Modern" kleuren.
C_EDITOR = Color.FromArgb(30, 30, 30)
C_SIDEBAR = Color.FromArgb(37, 37, 38)
C_TAB = Color.FromArgb(45, 45, 45)
C_INPUT = Color.FromArgb(60, 60, 60)
C_BORDER = Color.FromArgb(69, 69, 69)
C_OUTPUT = Color.FromArgb(24, 24, 24)
C_TEXT = Color.FromArgb(204, 204, 204)
C_TEXT_BRIGHT = Color.FromArgb(255, 255, 255)
C_TEXT_DIM = Color.FromArgb(150, 150, 150)
C_CODE = Color.FromArgb(212, 212, 212)
C_ACCENT = Color.FromArgb(0, 122, 204)
C_ACCENT_HOVER = Color.FromArgb(17, 119, 187)
C_SELECTION = Color.FromArgb(38, 79, 120)
C_BUTTON = Color.FromArgb(58, 61, 65)
C_BUTTON_HOVER = Color.FromArgb(69, 73, 78)
C_WARNING = Color.FromArgb(204, 167, 0)


def _style_button(button, primary=False):
    button.FlatStyle = FlatStyle.Flat
    button.UseVisualStyleBackColor = False
    button.Cursor = Cursors.Hand
    button.Padding = Padding(8, 2, 8, 2)
    if primary:
        button.BackColor = C_ACCENT
        button.ForeColor = C_TEXT_BRIGHT
        button.FlatAppearance.BorderColor = C_ACCENT
        button.FlatAppearance.MouseOverBackColor = C_ACCENT_HOVER
        button.FlatAppearance.MouseDownBackColor = C_ACCENT_HOVER
    else:
        button.BackColor = C_BUTTON
        button.ForeColor = C_TEXT
        button.FlatAppearance.BorderColor = C_BORDER
        button.FlatAppearance.MouseOverBackColor = C_BUTTON_HOVER
        button.FlatAppearance.MouseDownBackColor = C_INPUT
    button.FlatAppearance.BorderSize = 1


def _draw_tab(sender, args):
    tab_control = sender
    page = tab_control.TabPages[args.Index]
    bounds = tab_control.GetTabRect(args.Index)
    selected = args.Index == tab_control.SelectedIndex
    back = C_EDITOR if selected else C_TAB
    brush = SolidBrush(back)
    try:
        args.Graphics.FillRectangle(brush, bounds)
    finally:
        brush.Dispose()
    if selected:
        accent = SolidBrush(C_ACCENT)
        try:
            args.Graphics.FillRectangle(
                accent, Rectangle(bounds.X, bounds.Y, bounds.Width, 2)
            )
        finally:
            accent.Dispose()
    TextRenderer.DrawText(
        args.Graphics,
        page.Text,
        tab_control.Font,
        bounds,
        C_TEXT_BRIGHT if selected else C_TEXT_DIM,
        TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter,
    )


def _apply_theme(control):
    """Past recursief de VS Code donkere stijl toe op alle controls."""
    if isinstance(control, Button):
        _style_button(control, primary=getattr(control, 'Tag', None) == 'primary')
    elif isinstance(control, RichTextBox):
        control.BorderStyle = getattr(BorderStyle, 'None')
        if control.ReadOnly:
            control.BackColor = C_OUTPUT
            control.ForeColor = C_TEXT
        else:
            control.BackColor = C_EDITOR
            control.ForeColor = C_CODE
    elif isinstance(control, ListBox):
        control.BorderStyle = getattr(BorderStyle, 'None')
        control.BackColor = C_SIDEBAR
        control.ForeColor = C_TEXT
        control.ItemHeight = 20
    elif isinstance(control, TextBox):
        control.BorderStyle = BorderStyle.FixedSingle
        control.BackColor = C_INPUT
        control.ForeColor = C_TEXT
    elif isinstance(control, ComboBox):
        control.FlatStyle = FlatStyle.Flat
        control.BackColor = C_INPUT
        control.ForeColor = C_TEXT
    elif isinstance(control, Label):
        control.BackColor = Color.Transparent
        if control.ForeColor != C_WARNING:
            control.ForeColor = C_TEXT
    elif isinstance(control, TabControl):
        control.DrawMode = TabDrawMode.OwnerDrawFixed
        control.SizeMode = TabSizeMode.Fixed
        control.ItemSize = Size(130, 28)
        control.DrawItem += _draw_tab
    elif isinstance(control, TabPage):
        control.UseVisualStyleBackColor = False
        control.BackColor = C_SIDEBAR
        control.ForeColor = C_TEXT
    elif isinstance(control, SplitContainer):
        control.BackColor = C_BORDER
        control.SplitterWidth = 1
        control.Panel1.BackColor = C_SIDEBAR
        control.Panel2.BackColor = C_EDITOR
    elif isinstance(control, Form):
        control.BackColor = C_EDITOR
        control.ForeColor = C_TEXT
    else:
        if isinstance(control, (FlowLayoutPanel, TableLayoutPanel)):
            control.BackColor = Color.Transparent
        control.ForeColor = C_TEXT
    for child in control.Controls:
        _apply_theme(child)


def _info(message):
    MessageBox.Show(message, 'Python Script', MessageBoxButtons.OK, MessageBoxIcon.Information)


def _confirm(message):
    result = MessageBox.Show(
        message, 'Python Script', MessageBoxButtons.YesNo, MessageBoxIcon.Question
    )
    return result == DialogResult.Yes


# ---------------------------------------------------------------- window ---
window = Form()
window.Text = 'Python Script - {}'.format(doc.Title)
window.StartPosition = FormStartPosition.CenterScreen
window.Size = Size(1200, 750)
window.MinimumSize = Size(980, 500)
window.Font = Font('Segoe UI', 9)

LEFT_PANEL_WIDTH = 330
RIGHT_PANEL_MIN = 620

split = SplitContainer()
split.Dock = DockStyle.Fill
split.Orientation = Orientation.Vertical
split.FixedPanel = FixedPanel.Panel1
split.Panel1MinSize = 220
window.Controls.Add(split)
try:
    split.SplitterDistance = LEFT_PANEL_WIDTH
except Exception:
    pass

# ------------------------------------------------------------ left: tabs ---
# De TabControl staat in een host-paneel en wordt iets groter getekend,
# zodat de lichte standaardrand van Windows buiten beeld valt.
tabs_host = Panel()
tabs_host.Dock = DockStyle.Fill
tabs_host.BackColor = C_SIDEBAR
split.Panel1.Controls.Add(tabs_host)

tabs = TabControl()
tabs.Dock = getattr(DockStyle, 'None')
tabs_host.Controls.Add(tabs)


def _fit_tabs(sender=None, args=None):
    tabs.SetBounds(-4, -1, tabs_host.Width + 8, tabs_host.Height + 5)


tabs_host.Resize += _fit_tabs
_fit_tabs()

# -- Tab: Geschiedenis
history_tab = TabPage()
history_tab.Text = 'Geschiedenis'
tabs.TabPages.Add(history_tab)

history_layout = TableLayoutPanel()
history_layout.Dock = DockStyle.Fill
history_layout.Padding = Padding(10, 6, 6, 10)
history_layout.ColumnCount = 1
history_layout.RowCount = 3
history_layout.RowStyles.Add(RowStyle(SizeType.AutoSize))
history_layout.RowStyles.Add(RowStyle(SizeType.Percent, 100))
history_layout.RowStyles.Add(RowStyle(SizeType.Absolute, BUTTON_BAR_HEIGHT))
history_tab.Controls.Add(history_layout)

filter_panel = _make_flow()
filter_label = Label()
filter_label.Text = 'Categorie:'
filter_label.AutoSize = True
filter_label.Margin = Padding(0, 8, 4, 0)
filter_combo = ComboBox()
filter_combo.DropDownStyle = ComboBoxStyle.DropDownList
filter_combo.Width = 200
filter_panel.Controls.Add(filter_label)
filter_panel.Controls.Add(filter_combo)
history_layout.Controls.Add(filter_panel, 0, 0)

history_list = ListBox()
history_list.Dock = DockStyle.Fill
history_list.HorizontalScrollbar = True
history_list.IntegralHeight = False
history_layout.Controls.Add(history_list, 0, 1)

history_buttons = _make_button_bar()
load_history_button = _make_button('Laden')
delete_history_button = _make_button('Verwijderen')
recategorize_button = _make_button('Categorie wijzigen')
history_buttons.Controls.Add(load_history_button)
history_buttons.Controls.Add(delete_history_button)
history_buttons.Controls.Add(recategorize_button)
history_layout.Controls.Add(history_buttons, 0, 2)

# -- Tab: Scriptmap
folder_tab = TabPage()
folder_tab.Text = 'Scriptmap'
tabs.TabPages.Add(folder_tab)

folder_layout = TableLayoutPanel()
folder_layout.Dock = DockStyle.Fill
folder_layout.Padding = Padding(10, 6, 6, 10)
folder_layout.ColumnCount = 1
folder_layout.RowCount = 4
folder_layout.RowStyles.Add(RowStyle(SizeType.AutoSize))
folder_layout.RowStyles.Add(RowStyle(SizeType.AutoSize))
folder_layout.RowStyles.Add(RowStyle(SizeType.Percent, 100))
folder_layout.RowStyles.Add(RowStyle(SizeType.Absolute, BUTTON_BAR_HEIGHT))
folder_tab.Controls.Add(folder_layout)

folder_hint = Label()
folder_hint.Text = 'Sla scripts vanuit VS Code op in deze map (*.py):'
folder_hint.AutoSize = True
folder_layout.Controls.Add(folder_hint, 0, 0)

folder_box = TextBox()
folder_box.ReadOnly = True
folder_box.Dock = DockStyle.Fill
folder_box.Anchor = AnchorStyles.Left | AnchorStyles.Right | AnchorStyles.Top
folder_layout.Controls.Add(folder_box, 0, 1)

folder_list = ListBox()
folder_list.Dock = DockStyle.Fill
folder_list.HorizontalScrollbar = True
folder_list.IntegralHeight = False
folder_layout.Controls.Add(folder_list, 0, 2)

folder_buttons = _make_button_bar()
load_file_button = _make_button('Laden')
choose_folder_button = _make_button('Map kiezen...')
refresh_folder_button = _make_button('Vernieuwen')
explorer_button = _make_button('Verkenner')
folder_buttons.Controls.Add(load_file_button)
folder_buttons.Controls.Add(choose_folder_button)
folder_buttons.Controls.Add(refresh_folder_button)
folder_buttons.Controls.Add(explorer_button)
folder_layout.Controls.Add(folder_buttons, 0, 3)

# ------------------------------------------------------- right: editor ---
layout = TableLayoutPanel()
layout.Dock = DockStyle.Fill
layout.Padding = Padding(10)
layout.ColumnCount = 1
layout.RowCount = 5
layout.RowStyles.Add(RowStyle(SizeType.Absolute, 40))
layout.RowStyles.Add(RowStyle(SizeType.AutoSize))
layout.RowStyles.Add(RowStyle(SizeType.Percent, 65))
layout.RowStyles.Add(RowStyle(SizeType.Percent, 35))
layout.RowStyles.Add(RowStyle(SizeType.Absolute, BUTTON_BAR_HEIGHT))
split.Panel2.Controls.Add(layout)

warning = Label()
warning.Dock = DockStyle.Fill
warning.Text = (
    'Scripts draaien met volledige toegang tot Revit, het model en je computer. '
    'Run alleen code die je vertrouwt.'
)
warning.AutoEllipsis = True
layout.Controls.Add(warning, 0, 0)

meta_panel = _make_flow()
name_label = Label()
name_label.Text = 'Naam:'
name_label.AutoSize = True
name_label.Margin = Padding(0, 8, 4, 0)
name_box = TextBox()
name_box.Width = 260
category_label = Label()
category_label.Text = 'Categorie:'
category_label.AutoSize = True
category_label.Margin = Padding(12, 8, 4, 0)
category_combo = ComboBox()
category_combo.DropDownStyle = ComboBoxStyle.DropDown
category_combo.Width = 180
category_combo.Text = history_store.DEFAULT_CATEGORY
meta_panel.Controls.Add(name_label)
meta_panel.Controls.Add(name_box)
meta_panel.Controls.Add(category_label)
meta_panel.Controls.Add(category_combo)
layout.Controls.Add(meta_panel, 0, 1)

editor = RichTextBox()
editor.Dock = DockStyle.Fill
editor.AcceptsTab = True
editor.WordWrap = False
editor.ScrollBars = RichTextBoxScrollBars.Both
editor.Font = Font('Consolas', 10)
editor.Text = ''
layout.Controls.Add(editor, 0, 2)

# VS Code Dark+ kleuren per tokensoort.
_C_BLUE = Color.FromArgb(86, 156, 214)
_C_YELLOW = Color.FromArgb(220, 220, 170)
_C_TEAL = Color.FromArgb(78, 201, 176)
SYNTAX_COLORS = {
    'keyword': _C_BLUE,
    'constant': _C_BLUE,
    'self': Color.FromArgb(156, 220, 254),
    'control': Color.FromArgb(197, 134, 192),
    'string': Color.FromArgb(206, 145, 120),
    'comment': Color.FromArgb(106, 153, 85),
    'number': Color.FromArgb(181, 206, 168),
    'function': _C_YELLOW,
    'call': _C_YELLOW,
    'decorator': _C_YELLOW,
    'class': _C_TEAL,
    'builtin': _C_TEAL,
}

try:
    import ctypes

    class _POINT(ctypes.Structure):
        _fields_ = [('x', ctypes.c_long), ('y', ctypes.c_long)]

    _send_message = ctypes.windll.user32.SendMessageW
except Exception:
    ctypes = None

_WM_SETREDRAW = 0x000B
_EM_GETSCROLLPOS = 0x04DD
_EM_SETSCROLLPOS = 0x04DE

_hl = {'busy': False}


def _highlight():
    """Kleurt de code in de editor volgens Python-syntax."""
    if _hl['busy']:
        return
    _hl['busy'] = True
    handle = None
    point = None
    sel_start = editor.SelectionStart
    sel_length = editor.SelectionLength
    try:
        if ctypes is not None and editor.IsHandleCreated:
            try:
                handle = ctypes.c_void_p(editor.Handle.ToInt64())
                point = _POINT()
                _send_message(handle, _EM_GETSCROLLPOS, 0, ctypes.byref(point))
                _send_message(handle, _WM_SETREDRAW, 0, 0)
            except Exception:
                handle = None
        editor.SelectAll()
        editor.SelectionColor = C_CODE
        for start, length, kind in syntax_highlight.tokenize(editor.Text):
            color = SYNTAX_COLORS.get(kind)
            if color is None:
                continue
            editor.Select(start, length)
            editor.SelectionColor = color
        editor.Select(sel_start, sel_length)
        editor.SelectionColor = C_CODE
    finally:
        if handle is not None:
            try:
                _send_message(handle, _EM_SETSCROLLPOS, 0, ctypes.byref(point))
                _send_message(handle, _WM_SETREDRAW, 1, 0)
            except Exception:
                pass
            editor.Invalidate()
        _hl['busy'] = False


hl_timer = Timer()
hl_timer.Interval = 300


def _on_hl_tick(sender, args):
    hl_timer.Stop()
    _highlight()


def _on_editor_changed(sender, args):
    if not _hl['busy']:
        hl_timer.Stop()
        hl_timer.Start()


hl_timer.Tick += _on_hl_tick
editor.TextChanged += _on_editor_changed

output = RichTextBox()
output.Dock = DockStyle.Fill
output.ReadOnly = True
output.WordWrap = False
output.ScrollBars = RichTextBoxScrollBars.Both
output.Font = Font('Consolas', 9)
output.Text = 'Uitvoer en foutmeldingen verschijnen hier.'
layout.Controls.Add(output, 0, 3)

buttons = _make_button_bar(FlowDirection.RightToLeft)
layout.Controls.Add(buttons, 0, 4)

close_button = _make_button('Sluiten')
clear_button = _make_button('Script wissen')
save_as_button = _make_button('Opslaan als...')
open_button = _make_button('Script openen...')
run_button = _make_button('Uitvoeren')
buttons.Controls.Add(close_button)
buttons.Controls.Add(clear_button)
buttons.Controls.Add(save_as_button)
buttons.Controls.Add(open_button)
buttons.Controls.Add(run_button)

# ---------------------------------------------------------------- state ---
_state = {
    'history_ids': [],
    'folder_paths': [],
    'source_path': None,
}


def _scripts_folder():
    folder = store.get_setting('last_folder')
    if folder and os.path.isdir(folder):
        return folder
    return history_store.default_scripts_folder()


def _refresh_categories():
    categories = store.categories()
    current_filter = filter_combo.SelectedItem or history_store.ALL_CATEGORIES
    filter_combo.Items.Clear()
    filter_combo.Items.Add(history_store.ALL_CATEGORIES)
    for category in categories:
        filter_combo.Items.Add(category)
    if current_filter in categories or current_filter == history_store.ALL_CATEGORIES:
        filter_combo.SelectedItem = current_filter
    else:
        filter_combo.SelectedItem = history_store.ALL_CATEGORIES

    current_text = category_combo.Text
    category_combo.Items.Clear()
    for category in categories:
        category_combo.Items.Add(category)
    category_combo.Text = current_text or history_store.DEFAULT_CATEGORY


def _refresh_history():
    selected = filter_combo.SelectedItem or history_store.ALL_CATEGORIES
    entries = store.filtered(selected)
    history_list.BeginUpdate()
    history_list.Items.Clear()
    _state['history_ids'] = []
    for entry in entries:
        history_list.Items.Add(history_store.entry_label(entry))
        _state['history_ids'].append(entry['id'])
    history_list.EndUpdate()


def _refresh_folder():
    folder = _scripts_folder()
    folder_box.Text = folder
    files = history_store.list_script_files(folder)
    folder_list.BeginUpdate()
    folder_list.Items.Clear()
    _state['folder_paths'] = []
    for name, full_path in files:
        folder_list.Items.Add(name)
        _state['folder_paths'].append(full_path)
    if not files:
        folder_list.Items.Add('(geen .py-bestanden gevonden)')
    folder_list.EndUpdate()


def _selected_history_entry():
    index = history_list.SelectedIndex
    if index < 0 or index >= len(_state['history_ids']):
        return None
    return store.get(_state['history_ids'][index])


def _load_into_editor(code, name, category, source_path=None):
    editor.Text = code
    hl_timer.Stop()
    _highlight()
    name_box.Text = name or ''
    category_combo.Text = history_store.normalize_category(category)
    _state['source_path'] = source_path
    editor.Focus()


def _load_file(path):
    try:
        code = history_store.read_text_file(path)
    except Exception as error:
        _info('Kan bestand niet lezen:\n{}\n\n{}'.format(path, error))
        return
    name = os.path.splitext(os.path.basename(path))[0]
    category = category_combo.Text or history_store.DEFAULT_CATEGORY
    _load_into_editor(code, name, category, path)


# -------------------------------------------------------------- actions ---
def _append_output(text):
    output.AppendText(text)
    output.AppendText('\r\n')
    output.SelectionStart = output.TextLength
    output.ScrollToCaret()


def _run_script(sender, event):
    source = editor.Text
    if not source.strip():
        forms.alert(
            'Plak eerst een Python-script in het invoerveld.',
            title='Python Script',
            exitscript=False,
        )
        return

    execution_scope = {
        '__name__': '__main__',
        '__revit__': __revit__,
        'doc': doc,
        'uidoc': revit.uidoc,
        'app': doc.Application,
        'DB': DB,
        'UI': UI,
        'forms': forms,
        'revit': revit,
        'script': script,
    }
    captured_output = StringIO()
    previous_stdout = sys.stdout
    previous_stderr = sys.stderr
    status = 'ok'
    output.Clear()
    _append_output('Script wordt uitgevoerd...')
    try:
        sys.stdout = captured_output
        sys.stderr = captured_output
        code_object = compile(source, '<pyRevit Python Script>', 'exec')
        eval(code_object, execution_scope, execution_scope)
    except Exception:
        status = 'fout'
        captured_output.write(traceback.format_exc())
    finally:
        sys.stdout = previous_stdout
        sys.stderr = previous_stderr

    result = captured_output.getvalue()
    captured_output.close()
    output.Clear()
    _append_output(result.rstrip() if result.strip() else 'Script uitgevoerd zonder uitvoer.')

    try:
        entry = store.add_or_update(
            source,
            name=name_box.Text,
            category=category_combo.Text,
            status=status,
            source_path=_state['source_path'],
        )
        if entry is not None and not name_box.Text.strip():
            name_box.Text = entry['name']
        _refresh_categories()
        _refresh_history()
    except Exception as error:
        _append_output('Let op: geschiedenis kon niet worden opgeslagen ({})'.format(error))


def _clear_script(sender, event):
    editor.Clear()
    name_box.Text = ''
    _state['source_path'] = None
    editor.Focus()


def _close_window(sender, event):
    window.Close()


def _open_script(sender, event):
    dialog = OpenFileDialog()
    dialog.Title = 'Python-script openen'
    dialog.Filter = 'Python-scripts (*.py)|*.py|Alle bestanden (*.*)|*.*'
    folder = _scripts_folder()
    if os.path.isdir(folder):
        dialog.InitialDirectory = folder
    if dialog.ShowDialog(window) == DialogResult.OK:
        _load_file(dialog.FileName)


def _save_script_as(sender, event):
    if not editor.Text.strip():
        _info('Er is geen script om op te slaan.')
        return
    dialog = SaveFileDialog()
    dialog.Title = 'Script opslaan als'
    dialog.Filter = 'Python-scripts (*.py)|*.py'
    dialog.DefaultExt = 'py'
    folder = _scripts_folder()
    try:
        if not os.path.isdir(folder):
            os.makedirs(folder)
        dialog.InitialDirectory = folder
    except Exception:
        pass
    base_name = name_box.Text.strip() or 'script'
    for char in '<>:"/\\|?*':
        base_name = base_name.replace(char, '_')
    dialog.FileName = base_name + '.py'
    if dialog.ShowDialog(window) != DialogResult.OK:
        return
    try:
        history_store.write_text_file(dialog.FileName, editor.Text)
    except Exception as error:
        _info('Opslaan mislukt:\n{}'.format(error))
        return
    _state['source_path'] = dialog.FileName
    if not name_box.Text.strip():
        name_box.Text = os.path.splitext(os.path.basename(dialog.FileName))[0]
    _refresh_folder()


def _load_history(sender, event):
    entry = _selected_history_entry()
    if entry is None:
        _info('Selecteer eerst een script in de geschiedenis.')
        return
    _load_into_editor(
        entry.get('code', ''),
        entry.get('name', ''),
        entry.get('category'),
        entry.get('source_path'),
    )


def _delete_history(sender, event):
    entry = _selected_history_entry()
    if entry is None:
        _info('Selecteer eerst een script in de geschiedenis.')
        return
    if not _confirm('"{}" uit de geschiedenis verwijderen?'.format(entry.get('name', ''))):
        return
    store.delete(entry['id'])
    _refresh_categories()
    _refresh_history()


def _recategorize(sender, event):
    entry = _selected_history_entry()
    if entry is None:
        _info('Selecteer eerst een script in de geschiedenis.')
        return
    new_category = forms.ask_for_string(
        default=entry.get('category') or history_store.DEFAULT_CATEGORY,
        prompt='Nieuwe categorie voor "{}":'.format(entry.get('name', '')),
        title='Categorie wijzigen',
    )
    if new_category is None:
        return
    store.set_category(entry['id'], new_category)
    _refresh_categories()
    _refresh_history()


def _filter_changed(sender, event):
    _refresh_history()


def _load_folder_file(sender, event):
    index = folder_list.SelectedIndex
    if index < 0 or index >= len(_state['folder_paths']):
        _info('Selecteer eerst een script in de lijst.')
        return
    _load_file(_state['folder_paths'][index])


def _choose_folder(sender, event):
    dialog = FolderBrowserDialog()
    dialog.Description = 'Kies de map waarin je Python-scripts (bijv. vanuit VS Code) staan'
    dialog.ShowNewFolderButton = True
    folder = _scripts_folder()
    if os.path.isdir(folder):
        dialog.SelectedPath = folder
    if dialog.ShowDialog(window) == DialogResult.OK:
        store.set_setting('last_folder', dialog.SelectedPath)
        _refresh_folder()


def _refresh_folder_click(sender, event):
    _refresh_folder()


def _open_explorer(sender, event):
    folder = _scripts_folder()
    try:
        if not os.path.isdir(folder):
            os.makedirs(folder)
        subprocess.Popen(['explorer.exe', folder])
    except Exception as error:
        _info('Kan map niet openen:\n{}'.format(error))


run_button.Click += _run_script
clear_button.Click += _clear_script
close_button.Click += _close_window
open_button.Click += _open_script
save_as_button.Click += _save_script_as
load_history_button.Click += _load_history
delete_history_button.Click += _delete_history
recategorize_button.Click += _recategorize
history_list.DoubleClick += _load_history
filter_combo.SelectedIndexChanged += _filter_changed
load_file_button.Click += _load_folder_file
folder_list.DoubleClick += _load_folder_file
choose_folder_button.Click += _choose_folder
refresh_folder_button.Click += _refresh_folder_click
explorer_button.Click += _open_explorer
window.CancelButton = close_button

_refresh_categories()
_refresh_history()
_refresh_folder()
run_button.Tag = 'primary'
_apply_theme(window)
_highlight()
warning.ForeColor = C_WARNING


def _on_shown(sender, args):
    # Pas na het tonen heeft de splitter zijn echte breedte; dan pas de
    # linkerkolom vastzetten zodat de knoppen rechts altijd zichtbaar zijn.
    try:
        split.SplitterDistance = LEFT_PANEL_WIDTH
        split.Panel2MinSize = RIGHT_PANEL_MIN
    except Exception:
        pass


window.Shown += _on_shown
window.ShowDialog()
