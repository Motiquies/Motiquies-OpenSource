"""Exact hashes and negative controls, no vendor or game fixtures."""
import io
import json
from pathlib import Path
import sys
import unittest
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'rebuild/from-upstream'))
import build
import animation_settings
import core_profiles as core
import scarecrow
import townscape_client as town


class HistoricalClient(unittest.TestCase):
    """Contract tests for historical client profiles, settings, and guard overlays."""

    def test_core_selection(self):
        """Core selection removes pinned entries once and rejects re-selecting absent entries."""
        source = {'mixins': sorted(core.REVIVAL) + ['keep'], 'client': sorted(core.MENU)}
        shared = core.select(source, core.REVIVAL)
        self.assertEqual(shared, {'mixins': ['keep'], 'client': sorted(core.MENU)})
        self.assertEqual(core.select(shared, core.MENU), {'mixins': ['keep'], 'client': []})
        self.assertEqual(len(source['mixins']), 3)
        with self.assertRaisesRegex(ValueError, 'selection'):
            core.select(shared, core.REVIVAL)
        pinned, = [v for v in build.SOURCES['dependencies'] if v['fileID'] == 9028046]
        self.assertEqual(pinned['sha256'], core.ORIGINAL)

    def test_settings(self):
        """Generated animation settings match file locks and keep the pinned animation count."""
        settings = animation_settings.settings()
        self.assertEqual(len(settings), 5)
        for path, data in settings.items():
            self.assertEqual(build.digest(data), build.FILES[path][0], path)
        self.assertEqual(len(animation_settings.bindings()['selected_animations']), 14)

    def test_guard_targets(self):
        """Scarecrow compatibility guard requires pinned runtime and Cookery API targets."""
        data = build.SOURCES
        self.assertEqual(len(scarecrow.inputs(build.FILES, data['server'], data['dependencies'])[1]), 7)
        with self.assertRaisesRegex(ValueError, 'runtime target'):
            fake = dict(data['server'])
            fake['kaleidoscopecookery-1.4.1.7-migration.3-neoforge+mc1.21.1.jar'] = '0' * 64
            scarecrow.inputs(build.FILES, fake, data['dependencies'])
        with self.assertRaisesRegex(ValueError, 'Cookery API'):
            scarecrow.inputs(build.FILES, data['server'], [dict(x, sha256='0' * 64) for x in data['dependencies']])

    def test_notice_overrides(self):
        """Townscape notice overrides are omitted from gameplay diffs, pinned, and keep warning flags."""
        self.assertEqual(len(town.messages()), 2)
        for path, data in town.messages().items():
            self.assertIn(path.removeprefix('overrides/'), build.LOCK['gameplay']['omit'])
            self.assertEqual(build.digest(data), build.FILES[path][0])
            self.assertTrue(json.loads(data)['declaration.warning'])

    def test_language_boundary(self):
        """Language adaptation rewrites only notice keys, preserving formatting and unrelated keys."""
        notices = dict.fromkeys(['declaration.warning', 'declaration.suggestion_title'] +
                                [f'declaration.test{i}' for i in range(8)], 'example')
        source = json.dumps(dict(notices, untouched='same'), indent=2).replace('\n', '\r\n').encode()
        for lang in ('zh_cn', 'en_us'):
            adapted, original = town.translations(lang, source)
            self.assertEqual(json.loads(adapted)['untouched'], 'same')
            self.assertEqual(original, notices)
        with self.assertRaisesRegex(ValueError, 'language input'):
            town.translations('en_us', b'{}')

    def test_archive_keeps_unrelated_members(self):
        """Archive encoding rejects compression mismatches and retains unrelated members."""
        buffer = io.BytesIO()
        key = town.LANG + 'zh_cn.json'
        with zipfile.ZipFile(buffer, 'w', compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr('LICENSE', b'own test notice')
            z.writestr(key, b'original')
        with zipfile.ZipFile(buffer) as z:
            stream = zlib.compress(b'updated', wbits=-15)
            with self.assertRaisesRegex(ValueError, 'compression mismatch'):
                town.encode(z, {key: (b'wrong', stream)})
            result = town.encode(z, {key: (b'updated', stream)})
        with zipfile.ZipFile(io.BytesIO(result)) as z:
            self.assertEqual(z.read('LICENSE'), b'own test notice')
            self.assertEqual(z.read(key), b'updated')
            self.assertIsNone(z.testzip())
