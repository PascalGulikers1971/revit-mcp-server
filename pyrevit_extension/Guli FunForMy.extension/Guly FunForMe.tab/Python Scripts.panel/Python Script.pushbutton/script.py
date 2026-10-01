# -*- coding: utf-8 -*-

import sys
import traceback
from StringIO import StringIO

import clr
clr.AddReference('System.Drawing')
clr.AddReference('System.Windows.Forms')

from System.Drawing import Font, Size
from System.Windows.Forms import (
    Button,
    DockStyle,
    FlowDirection,
    FlowLayoutPanel,
    Form,
    FormStartPosition,
    Label,
    Padding,
    RichTextBox,
    RichTextBoxScrollBars,
    RowStyle,
    SizeType,
    TableLayoutPanel,
)
from pyrevit import DB, UI, forms, revit, script


doc = revit.doc
if doc is None:
    forms.alert(
        'Er is geen actief Revit-model geopend.',
        title='Python Script',
    )
    script.exit()


def _make_button(text):
    button = Button()
    button.Text = text
    button.AutoSize = True
    button.Margin = Padding(5, 5, 0, 0)
    return button


window = Form()
window.Text = 'Python Script - {}'.format(doc.Title)
window.StartPosition = FormStartPosition.CenterScreen
window.Size = Size(900, 700)
window.MinimumSize = Size(600, 450)
window.Font = Font('Segoe UI', 9)

layout = TableLayoutPanel()
layout.Dock = DockStyle.Fill
layout.Padding = Padding(10)
layout.ColumnCount = 1
layout.RowCount = 4
layout.RowStyles.Add(RowStyle(SizeType.Absolute, 48))
layout.RowStyles.Add(RowStyle(SizeType.Percent, 65))
layout.RowStyles.Add(RowStyle(SizeType.Percent, 35))
layout.RowStyles.Add(RowStyle(SizeType.Absolute, 42))
window.Controls.Add(layout)

warning = Label()
warning.Dock = DockStyle.Fill
warning.Text = (
    'Scripts draaien met volledige toegang tot Revit, het model en je computer. '
    'Run alleen code die je vertrouwt.'
)
warning.AutoEllipsis = True
layout.Controls.Add(warning, 0, 0)

editor = RichTextBox()
editor.Dock = DockStyle.Fill
editor.AcceptsTab = True
editor.WordWrap = False
editor.ScrollBars = RichTextBoxScrollBars.Both
editor.Font = Font('Consolas', 10)
editor.Text = ''
layout.Controls.Add(editor, 0, 1)

output = RichTextBox()
output.Dock = DockStyle.Fill
output.ReadOnly = True
output.WordWrap = False
output.ScrollBars = RichTextBoxScrollBars.Both
output.Font = Font('Consolas', 9)
output.Text = 'Uitvoer en foutmeldingen verschijnen hier.'
layout.Controls.Add(output, 0, 2)

buttons = FlowLayoutPanel()
buttons.Dock = DockStyle.Fill
buttons.FlowDirection = FlowDirection.RightToLeft
buttons.WrapContents = False
layout.Controls.Add(buttons, 0, 3)

close_button = _make_button('Sluiten')
clear_button = _make_button('Script wissen')
run_button = _make_button('Uitvoeren')
buttons.Controls.Add(close_button)
buttons.Controls.Add(clear_button)
buttons.Controls.Add(run_button)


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
    output.Clear()
    _append_output('Script wordt uitgevoerd...')
    try:
        sys.stdout = captured_output
        sys.stderr = captured_output
        code_object = compile(source, '<pyRevit Python Script>', 'exec')
        eval(code_object, execution_scope, execution_scope)
    except Exception:
        captured_output.write(traceback.format_exc())
    finally:
        sys.stdout = previous_stdout
        sys.stderr = previous_stderr

    result = captured_output.getvalue()
    captured_output.close()
    output.Clear()
    _append_output(result.rstrip() if result.strip() else 'Script uitgevoerd zonder uitvoer.')


def _clear_script(sender, event):
    editor.Clear()
    editor.Focus()


def _close_window(sender, event):
    window.Close()


run_button.Click += _run_script
clear_button.Click += _clear_script
close_button.Click += _close_window
window.CancelButton = close_button
window.ShowDialog()
