"""Cross-check migration locks, normalized source/binary integrity, and Potted Farms revision guard."""
import hashlib
import json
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
    """Contract tests for migration input locks, source hashing, and revision guards."""

    def test_lock_cross_checks_both_sides(self):
        """Respawn and port JARs agree across client/server locks and templates are pinned override files."""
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
        """Text sources normalize CRLF while binaries stay raw, and path escapes are rejected."""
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
        """Unbreaking adjustment requires the pinned condition anchor in the source."""
        with self.assertRaisesRegex(ValueError, 'condition'):
            ports.adjust_unbreaking(b'return 1\n')

    def test_in_repository_archive_satisfies_locked_inputs(self):
        """Every locked text input exists in archive/migration-baseline; PNGs are in the asset manifest."""
        archive = ROOT / 'archive/migration-baseline'
        lock = migration.LOCK
        expected = dict(lock['respawn']['sources'])
        for spec in lock['ports'].values():
            base = spec.get('base', '')
            for key, digest in spec['inputs'].items():
                expected[(base + '/' if base else '') + key] = digest
        for spec in lock['clientTemplates'].values():
            expected[spec['source']] = spec['sha256']
        trueuuid = json.loads((ROOT / 'rebuild/from-upstream/trueuuid.lock.json').read_bytes())
        for key, digest in trueuuid['inputs'].items():
            expected['trueuuid-login-proxy-fix/' + key] = digest
        assets = migration.ASSETS['assets']
        for key, digest in expected.items():
            path = archive / 'projects/ports' / key
            if key in assets:
                self.assertEqual(assets[key]['sha256'], digest)
                self.assertEqual(assets[key]['bytes'] > 0, True)
                self.assertFalse(path.is_file())
            else:
                self.assertTrue(path.is_file(), 'missing locked input: ' + key)
                self.assertEqual(migration.source(archive, key, digest), path.read_bytes().replace(b'\r\n', b'\n')
                                 if path.suffix.lower() not in {'.png', '.jpg', '.ogg'} else path.read_bytes())
        self.assertIn('trueuuid-login-proxy-fix/LICENSE', {
            p.relative_to(archive / 'projects/ports').as_posix()
            for p in (archive / 'projects/ports/trueuuid-login-proxy-fix').glob('LICENSE')
        })

    def test_binary_cache_fallback(self):
        """A missing locked PNG can be supplied from --cache by its SHA-256."""
        with tempfile.TemporaryDirectory() as tmp:
            checkout = Path(tmp) / 'checkout'
            (checkout / 'projects/ports').mkdir(parents=True)
            cache = Path(tmp) / 'cache'
            cache.mkdir()
            data = b'\x89PNG\r\n\x1a\n' + b'locked'
            (cache / 'anything.bin').write_bytes(data)
            digest = hashlib.sha256(data).hexdigest()
            self.assertEqual(migration.source(checkout, 'icon.png', digest, [cache]), data)
            with self.assertRaises(FileNotFoundError):
                migration.source(checkout, 'missing.png', digest, [])
