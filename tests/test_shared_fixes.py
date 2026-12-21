"""Verify shared-fix pins require rebuilt targets, HotBath ordering, and verified original inputs."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'rebuild/from-upstream'))
import build as direct
import shared_fixes as shared


class SharedFixesTest(unittest.TestCase):
    """Contract tests for shared-fix pins and verified source handling."""

    def test_pins_are_shared_only_after_rebuild(self):
        """Shared providers must use distinct rebuilt target hashes, not original inputs."""
        inputs = shared.providers(direct.FILES, direct.SOURCES['server'])
        self.assertEqual(len(inputs), 4)
        targets = {spec['productionSha256'] for _, spec in inputs.values()}
        self.assertTrue(targets.isdisjoint(inputs))
        self.assertEqual(len(targets), 4)
        with self.assertRaises(ValueError):
            shared.providers(direct.FILES, {})
        names = dict(direct.FILES)
        names['overrides/mods/tracks-neoforge-1.21.1-1.0.1.jar'] = ['0' * 64, None]
        with self.assertRaises(ValueError):
            shared.providers(names, direct.SOURCES['server'])

    def test_hotbath_container_order(self):
        """HotBath ordering requires a unique anchor and rejects duplicates or missing anchors."""
        self.assertEqual(shared.hotbath_order(['x', 'y', 'a'], 'x'), ['a', 'y', 'x'])
        for names in (['x', 'x'], ['z']):
            with self.assertRaises(ValueError):
                shared.hotbath_order(names, 'x')

    @patch('shared_fixes.subprocess.run')
    def test_no_implicit_download_and_wrong_original_refused(self, run):
        """Shared builds skip missing inputs, refuse wrong originals, and never invoke unverified producers."""
        sources = shared.providers(direct.FILES, direct.SOURCES['server'])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args = SimpleNamespace(shared_sdk=root, java_home=root, hotbath_source=None)
            invalid = root / 'bad.jar'
            invalid.write_bytes(b'not the locked input')
            with patch('builtins.print'):
                self.assertFalse(list(shared.build_shared(args, root, sources, {})))
                with self.assertRaises(ValueError):
                    list(shared.build_shared(args, root, sources, {next(iter(sources)): invalid}))
                h = next(k for k, (mod, _) in sources.items() if mod.name == shared.HOT)
                # Never invoke the producer with an unverified source file.
                args.hotbath_source = invalid
                with patch('shared_fixes.digest', side_effect=[h, 'broken source']):
                    with self.assertRaises(ValueError):
                        list(shared.build_shared(args, root, sources, {h: invalid}))
            run.assert_not_called()
