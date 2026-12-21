"""Verify generated community defaults stay pinned and source inputs are verified before materializing."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'rebuild/from-upstream'))
import build
import community_defaults as defaults
import profile_templates as profiles
import search_isolation as isolation
import menu_themes
import storage_defaults


class PublicDefaults(unittest.TestCase):
    """Contract tests for community default generators and their verified inputs."""

    def test_release_content(self):
        """Generated defaults match file locks and keep KubeJS content out of omit/change sets."""
        result = defaults.generated()
        self.assertEqual(len(result), 13)
        for key, data in result.items():
            self.assertEqual(hashlib.sha256(data).hexdigest(), build.FILES[key][0], key)
        for key in result:
            if key.startswith('overrides/kubejs/'):
                name = key.removeprefix('overrides/')
                self.assertNotIn(name, build.LOCK['gameplay']['omit'])
                self.assertNotIn(name, build.LOCK['gameplay']['changed'])
        recipe = json.loads(defaults.cobalt())
        guard, = recipe['neoforge:conditions']
        self.assertEqual(guard['value']['tag'], recipe['ingredient']['tag'])
        self.assertEqual(guard['type'], 'neoforge:not')
        self.assertEqual(guard['value']['type'], 'neoforge:tag_empty')

    def test_profiles_are_locked_and_optional(self):
        """Profile templates materialize only from verified JAR inputs and stay optional."""
        self.assertEqual(profiles.materialize({}, build.FILES), {})
        source = json.loads(profiles.SPEC.read_bytes())
        self.assertEqual(len(source), 18)
        self.assertIn('DistantHorizons.toml', source)
        for key, entry in source.items():
            self.assertIn(profiles.CONFIG + key, build.FILES)
            self.assertIn('overrides/mods/' + entry['jar'], build.FILES)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'invalid.jar'
            path.write_bytes(b'wrong')
            wanted = build.FILES['overrides/mods/' + profiles.KONKRETE][0]
            with self.assertRaisesRegex(ValueError, 'incorrect dependency'):
                profiles.materialize({wanted: path}, build.FILES)

    def test_tacz_and_voice_require_their_own_verified_inputs(self):
        """TACZ and voice templates are external and require matching dependency hashes."""
        tacz = 'overrides/mods/tacz-neoforge-1.21.1-1.2.0-hotfix.jar'
        self.assertEqual(build.SOURCES['modrinth'][profiles.VOICE]['version'], 'dbzBkplC')
        self.assertNotIn(profiles.VOICE, {row[0] for row in build.FILES.values()})
        self.assertNotIn(profiles.VOICE, build.SOURCES['server'].values())
        self.assertEqual(set(json.loads(profiles.VOICE_SPEC.read_bytes())),
                         {'voicechat/voicechat-client.properties', 'voicechat/translations.properties'})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'wrong.jar'
            path.write_bytes(b'wrong')
            for digest in (profiles.VOICE, build.FILES[tacz][0]):
                with self.assertRaisesRegex(ValueError, 'incorrect dependency'):
                    profiles.materialize({digest: path}, build.FILES)

    def test_storage_profiles(self):
        """Storage profile generation is pinned and rejects malformed source locks."""
        files = storage_defaults.generate(build.FILES)
        self.assertEqual(len(files), 2)
        for name, data in files.items():
            self.assertEqual(hashlib.sha256(data).hexdigest(), build.FILES[name][0])
            self.assertNotIn(b'inventoryConnectorMaxSlots', data)
        with self.assertRaisesRegex(ValueError, 'storage profile digest'):
            storage_defaults.generate({name: ['bad'] for name in files})

    def test_historical_themes_are_external(self):
        """Historical menu themes come from a verified JAR and are omitted when unavailable."""
        self.assertEqual(menu_themes.export(None, None, None, None, build.FILES), {})
        expected = {k for k in build.FILES if k.startswith(menu_themes.PREFIX)}
        self.assertEqual(expected, {menu_themes.PREFIX + n + '.json' for n in menu_themes.THEMES})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'wrong.jar'
            path.write_bytes(b'wrong')
            with self.assertRaisesRegex(ValueError, 'unexpected theme dependency'):
                menu_themes.export(path, Path(tmp), Path(tmp), Path(tmp), build.FILES)

    def test_water_defaults_need_verified_chloride_and_nested_library(self):
        """Water defaults require the pinned Chloride JAR and its bundled WaterConfig library."""
        self.assertIn(profiles.CONFIG + 'waterconfig.toml', build.FILES)
        with self.assertRaisesRegex(ValueError, 'incorrect nested WaterConfig'):
            profiles.water_defaults(b'not the bundled library')
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'wrong.jar'
            path.write_bytes(b'wrong')
            wanted = build.FILES['overrides/mods/' + profiles.CHLORIDE][0]
            with self.assertRaisesRegex(ValueError, 'incorrect dependency'):
                profiles.materialize({wanted: path}, build.FILES)

    def test_fragments(self):
        """Fragment slicing validates boundaries, ordering, and overlap."""
        self.assertEqual(profiles.read_fragment([0, 1, 2], [b'abc']), 'bc')
        for triple in [[-1, 0, 1], [0, -1, 2], [0, 1, 5], [0, 0, 1]]:
            with self.assertRaises(ValueError):
                profiles.read_fragment(triple, [b'\0ab'])

    def test_search_target(self):
        """Search isolation targets the pinned Tom's Storage JAR and rejects a changed target."""
        files = dict(build.FILES)
        self.assertEqual(len(isolation.inputs(files)[1]), 5)
        name, = [k for k in files if k.startswith('overrides/mods/toms_storage-neoforge-')]
        files[name] = ['0' * 64, None]
        with self.assertRaisesRegex(ValueError, 'wrong Tom target'):
            isolation.inputs(files)
