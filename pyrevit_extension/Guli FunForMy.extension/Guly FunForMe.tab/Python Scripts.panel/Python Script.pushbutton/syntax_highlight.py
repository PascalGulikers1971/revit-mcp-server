# -*- coding: utf-8 -*-
"""Eenvoudige Python-tokenizer voor syntaxkleuren (IronPython 2.7 / CPython)."""

import re

KEYWORDS = frozenset([
    'and', 'as', 'assert', 'async', 'await', 'class', 'def', 'del', 'exec',
    'global', 'import', 'from', 'in', 'is', 'lambda', 'nonlocal', 'not', 'or',
    'pass', 'print',
])
CONTROL_KEYWORDS = frozenset([
    'break', 'continue', 'elif', 'else', 'except', 'finally', 'for', 'if',
    'raise', 'return', 'try', 'while', 'with', 'yield',
])
CONSTANTS = frozenset(['None', 'True', 'False'])
SELF_WORDS = frozenset(['self', 'cls'])
BUILTINS = frozenset([
    'abs', 'all', 'any', 'bool', 'dict', 'dir', 'enumerate', 'filter', 'float',
    'format', 'getattr', 'hasattr', 'int', 'isinstance', 'issubclass', 'iter',
    'len', 'list', 'long', 'map', 'max', 'min', 'next', 'object', 'open',
    'range', 'repr', 'reversed', 'round', 'set', 'setattr', 'sorted', 'str',
    'sum', 'super', 'tuple', 'type', 'unicode', 'xrange', 'zip',
    'Exception', 'ValueError', 'TypeError', 'KeyError', 'IndexError',
    'AttributeError', 'RuntimeError', 'ImportError', 'IOError', 'OSError',
])

_TOKEN_RE = re.compile(
    r'(?P<comment>#[^\n]*)'
    r'|(?P<string>[rRuUbBfF]{0,2}(?:'
    r'"""[\s\S]*?(?:"""|\Z)'
    r"|'''[\s\S]*?(?:'''|\Z)"
    r'|"(?:\\.|[^"\\\n])*"?'
    r"|'(?:\\.|[^'\\\n])*'?))"
    r'|(?P<decorator>@[A-Za-z_][\w.]*)'
    r'|(?P<number>\b(?:0[xX][0-9a-fA-F]+|\d+\.?\d*(?:[eE][+-]?\d+)?[lLjJ]?)\b)'
    r'|(?P<word>\b[A-Za-z_]\w*\b)'
)
_CALL_RE = re.compile(r'[ \t]*\(')


def tokenize(text):
    """Geeft een lijst (start, lengte, soort) terug voor alle te kleuren tokens.

    Soorten: comment, string, decorator, number, keyword, control, constant,
    self, builtin, function, class, call.
    """
    tokens = []
    previous_word = None
    for match in _TOKEN_RE.finditer(text or ''):
        kind = match.lastgroup
        start = match.start()
        length = match.end() - start
        if kind == 'word':
            word = match.group()
            if previous_word == 'def':
                kind = 'function'
            elif previous_word == 'class':
                kind = 'class'
            elif word in CONTROL_KEYWORDS:
                kind = 'control'
            elif word in KEYWORDS:
                kind = 'keyword'
            elif word in CONSTANTS:
                kind = 'constant'
            elif word in SELF_WORDS:
                kind = 'self'
            elif word in BUILTINS:
                kind = 'builtin'
            elif _CALL_RE.match(text, match.end()):
                kind = 'call'
            else:
                kind = None
            previous_word = word
        else:
            previous_word = None
        if kind is not None:
            tokens.append((start, length, kind))
    return tokens
