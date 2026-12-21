"""Verify history archive pins, member path safety, authenticated settings templates, temporary SDK handling, and DH pass inputs."""
import hashlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'rebuild/from-upstream'))
import build
import dh_pass
import history_inputs as history


def sha(data):
    """Return the SHA-256 hex digest of bytes."""
    return hashlib.sha256(data).hexdigest()


def fixture(path, name, body):
    """Create a one-member ZIP fixture and return its whole-file SHA-256."""
    with zipfile.ZipFile(path, 'x') as output:
        output.writestr(name, body)
    return sha(path.read_bytes())


class TestHistoryInputs(unittest.TestCase):
    """Contract tests for archive-pinned history inputs and settings conversion."""

    def test_known_targets(self):
        """History entries pin distinct override members and load as a no-op without archives."""
        selected = set()
        self.assertEqual(sorted(len(item['members']) for item in history.HISTORY.values()), [4, 37, 45])
        for key, entry in history.HISTORY.items():
            self.assertRegex(key, r'^[a-f0-9]{64}$')
            for name in entry['members']:
                self.assertIsNone(build.FILES[name][1])
                self.assertTrue(name.startswith(('overrides/config/', 'overrides/mods/',
                                                 'overrides/shaderpacks/', 'overrides/kubejs/assets/')))
            selected.update(entry['members'])
        self.assertEqual(len(selected), 47)
        self.assertIn(history.SABLE_PATH, selected)
        self.assertEqual(sum(name.startswith('overrides/mods/') for name in selected), 3)
        self.assertEqual(sum(build.SOURCES['server'].get(Path(name).name) == build.FILES[name][0]
                             for name in selected), 2)
        self.assertEqual(history.load([], build.FILES), ({}, {}))

    def test_pin_archive_and_content_and_allow_overlap(self):
        """History archives must match archive pin and member hash; overlapping sources are allowed."""
        name = 'overrides/config/example.toml'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'one.zip'
            key = fixture(path, name, b'a=1')
            sources = {key: {'members': [name]}}
            files = {name: [sha(b'a=1'), None]}
            with self.assertRaises(ValueError):
                history.load([path], files)
            with patch.object(history, 'HISTORY', sources):
                self.assertEqual(history.load([path], files), ({name: b'a=1'}, {}))
                with self.assertRaises(ValueError):
                    history.load([path, path], files)
                with self.assertRaises(ValueError):
                    history.load([path], {name: [sha(b'a=2'), None]})
                with self.assertRaises(ValueError):
                    history.load([path], {name: [sha(b'a=1'), ['generate']]})
                second = Path(tmp) / 'two.zip'
                with zipfile.ZipFile(second, 'x') as output:
                    output.writestr(name, b'a=1')
                    output.writestr('unused', b'unrelated')
                sources[sha(second.read_bytes())] = {'members': [name]}
                self.assertEqual(history.load([path, second], files), ({name: b'a=1'}, {}))

    def test_unsafe_or_repeated_member(self):
        """Archive member names must be safe overrides paths, unique, and hash-matched."""
        for name in ('/outside', 'overrides/../escape', 'overrides//file', 'overrides/foo:bar',
                     'overrides/x\\y', 'not-overrides/file'):
            with self.subTest(name=name), zipfile.ZipFile(io.BytesIO(), 'w') as output:
                with self.assertRaises(ValueError):
                    list(history.read_members(output, [name], {name: ['unused', None]}))
        name = 'overrides/item'
        with zipfile.ZipFile(io.BytesIO(), 'w') as output:
            with self.assertRaises(ValueError):
                list(history.read_members(output, [name, name], {}))
            with self.assertRaises(ValueError):
                list(history.read_members(output, [name], {name: ['unused', None]}))

    def test_history_settings_are_separate_and_authenticated(self):
        """History settings templates are distinct from archive members and require pinned archives."""
        import history_settings as settings
        declared = {}
        for entry in history.HISTORY.values():
            for name, key in entry['templates'].items():
                self.assertEqual(declared.setdefault(name, key), key)
                self.assertNotIn(name, entry['members'])
                self.assertNotEqual(key, build.FILES[name][0])
        self.assertEqual(set(declared), settings.TEMPLATES)
        self.assertIn(settings.JEI, build.SOURCES['modrinth'])
        self.assertEqual(settings.convert({settings.JEI_CONFIG: b''}, {}, build.FILES), {})
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / 'source.zip'
            key = fixture(src, settings.CONTROLS, b'config_button_main_menu_row = 2')
            decl = {key: dict(members=[], templates={settings.CONTROLS: sha(b'other')})}
            with patch.object(history, 'HISTORY', decl), self.assertRaises(ValueError):
                history.load([src], build.FILES)
            with self.assertRaises(ValueError):
                settings.convert({settings.JEI_DEBUG: b''}, {settings.JEI: src}, build.FILES)

    def test_reordering_preserves_values(self):
        """Settings reformatting preserves every value line while applying fixed key order."""
        import history_settings as settings
        lines = [f'k{n} = {n}\r\n'.encode() for n in range(250)]
        result = settings.reformat(settings.CC, b''.join(lines))
        self.assertEqual(sorted(result.splitlines(keepends=True)), sorted(lines))
        self.assertTrue(result.startswith(lines[22]))
        with self.assertRaises(ValueError):
            settings.reformat(settings.CC, b''.join(lines[:-1]))
        radar = b'{\n' + b'\n' * 23 + b'"a":1,\n"b":2,\n"c":0\n}'
        self.assertEqual(settings.reformat(settings.RADAR, radar),
                         radar.replace(b'"a":1,\n"b":2,', b'"b":2,\n"a":1,'))
        self.assertEqual(settings.reformat(settings.CONTROLS, b'config_button_main_menu_row = 2'),
                         b'config_button_main_menu_row = 0')
        with self.assertRaises(ValueError):
            settings.reformat(settings.CONTROLS, b'not the expected setting')
        with self.assertRaises(ValueError):
            settings.convert({settings.CONTROLS: b'config_button_main_menu_row = 2'}, {}, build.FILES)

    def test_jei_uses_supplied_localization(self):
        """JEI config generation fills localization from supplied strings and fails on missing keys."""
        import history_settings as settings
        prefix = 'jei.config.debug.debug.debugIngredientsEnabled'
        template = ('[debug]\r\n' + '\t# p：placeholder\r\n' * 43).encode()
        data = settings.jei(settings.JEI_DEBUG, template, {prefix: 'test', prefix + '.description': 'fixture'})
        self.assertEqual(len(data.splitlines()), 32)
        self.assertIn(b'test\r\n', data)
        self.assertIn(b'fixture\r\n', data)
        self.assertIn(b'debugIngredientsEnabled = false\r\n', data)
        with self.assertRaises(KeyError):
            settings.jei(settings.JEI_DEBUG, template, {})

    def test_sable_locks(self):
        """The Sable SDK input resolves to the same pinned hash in client and server locks."""
        modules = ['updater', 'menus', 'mobile-lite', *build.LOCK['serverComponents'], *build.EXTRA]
        deps = history.sdk_inputs(build.COMPONENTS, modules)
        self.assertEqual(len(deps), 39)
        self.assertEqual(deps[history.SABLE], build.FILES[history.SABLE_PATH][0])
        self.assertEqual(deps[history.SABLE], build.SOURCES['server'][history.SABLE])

    def test_temporary_sdk_never_replaces_existing_file(self):
        """Compiler SDK generation copies into a temporary directory and never overwrites SDK files."""
        entry = {history.SABLE_PATH: b'fixture'}
        with tempfile.TemporaryDirectory() as tmp:
            sdk = Path(tmp)
            deps = {history.SABLE: sha(b'fixture'), 'loader.jar': sha(b'loader')}
            with patch.object(history, 'sdk_inputs', return_value=deps):
                loader = sdk / 'loader.jar'
                loader.write_bytes(b'bad')
                with self.assertRaises(ValueError), history.compiler_sdk(sdk, entry, None, []):
                    self.fail()
                loader.write_bytes(b'loader')
                with history.compiler_sdk(sdk, entry, None, []) as generated:
                    self.assertNotEqual(generated, sdk)
                    self.assertEqual((generated / history.SABLE).read_bytes(), b'fixture')
                    self.assertEqual((generated / 'loader.jar').read_bytes(), b'loader')
                self.assertFalse(generated.exists())
                self.assertFalse((sdk / history.SABLE).exists())
                (sdk / history.SABLE).write_bytes(b'wrong')
                with self.assertRaises(ValueError), history.compiler_sdk(sdk, entry, None, []):
                    self.fail()
                self.assertEqual((sdk / history.SABLE).read_bytes(), b'wrong')
                (sdk / history.SABLE).write_bytes(b'fixture')
                with history.compiler_sdk(sdk, entry, None, []) as found:
                    self.assertEqual(found, sdk)

    def test_dh_pass_frozen_inputs(self):
        """DH pass locks, license/meta restoration, and repackaging failures are deterministic."""
        entries = dh_pass.DEPS['classpath']
        self.assertEqual(len(entries), 129)
        self.assertIn(entries[0]['sha256'], build.SOURCES['modrinth'])
        self.assertEqual(entries[1]['sha256'], build.FILES['overrides/mods/' + Path(entries[1]['path']).name][0])
        license_body = (dh_pass.PROJECT / dh_pass.LICENSE).read_bytes()
        self.assertTrue(license_body.startswith(dh_pass.restore(dh_pass.LICENSE, license_body)))
        with self.assertRaises(ValueError):
            dh_pass.restore(dh_pass.LICENSE, b'changed')
        with self.assertRaises(ValueError):
            dh_pass.restore(dh_pass.META, b'unknown')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'wrong.jar'
            fixture(path, 'unknown', b'unexpected')
            with self.assertRaises(ValueError):
                dh_pass.repackage(path, Path(tmp) / 'out.jar', '')
            self.assertFalse((Path(tmp) / 'out.jar').exists())
