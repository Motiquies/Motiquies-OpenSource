"""Overlay transformation preserves unrelated entries and fails on missing originals or bad metadata."""
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'rebuild/from-upstream'))
import build
import verified_overlays as overlays


class OverlayTests(unittest.TestCase):
    """Contract tests for verified JAR overlay transforms and metadata checks."""

    def test_only_selected_entry_changes(self):
        """Overlay rewrite keeps member order and other entries, leaving the original untouched."""
        with tempfile.TemporaryDirectory() as folder:
            origin = Path(folder) / 'original.jar'
            target = Path(folder) / 'out.jar'
            with zipfile.ZipFile(origin, 'w') as src:
                src.writestr('file.txt', b'old')
                src.writestr('assets/retained.bin', b'kept')
            pin = build.digest(origin)
            overlays.transform(origin, pin, target, 2, 'file.txt', lambda v: v + b'-changed')
            self.assertEqual(pin, build.digest(origin))
            with zipfile.ZipFile(target) as jar:
                self.assertEqual(jar.namelist(), ['file.txt', 'assets/retained.bin'])
                self.assertEqual(jar.read('file.txt'), b'old-changed')
                self.assertEqual(jar.read('assets/retained.bin'), b'kept')
            with self.assertRaises(FileExistsError):
                overlays.transform(origin, pin, target, 2, 'file.txt', bytes)
            for key, count, name in [('0' * 64, 2, 'file.txt'), (pin, 3, 'file.txt'), (pin, 2, 'missing')]:
                output = Path(folder) / 'rejected.jar'
                with self.assertRaises(ValueError):
                    overlays.transform(origin, key, output, count, name, bytes)
                self.assertFalse(output.exists())

    def test_missing_original_or_wrong_metadata_is_fatal(self):
        """Wrong metadata is rejected and unavailable overlay SDKs yield no outputs."""
        with self.assertRaisesRegex(ValueError, 'unexpected original restaurant'):
            overlays.maid_metadata(b'other')
        with tempfile.TemporaryDirectory() as folder:
            args = SimpleNamespace(wand_sdk=Path(folder), map_sdk=None, java_home=Path(folder))
            with self.assertRaisesRegex(ValueError, '8317049'):
                list(overlays.build(args, Path(folder), {}, {}, {}))
            args.wand_sdk = None
            self.assertEqual(list(overlays.build(args, Path(folder), {}, {}, {})), [])
