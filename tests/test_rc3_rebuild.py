"""Verify RC3 reproduction component locks, server partition uniqueness, pack input hashing, and painting delta."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('rc3', ROOT / 'rebuild/rc3/reproduce.py')
rc3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rc3)


class TestRelease(unittest.TestCase):
    """Contract tests for RC3 reproduction locks and packaging inputs."""

    def test_component_inputs(self):
        """Reproduction lock entries mirror each component's class list with no duplicates."""
        for module, items in (rc3.LOCK['modules'] | rc3.LOCK['serverComponents']).items():
            component = json.loads((rc3.COMPONENTS / module / 'dependencies.lock.json').read_bytes())
            self.assertEqual({e[0] for e in items if e[0].endswith('.class')}, set(component['classes']))
            self.assertEqual(len(items), len({e[0] for e in items}))

    def test_server_partition(self):
        """Server sample names are unique case-insensitively and safe file names are enforced."""
        sample = rc3.LOCK['sampleServer']
        names = list(sample['clientFiles']) + list(sample['external'])
        for m in rc3.LOCK['serverComponents']:
            names.append(json.loads((rc3.COMPONENTS / m / 'dependencies.lock.json').read_bytes())['file'])
        names += [Path(k).name for k in rc3.LOCK['serverOverlay']['files'] if 'DnDesires' in k]
        self.assertEqual(len(names), sample['count'])
        self.assertEqual(len({rc3.safe_name(n).casefold() for n in names}), len(names))
        for bad in ['../escape.jar', 'x\\name.jar', 'C:other.jar', 'foreign.zip']:
            with self.assertRaises(ValueError):
                rc3.safe_name(bad)

    def test_modified_input_stops_before_pack(self):
        """Pack verifies the input archive hash before creating any output."""
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / 'old.zip'
            f.write_bytes(b'wrong')
            with self.assertRaisesRegex(ValueError, 'SHA-256'):
                rc3.pack('standard', f, Path(td), {})
            self.assertEqual(list(Path(td).iterdir()), [f])

    def test_painting_delta(self):
        """Painting translation delta accounts for all source files and edits only first-party keys."""
        delta = json.loads((rc3.PAINT / 'translation-delta.json').read_bytes())
        self.assertEqual(len(rc3.LOCK['paintInputs']) + 4 + len(delta), rc3.LOCK['paintSourceFiles'])
        self.assertTrue(all('motiquies' in key for edits in delta.values() for key in edits))
