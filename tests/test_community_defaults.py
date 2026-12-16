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


class PublicDefaults(unittest.TestCase):
    def test_release_content(self):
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
        self.assertEqual(profiles.materialize({}, build.FILES), {})
        source = json.loads(profiles.SPEC.read_bytes())
        self.assertEqual(len(source), 13)
        for key, entry in source.items():
            self.assertIn(profiles.CONFIG + key, build.FILES)
            self.assertIn('overrides/mods/' + entry['jar'], build.FILES)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'invalid.jar'
            path.write_bytes(b'wrong')
            wanted = build.FILES['overrides/mods/' + profiles.KONKRETE][0]
            with self.assertRaisesRegex(ValueError, 'incorrect dependency'):
                profiles.materialize({wanted: path}, build.FILES)

    def test_fragments(self):
        self.assertEqual(profiles.read_fragment([0, 1, 2], [b'abc']), 'bc')
        for triple in [[-1, 0, 1], [0, -1, 2], [0, 1, 5], [0, 0, 1]]:
            with self.assertRaises(ValueError):
                profiles.read_fragment(triple, [b'\0ab'])

    def test_search_target(self):
        files = dict(build.FILES)
        self.assertEqual(len(isolation.inputs(files)[1]), 5)
        name, = [k for k in files if k.startswith('overrides/mods/toms_storage-neoforge-')]
        files[name] = ['0' * 64, None]
        with self.assertRaisesRegex(ValueError, 'wrong Tom target'):
            isolation.inputs(files)
