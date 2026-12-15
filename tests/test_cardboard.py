import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'rebuild/from-upstream'))
import build
import cardboard


class CardboardTest(unittest.TestCase):
    def test_courier_condition_only(self):
        import courier
        payload = {'example': ['sample']}
        changed = courier.conditional(payload)
        conditions = changed.pop('neoforge:conditions')
        self.assertEqual(payload, changed)
        self.assertEqual(conditions, [{'type': 'neoforge:mod_loaded', 'modid': 'create_factory_logistics'}])
        with self.assertRaises(ValueError):
            courier.conditional({'neoforge:conditions': []})

    def test_player_defaults_are_seed_values(self):
        seed = build.player_defaults()
        self.assertEqual(hashlib.sha256(seed).hexdigest(), build.FILES['overrides/configureddefaults/options.txt'][0])
        data = dict(v.split(':', 1) for v in seed.decode().splitlines())
        self.assertEqual(len(data), 8)
        self.assertEqual(data['version'], '3955')
        self.assertEqual(data['key_key.inventory'], 'key.keyboard.e')
        self.assertEqual(data['key_hotKey.fxntstorage.toggle_backpack'], 'key.keyboard.v')
        self.assertEqual(data['key_key.toms_storage.open_terminal'], 'key.keyboard.b')
        self.assertEqual(data['key_gui.xaero_new_waypoint'], 'key.keyboard.unknown')
        self.assertEqual(data['autoJump'], 'true')
        self.assertEqual(data['soundCategory_music'], '0.0')

    def test_dual_targets(self):
        name = cardboard.SPEC['file']
        target = cardboard.SPEC['sha256']
        self.assertEqual(build.FILES['overrides/mods/' + name][0], target)
        self.assertEqual(build.SOURCES['server'][name], target)
        self.assertNotEqual(cardboard.OLD, target)

    def test_reject_incorrect_input_before_reading_zip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'not-the-old-jar'
            path.write_bytes(b'not an archive')
            with self.assertRaises(ValueError):
                cardboard.legacy_block(path)

    def test_language_and_tag_scope(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'fixture.jar'
            with zipfile.ZipFile(path, 'w') as output:
                for lang in cardboard.LANG:
                    output.writestr(lang, '{"' + cardboard.KEY + '":"fixture","unrelated":"test"}')
                output.writestr(cardboard.AXES, '{"values":["unrelated","' + cardboard.BLOCK + '"]}')
                for i in range(10):
                    output.writestr('assets/fluidlogistics/fixture/' + cardboard.ID + str(i), b'fixture')
                output.writestr('assets/other/fixture/' + cardboard.ID, b'not included')
            with patch.object(cardboard, 'OLD', hashlib.sha256(path.read_bytes()).hexdigest()):
                files = cardboard.legacy_block(path)
            self.assertEqual(len(files), 13)
            self.assertNotIn(b'unrelated', b''.join(files.values()))
            self.assertNotIn(b'not included', b''.join(files.values()))
