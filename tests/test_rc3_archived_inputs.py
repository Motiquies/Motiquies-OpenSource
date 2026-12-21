"""Archived RC3 menu and TrueUUID inputs: optional external pins, archive safety, and narrow metadata."""
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'rebuild/from-upstream'))
import archived_menu as menu
import build
import trueuuid_build as uuid


class ArchivedInputs(unittest.TestCase):
    """Contract tests for archived RC3 menu and TrueUUID inputs."""

    def test_menu_inputs_are_optional_and_not_bundled(self):
        """Archived menu inputs stay optional external pins and are never bundled."""
        self.assertEqual(menu.export(None, {}, build.FILES), {})
        for key, version in [(menu.DRIPPY, 'MVgsDsSB'), (menu.RINKU, 'fl34WaN6')]:
            self.assertEqual(build.SOURCES['modrinth'][key]['version'], version)
            self.assertFalse(any(v[0] == key for v in build.FILES.values()))
            self.assertNotIn(key, build.SOURCES['server'].values())

    def test_reject_wrong_jar_and_runtime_browser(self):
        """Wrong theme JARs fail hashing and runtime-browser inputs fail the active-target guard."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'fake.jar'
            path.write_bytes(b'not an archive')
            with self.assertRaisesRegex(ValueError, 'unexpected theme dependency'):
                menu.export(None, {menu.DRIPPY: path}, build.FILES)
            with self.assertRaisesRegex(ValueError, 'must stay inactive'):
                menu.export(None, {menu.RINKU: path}, {'overrides/mods/Rinku.jar': None})

    def test_constant_pool_key_bounds(self):
        """Class-file identifier decoding enforces UTF-8 length and bounds checks."""
        raw = bytes([1, 0, 3]) + b'abc'
        self.assertEqual(menu.identifier(raw, 0), 'abc')
        for data, pos in [(raw, -1), (raw, 2), (raw[:-1], 0), (raw + b'!', 10), (raw[:-1] + b'/', 0)]:
            with self.assertRaises(ValueError):
                menu.identifier(data, pos)

    def test_uuid_release_only(self):
        """TrueUUID lock selects only release hooks and verifies its SDK classpath digests."""
        spec = uuid.LOCK
        self.assertEqual(build.FILES['overrides/mods/' + spec['artifact']][0], spec['sha256'])
        self.assertEqual(sum(k.endswith('.class') for k in spec['layout']), 104)
        self.assertEqual(len(spec['layout']), len(set(spec['layout'])))
        self.assertEqual(sum('/src/releaseHooks/' in k for k in spec['inputs']), 1)
        self.assertFalse(any('/src/acceptanceHooks/' in k for k in spec['inputs']))
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / next(iter(spec['classpath']))
            bad.write_bytes(b'wrong sdk')
            with self.assertRaisesRegex(ValueError, 'TrueUUID SDK'):
                uuid.classpath([Path(tmp)], lambda p: hashlib.sha256(p.read_bytes()).hexdigest())
