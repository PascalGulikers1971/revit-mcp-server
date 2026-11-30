# -*- coding: utf-8 -*-
"""Opslag van scriptgeschiedenis en instellingen voor de Python Script runner.

Pure Python (IronPython 2.7 en CPython 3 compatibel) zodat het testbaar is.
"""
import codecs
import io
import json
import os
import time
import uuid

DEFAULT_CATEGORY = 'Algemeen'
ALL_CATEGORIES = 'Alle'
MAX_ENTRIES = 200

try:
    text_type = unicode  # noqa: F821 (IronPython 2.7)
except NameError:
    text_type = str


def default_store_dir():
    base = os.environ.get('APPDATA') or os.path.expanduser('~')
    return os.path.join(base, 'pyRevit', 'GulyScriptRunner')


def default_scripts_folder():
    documents = os.path.join(os.path.expanduser('~'), 'Documents')
    profile = os.environ.get('OneDrive')
    if profile and os.path.isdir(os.path.join(profile, 'Documents')):
        documents = os.path.join(profile, 'Documents')
    return os.path.join(documents, 'Revit Scripts')


def _to_text(value):
    if value is None:
        return u''
    if isinstance(value, text_type):
        return value
    try:
        return value.decode('utf-8')
    except (AttributeError, UnicodeDecodeError):
        return text_type(value)


def normalize_category(category):
    category = _to_text(category).strip()
    if not category or category == ALL_CATEGORIES:
        return DEFAULT_CATEGORY
    return category


def read_text_file(path):
    with codecs.open(path, 'r', 'utf-8-sig') as handle:
        return handle.read()


def write_text_file(path, text):
    folder = os.path.dirname(path)
    if folder and not os.path.isdir(folder):
        os.makedirs(folder)
    with codecs.open(path, 'w', 'utf-8') as handle:
        handle.write(_to_text(text))


def list_script_files(folder):
    """Geeft gesorteerde lijst van (naam, volledig pad) voor .py-bestanden."""
    if not folder or not os.path.isdir(folder):
        return []
    result = []
    for name in os.listdir(folder):
        full_path = os.path.join(folder, name)
        if name.lower().endswith('.py') and os.path.isfile(full_path):
            result.append((name, full_path))
    result.sort(key=lambda item: item[0].lower())
    return result


class HistoryStore(object):
    def __init__(self, store_dir=None, max_entries=MAX_ENTRIES):
        self.store_dir = store_dir or default_store_dir()
        self.path = os.path.join(self.store_dir, 'history.json')
        self.max_entries = max_entries
        self.entries = []
        self.settings = {}
        self.load()

    def load(self):
        self.entries = []
        self.settings = {}
        if not os.path.isfile(self.path):
            return
        try:
            with io.open(self.path, 'r', encoding='utf-8') as handle:
                data = json.load(handle)
        except (IOError, OSError, ValueError):
            return
        if isinstance(data, dict):
            entries = data.get('entries') or []
            self.entries = [e for e in entries if isinstance(e, dict) and 'code' in e]
            settings = data.get('settings') or {}
            if isinstance(settings, dict):
                self.settings = settings

    def save(self):
        if not os.path.isdir(self.store_dir):
            os.makedirs(self.store_dir)
        data = {'entries': self.entries, 'settings': self.settings}
        payload = json.dumps(data, ensure_ascii=False, indent=2)
        with io.open(self.path, 'w', encoding='utf-8') as handle:
            handle.write(_to_text(payload))

    def get_setting(self, key, default=None):
        return self.settings.get(key, default)

    def set_setting(self, key, value):
        self.settings[key] = value
        self.save()

    def add_or_update(self, code, name=None, category=None, status=None, source_path=None):
        """Voegt een script toe bovenaan; identieke code wordt bijgewerkt in plaats van gedupliceerd."""
        code = _to_text(code)
        if not code.strip():
            return None
        category = normalize_category(category)
        timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
        name = _to_text(name).strip() or u'Script {}'.format(timestamp)

        existing = None
        for entry in self.entries:
            if entry.get('code') == code:
                existing = entry
                break
        if existing is not None:
            self.entries.remove(existing)
            entry = existing
        else:
            entry = {'id': uuid.uuid4().hex, 'code': code}

        entry['name'] = name
        entry['category'] = category
        entry['timestamp'] = timestamp
        entry['status'] = status or entry.get('status') or u''
        if source_path:
            entry['source_path'] = _to_text(source_path)

        self.entries.insert(0, entry)
        del self.entries[self.max_entries:]
        self.save()
        return entry

    def get(self, entry_id):
        for entry in self.entries:
            if entry.get('id') == entry_id:
                return entry
        return None

    def delete(self, entry_id):
        entry = self.get(entry_id)
        if entry is None:
            return False
        self.entries.remove(entry)
        self.save()
        return True

    def set_category(self, entry_id, category):
        entry = self.get(entry_id)
        if entry is None:
            return False
        entry['category'] = normalize_category(category)
        self.save()
        return True

    def categories(self):
        found = set([DEFAULT_CATEGORY])
        for entry in self.entries:
            found.add(normalize_category(entry.get('category')))
        return sorted(found, key=lambda value: value.lower())

    def filtered(self, category=None):
        if not category or category == ALL_CATEGORIES:
            return list(self.entries)
        return [e for e in self.entries if normalize_category(e.get('category')) == category]


def entry_label(entry):
    status = entry.get('status') or u''
    marker = u'[OK] ' if status == u'ok' else (u'[FOUT] ' if status == u'fout' else u'')
    return u'{}{}  ({} | {})'.format(
        marker,
        entry.get('name', u''),
        entry.get('category', DEFAULT_CATEGORY),
        entry.get('timestamp', u''),
    )
