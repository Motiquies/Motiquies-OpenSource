"""Checks for the source-only painting rebuild. No game materials in these fixtures."""
import hashlib
import io
import sys
import unittest
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'rebuild/from-upstream'))
import build
import guards


class PaintRebuildTests(unittest.TestCase):
    """Contract tests for source-only painting rebuild inputs and archive stamps."""

    def test_gradle_dates(self):
        """Guard packing stamps an explicit Gradle-compatible ZIP timestamp."""
        raw = [b'fixture']
        stamp = (2026, 8, 19, 14, 11, 6)
        data = guards.pack(['file'], raw, [zlib.compress(raw[0], wbits=-15)], stamps=[stamp])
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            self.assertEqual(archive.getinfo('file').date_time, stamp)
            self.assertEqual(archive.read('file'), raw[0])

    def test_source_edit_and_checks(self):
        """Painting source edits normalize newlines, verify the result hash, and reject bad ranges."""
        import painting
        result = b'first\nnew\nthird\n'
        rule = dict(sha256=hashlib.sha256(result).hexdigest(), edits=[[1, 2, ['new']]])
        self.assertEqual(painting.apply_changes(b'first\r\nold\r\nthird\r\n', rule), result)
        with self.assertRaises(ValueError):
            painting.apply_changes(b'bad\nold\nthird\n', rule)
        for bad in ([[1, 2, ['x']], [1, 1, ['y']]], [[-1, 2, []]], [[0, 500, []]]):
            with self.assertRaises(ValueError):
                painting.apply_changes(result, dict(rule, edits=bad))

    def test_paint_targets(self):
        """Painting locks cover expected class counts, unique order, SDK JARs, and client pins."""
        import painting
        spec = painting.SPEC
        self.assertEqual(len(spec['serverClasses']), 90)
        self.assertEqual(len(spec['clientClasses']), 91)
        self.assertEqual(len(spec['rgbClasses']), 6)
        self.assertEqual(len(spec['serverOrder']), len(set(spec['serverOrder'])))
        self.assertEqual({k for k in spec['serverOrder'] if k.endswith('.class')}, set(spec['serverClasses']))
        self.assertEqual(spec['serverSha256'], build.SOURCES['server'][spec['server']])
        self.assertEqual(len(painting.RGB['java']), 5)
        self.assertTrue(set(painting.RGB['java']).issubset(build.LOCK['paintInputs']))
        self.assertEqual(len(painting.SDK_JARS), 4)
        self.assertEqual(len(painting.jarjar()['jars']), 4)
        self.assertTrue(set(spec['rgbClasses']).isdisjoint(painting.CLIENT['classes']))
        self.assertEqual(painting.CLIENT['sha256'], build.FILES['overrides/mods/' + painting.CLIENT['file']][0])

    def test_legacy_image_and_corrected_source_differ(self):
        """Pinned RGB sources stay under expected paths and reading rejects unpinned files."""
        import painting
        self.assertTrue(all('..' not in p and p.startswith('common/src/main/java/')
                            for p in painting.RGB['java']))
        self.assertEqual(len(painting.SPEC['extraSources']), 7)
        with self.assertRaises(ValueError):
            painting.read_pinned(ROOT, '../test.java', '0' * 64)
        with self.assertRaises(ValueError):
            painting.read_pinned(ROOT, 'README.md', '0' * 64)
