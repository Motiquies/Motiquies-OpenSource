import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'rebuild/from-upstream'))
import build
import migration_inputs as migration
import migration_ports as ports


class TestMigrationInputs(unittest.TestCase):
    def test_lock_cross_checks_both_sides(self):
        lock = migration.LOCK
        self.assertEqual(len(lock['ports']), 4)
        for spec in [lock['respawn'], *lock['ports'].values()]:
            name = spec['artifact']
            self.assertEqual(build.FILES['overrides/mods/' + name][0], spec['sha256'])
            self.assertEqual(build.SOURCES['server'][name], spec['sha256'])
        self.assertEqual(len(lock['clientTemplates']), 3)
        for name in lock['clientTemplates']:
            self.assertTrue(name.startswith('overrides/config/'))
            self.assertIn(name, build.FILES)

    def test_normalized_source_and_binary_integrity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = root / 'projects/ports'
            base.mkdir(parents=True)
            data = b'first\r\nsecond\r\n'
            for name in ('src.java', 'icon.png'):
                path = base / name
                path.write_bytes(data)
                expected = data if name.endswith('.png') else data.replace(b'\r\n', b'\n')
                digest = hashlib.sha256(expected).hexdigest()
                self.assertEqual(migration.source(root, name, digest), expected)
                path.write_bytes(data + b'x')
                with self.assertRaisesRegex(ValueError, 'mismatch'):
                    migration.source(root, name, digest)
            (root / 'outside').write_bytes(b'test')
            with self.assertRaisesRegex(ValueError, 'outside'):
                migration.source(root, '../../outside', '')

    def test_wrong_potted_farms_revision_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'condition'):
            ports.adjust_unbreaking(b'return 1\n')
