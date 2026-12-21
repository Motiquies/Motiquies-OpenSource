"""Menu asset locks, supplied texture validation, and abort-on-target-change contracts."""
import hashlib
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'rebuild/from-upstream'))
import build
import menu_assets as menu


class MenuAssetsTest(unittest.TestCase):
    """Contract tests for menu resource inputs and target pins."""

    def test_known_target_and_no_public_art(self):
        """Menu inputs are pinned hashes and no supplied art is redistributed in the module."""
        self.assertEqual(len(menu.LOCK), 12)
        self.assertEqual(len(menu.SPEC['classes']), 53)
        for name, key in menu.LOCK.items():
            self.assertEqual(Path(name).name, name)
            self.assertRegex(key, r'^[a-f0-9]{64}$')
            self.assertFalse((menu.MODULE / 'resources' / menu.ART / name).exists())
        self.assertEqual(build.FILES['overrides/mods/' + menu.SPEC['file']][0], menu.SPEC['sha256'])

    def test_reject_missing_wrong_or_outside_textures(self):
        """Supplied textures must exist, match their pin, and use simple PNG names."""
        data = b'fixture'
        sha = hashlib.sha256(data).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            with self.assertRaises(ValueError):
                menu.supplied(folder)
            (folder / 'test.png').write_bytes(data)
            with patch.object(menu, 'LOCK', {'test.png': sha}):
                self.assertEqual(menu.supplied(folder), {menu.ART + 'test.png': data})
                (folder / 'test.png').write_bytes(b'changed')
                with self.assertRaises(ValueError):
                    menu.supplied(folder)
            for name in ('../outside.png', 'C:alias.png', 'sub\\path.png', 'bad.jpg'):
                with patch.object(menu, 'LOCK', {name: sha}):
                    with self.assertRaisesRegex(ValueError, 'invalid menu texture name'):
                        menu.supplied(folder)

    def test_changed_client_target_aborts_before_compile(self):
        """A drifted client JAR target stops the menu build before any file is created."""
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            args = SimpleNamespace(sdk=folder, menu_art=folder)
            with self.assertRaisesRegex(ValueError, 'changed menu target'):
                menu.build_menu(args, folder, {'overrides/mods/' + menu.SPEC['file']: ['0' * 64]})
            self.assertEqual(list(folder.iterdir()), [])
