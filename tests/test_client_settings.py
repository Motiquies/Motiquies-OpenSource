"""Verify seed client settings, legacy comment conversion, resource-pack defaults, and CDN path safety."""
import json
from pathlib import Path
import sys
import tomllib
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'rebuild/from-upstream'))
import build
import client_settings as settings
import fetch


class ClientSettingsTest(unittest.TestCase):
    """Contract tests for generated client settings and download URLs."""

    def test_seed_settings(self):
        """Generated seed settings match their pinned hashes and key defaults."""
        raw = settings.settings()
        self.assertEqual(len(raw), 8)
        for key, value in raw.items():
            self.assertEqual(build.digest(value.encode()), build.FILES['overrides/config/' + key][0])
        self.assertEqual(json.loads(raw['imblocker.json'])['basicSettings']['recoveredScreens'], [])
        self.assertIn('enableFileHost: false', raw['libjf_web_v1.json5'])
        self.assertEqual(tomllib.loads(raw['immersive_paintings/common_config.toml'])['maxUserImageWidth'], 4096)
        self.assertTrue(tomllib.loads(raw['immersive_paintings/client_config.toml'])['showOtherPlayersPaintings'])

    def test_legacy_comments_only(self):
        """Legacy C2ME conversion touches only known comment lines and rejects unexpected input."""
        values = [b'foo=10\r\n'] * 194
        for ix, number in [(24, 19), (151, 97), (192, 57)]:
            values[ix] = f'\t# (Default: {number}) label\r\n'.encode()
        fixture = b''.join(values)
        converted = settings.legacy_c2me(fixture)
        self.assertEqual(converted.splitlines()[192], b'\t# (Default: 30) label')
        self.assertEqual(converted.count(b'foo=10\r\n'), 191)
        for wrong in (converted, fixture.replace(b'\t#', b'\tx'), b''):
            with self.assertRaises(ValueError):
                settings.legacy_c2me(wrong)

    def test_resource_pack_defaults(self):
        """Fabric default resource-pack data has the pinned header and compressed payload."""
        import gzip
        raw = settings.fabric_default()
        self.assertEqual(build.digest(raw), build.FILES['overrides/data/fabricDefaultResourcePacks.dat'][0])
        self.assertEqual(raw[4:8], bytes(4))
        self.assertTrue(gzip.decompress(raw).endswith(b'\x00\x15sodium_programmer_art\x00'))

    def test_do_not_use_unverified_script_text(self):
        """Local metadata omits unverified KubeJS scripts and rejects altered generators."""
        import io
        import zipfile
        self.assertNotIn('overrides/kubejs/server_scripts/main.js', build.local_metadata({}))
        with io.BytesIO() as buffer:
            with zipfile.ZipFile(buffer, 'w') as archive:
                archive.writestr('dev/latvian/mods/kubejs/script/ScriptManager.class', b'altered')
            with self.assertRaisesRegex(ValueError, 'unexpected KubeJS script generator'):
                settings.script_example(buffer)

    def test_cdn_name_is_not_a_general_path(self):
        """CurseForge CDN URLs encode known filenames and reject traversal or query-like names."""
        village = next(e for e in fetch.SOURCES['curseforge'].values() if e['fileID'] == 7996778)
        self.assertTrue(fetch.official_url(village).endswith('/7996/778/Epic%20Villages%201.3.0%20%281.21%2B%29.jar'))
        for name in ('different (1.21+).jar', 'x?file=1.jar', '../test.jar', 'x%2Fy.jar', 'name\\file.jar'):
            with self.assertRaises(ValueError):
                fetch.official_url(dict(village, file=name))
