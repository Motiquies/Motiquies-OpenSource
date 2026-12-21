"""Lock and source-alignment checks for the codec rebuild and narrow E31 metadata edits."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'rebuild/from-upstream'))
import build
import codec_rebuild as codec


class TestCodecSource(unittest.TestCase):
    """Contract tests for codec rebuild pins and source metadata normalization."""

    def test_codec_and_compatibility_targets(self):
        """Codec input and E31 compatibility pins match the server lock and reject tampering."""
        server = build.SOURCES['server']
        key = codec.input_key(build.FILES, server)
        self.assertEqual(codec.PIN['inputSha256'], key)
        self.assertNotEqual(codec.PIN['expectedCandidateSha256'], server[codec.ARTIFACT])
        self.assertEqual(build.FILES['overrides/mods/' + codec.E31][0], server[codec.E31])
        with self.assertRaises(ValueError):
            codec.input_key(build.FILES, {**server, codec.ARTIFACT: key})

    def test_preserve_license_and_java_statements(self):
        """Source alignment keeps license and Java statements while changing line endings only."""
        raw = (codec.MODULE / codec.SOURCE).read_bytes()
        fixed = codec.align_source(raw)
        self.assertTrue(fixed.startswith(b'// SPDX-License-Identifier: MIT\n'))
        self.assertEqual(raw.split(), fixed.split())
        self.assertEqual(len(raw.splitlines()) - 1, len(fixed.splitlines()))
        with self.assertRaises(ValueError):
            codec.align_source(fixed)
        with self.assertRaises(ValueError):
            codec.align_source(raw.split(b'\n', 1)[1])

    def test_local_e31_metadata_is_narrow(self):
        """E31 descriptor rewriting changes exactly one version-range byte and rejects other inputs."""
        raw = (codec.COMMON / 'src/main/resources/META-INF/neoforge.mods.toml').read_bytes()
        result = codec.e31_descriptor(raw)
        self.assertIn(b'versionRange="[21.1.248]"', result)
        self.assertEqual(sum(a != b for a, b in zip(raw, result, strict=True)), 1)
        for invalid in (result, raw * 2):
            with self.assertRaises(ValueError):
                codec.e31_descriptor(invalid)
