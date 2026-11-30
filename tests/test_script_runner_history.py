# -*- coding: utf-8 -*-
import importlib.util
import json
from pathlib import Path

MODULE_PATH = (
    Path(__file__).resolve().parents[1]
    / 'pyrevit_extension'
    / 'Guli FunForMy.extension'
    / 'Guly FunForMe.tab'
    / 'Python Scripts.panel'
    / 'Python Script.pushbutton'
    / 'history_store.py'
)


def _load():
    spec = importlib.util.spec_from_file_location('history_store', MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


hs = _load()


def test_add_and_dedupe(tmp_path):
    store = hs.HistoryStore(str(tmp_path))
    first = store.add_or_update('print(1)', name='een', category='Grids', status='ok')
    store.add_or_update('print(2)', name='twee')
    again = store.add_or_update('print(1)', name='een bis', category='Grids', status='fout')
    assert len(store.entries) == 2
    assert store.entries[0]['id'] == first['id'] == again['id']
    assert store.entries[0]['name'] == 'een bis'
    assert store.entries[0]['status'] == 'fout'


def test_empty_code_is_ignored(tmp_path):
    store = hs.HistoryStore(str(tmp_path))
    assert store.add_or_update('   ') is None
    assert store.entries == []


def test_default_name_and_category(tmp_path):
    store = hs.HistoryStore(str(tmp_path))
    entry = store.add_or_update('x = 1')
    assert entry['name'].startswith('Script ')
    assert entry['category'] == hs.DEFAULT_CATEGORY


def test_trim_to_max_entries(tmp_path):
    store = hs.HistoryStore(str(tmp_path), max_entries=3)
    for i in range(5):
        store.add_or_update('print({})'.format(i))
    assert [e['code'] for e in store.entries] == ['print(4)', 'print(3)', 'print(2)']


def test_categories_and_filter(tmp_path):
    store = hs.HistoryStore(str(tmp_path))
    store.add_or_update('a', category='Grids')
    store.add_or_update('b', category='Views')
    store.add_or_update('c')
    assert store.categories() == ['Algemeen', 'Grids', 'Views']
    assert [e['code'] for e in store.filtered('Grids')] == ['a']
    assert len(store.filtered(hs.ALL_CATEGORIES)) == 3
    assert len(store.filtered(None)) == 3


def test_delete_and_set_category(tmp_path):
    store = hs.HistoryStore(str(tmp_path))
    entry = store.add_or_update('a')
    assert store.set_category(entry['id'], 'Sheets')
    assert store.get(entry['id'])['category'] == 'Sheets'
    assert store.delete(entry['id'])
    assert not store.delete(entry['id'])
    assert not store.set_category('onbekend', 'x')


def test_persistence_and_settings(tmp_path):
    store = hs.HistoryStore(str(tmp_path))
    store.add_or_update('print("é")', name='Ünïcode', category='Tést')
    store.set_setting('last_folder', 'C:\\Scripts')
    reloaded = hs.HistoryStore(str(tmp_path))
    assert reloaded.entries[0]['name'] == 'Ünïcode'
    assert reloaded.entries[0]['code'] == 'print("é")'
    assert reloaded.get_setting('last_folder') == 'C:\\Scripts'
    assert reloaded.get_setting('missing', 'x') == 'x'


def test_corrupt_json_is_tolerated(tmp_path):
    (tmp_path / 'history.json').write_text('{niet geldig', encoding='utf-8')
    store = hs.HistoryStore(str(tmp_path))
    assert store.entries == []
    store.add_or_update('a')
    data = json.loads((tmp_path / 'history.json').read_text(encoding='utf-8'))
    assert len(data['entries']) == 1


def test_list_script_files(tmp_path):
    (tmp_path / 'b.py').write_text('', encoding='utf-8')
    (tmp_path / 'A.py').write_text('', encoding='utf-8')
    (tmp_path / 'notes.txt').write_text('', encoding='utf-8')
    (tmp_path / 'sub.py').mkdir()
    names = [name for name, _ in hs.list_script_files(str(tmp_path))]
    assert names == ['A.py', 'b.py']
    assert hs.list_script_files(str(tmp_path / 'bestaat-niet')) == []
    assert hs.list_script_files('') == []


def test_read_write_roundtrip(tmp_path):
    path = tmp_path / 'nieuw' / 'script.py'
    hs.write_text_file(str(path), 'print("ë€")\n')
    assert hs.read_text_file(str(path)) == 'print("ë€")\n'
    path.write_bytes(b'\xef\xbb\xbfx = 1\n')
    assert hs.read_text_file(str(path)) == 'x = 1\n'


def test_normalize_category():
    assert hs.normalize_category('') == hs.DEFAULT_CATEGORY
    assert hs.normalize_category(None) == hs.DEFAULT_CATEGORY
    assert hs.normalize_category(hs.ALL_CATEGORIES) == hs.DEFAULT_CATEGORY
    assert hs.normalize_category('  Grids ') == 'Grids'


def test_entry_label():
    label = hs.entry_label({'name': 'X', 'category': 'C', 'timestamp': 'T', 'status': 'fout'})
    assert label == '[FOUT] X  (C | T)'
    assert hs.entry_label({'name': 'Y', 'status': 'ok'}).startswith('[OK] Y')
