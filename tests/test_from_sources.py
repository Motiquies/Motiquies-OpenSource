import hashlib
import importlib.util
from pathlib import Path
import unittest
import sys

ROOT = Path(__file__).resolve().parents[1]
DIRECT = ROOT / 'rebuild/from-upstream'
sys.path.insert(0, str(DIRECT))
import build as builder


class SourceRebuild(unittest.TestCase):
    def test_patchouli_history_is_narrow(self):
        self.assertTrue(hasattr(builder, 'book_metadata'))
        source = b'versionRange="[21.1.241]"\n# 21.1.241'
        self.assertEqual(builder.book_metadata(source), b'versionRange="[21.1.248]"\n# 21.1.241')
        for invalid in (b'', source + source, b'versionRange="[21.1.240]"'):
            with self.assertRaises(ValueError):
                builder.book_metadata(invalid)

    def test_client_config_order_and_endings(self):
        self.assertTrue(hasattr(builder, 'restore_config'))
        recipe = dict(index=[1, 0, 'speed = 10'], newline='\r\n', end=True)
        self.assertEqual(builder.restore_config(b'b = false\na = true\nspeed = 1', recipe),
                         b'a = true\r\nb = false\r\nspeed = 10\r\n')
        with self.assertRaises(ValueError):
            builder.restore_config(b'one line', recipe)

    def test_direct_reconstruction_includes_our_seven_mods(self):
        import json
        metadata = DIRECT / 'components.json'
        self.assertTrue(metadata.exists(), 'missing original component reconstruction records')
        records = json.loads(metadata.read_bytes())
        ids = {'gd656-online-roster','lookup-cache','phantom-fluid','pottery','railways-atlas-compat',
               'wilderness-dynamic-jei','wilderness-sable-portal-compat'}
        self.assertTrue(ids.issubset(records))
        for name in ids:
            reference = json.loads((ROOT / 'modules/rc3' / name / 'dependencies.lock.json').read_bytes())
            self.assertEqual(builder.FILES['overrides/mods/' + reference['file']][0], reference['sha256'])
            keys = [item[0] for item in records[name]]
            self.assertEqual(set(k for k in keys if k.endswith('.class')), set(reference['classes']))
            self.assertEqual(len(keys), len(set(keys)))

    def test_pack_only_known_components(self):
        self.assertTrue(hasattr(builder, 'component_resource'))
        with self.assertRaises(ValueError):
            builder.component_resource('pottery', '../README.md')
        with self.assertRaises(ValueError):
            builder.component_resource('menus', 'META-INF/MANIFEST.MF')
