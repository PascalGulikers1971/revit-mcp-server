import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PUSHBUTTON = os.path.join(
    HERE, '..', 'pyrevit_extension', 'Guli FunForMy.extension',
    'Guly FunForMe.tab', 'Python Scripts.panel', 'Python Script.pushbutton')
sys.path.insert(0, os.path.abspath(PUSHBUTTON))

import syntax_highlight  # noqa: E402


def _kinds(text):
    return dict((text[s:s + n], k) for s, n, k in syntax_highlight.tokenize(text))


def test_keywords_and_control():
    kinds = _kinds('import os\nif x: return None')
    assert kinds['import'] == 'keyword'
    assert kinds['if'] == 'control'
    assert kinds['return'] == 'control'
    assert kinds['None'] == 'constant'


def test_strings_and_comments():
    kinds = _kinds('x = "hoi # geen comment"  # wel comment')
    assert kinds['"hoi # geen comment"'] == 'string'
    assert kinds['# wel comment'] == 'comment'


def test_triple_quoted_string():
    text = 'a = """regel1\nregel2"""'
    kinds = _kinds(text)
    assert kinds['"""regel1\nregel2"""'] == 'string'


def test_def_class_call_decorator_number():
    text = '@staticmethod\ndef run(self):\n    foo(42)\nclass Grid(object): pass'
    kinds = _kinds(text)
    assert kinds['@staticmethod'] == 'decorator'
    assert kinds['def'] == 'keyword'
    assert kinds['run'] == 'function'
    assert kinds['self'] == 'self'
    assert kinds['foo'] == 'call'
    assert kinds['42'] == 'number'
    assert kinds['Grid'] == 'class'
    assert kinds['object'] == 'builtin'


def test_plain_identifier_not_colored():
    assert _kinds('waarde = 1').get('waarde') is None


def test_empty_text():
    assert syntax_highlight.tokenize('') == []
    assert syntax_highlight.tokenize(None) == []
