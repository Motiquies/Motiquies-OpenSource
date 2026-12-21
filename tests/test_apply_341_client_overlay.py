"""Tests for tools/apply_341_client_overlay.py: manifest hashes, archived and external staging, and refusal paths."""
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "tools/apply_341_client_overlay.py"
BASE = ROOT / "archive/rc4c-handoff/rebuild-baseline/release-3.4.1-client-overlay"

spec = importlib.util.spec_from_file_location("apply_341_client_overlay", MODULE)
overlay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(overlay)


class Apply341ClientOverlayTests(unittest.TestCase):
    """Contract tests for the pinned 3.4.1 client overlay tool."""

    def test_manifest_hashes_match_archived_sources(self):
        """Each archived overlay source matches the manifest size and SHA-256."""
        manifest = overlay.load_manifest(BASE)
        files = manifest["files"]
        self.assertEqual(len(files), 28)
        self.assertEqual(sum(1 for entry in files.values() if entry["archived"]), 22)
        self.assertEqual(sum(1 for entry in files.values() if not entry["archived"]), 6)
        for release_path, entry in files.items():
            if not entry["archived"]:
                continue
            source = overlay.overlay_source(BASE, release_path, entry, manifest["sourceNames"])
            self.assertEqual(source.stat().st_size, entry["bytes"], release_path)
            self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(), entry["sha256"], release_path)

    def test_apply_writes_archived_files_and_reports_external(self):
        """Archived entries are written once; pending external entries are reported and idempotent."""
        manifest = overlay.load_manifest(BASE)
        files = manifest["files"]
        with tempfile.TemporaryDirectory() as temp:
            staging = Path(temp).resolve() / "stage"
            (staging / "overrides").mkdir(parents=True)
            (staging / "manifest.json").write_text(
                json.dumps({"manifestType": "minecraftModpack", "overrides": "overrides"}), encoding="utf-8")
            result = overlay.apply(staging)
            self.assertEqual(result["written"], 22)
            self.assertEqual(len(result["missing_external"]), 6)
            for release_path, entry in files.items():
                target = staging / release_path
                if entry["archived"]:
                    self.assertEqual(target.stat().st_size, entry["bytes"])
                    self.assertEqual(hashlib.sha256(target.read_bytes()).hexdigest(), entry["sha256"])
                else:
                    self.assertFalse(target.exists())
            again = overlay.apply(staging)
            self.assertEqual((again["written"], again["unchanged"]), (0, 22))

    def test_external_cache_completes_all_files(self):
        """A cache match by size and hash satisfies external entries, and missing ones fail when required."""
        manifest = overlay.load_manifest(BASE)
        files = manifest["files"]
        with tempfile.TemporaryDirectory() as temp:
            staging = Path(temp).resolve() / "stage"
            cache = Path(temp).resolve() / "cache"
            (staging / "overrides").mkdir(parents=True)
            cache.mkdir()
            (staging / "manifest.json").write_text("{}", encoding="utf-8")
            # Create a tiny synthetic manifest to exercise cache lookup and pending/required paths.
            test_base = Path(temp).resolve() / "base"
            test_base.mkdir()
            data = b"PK\x05\x06" + b"\x00" * 18
            digest = hashlib.sha256(data).hexdigest()
            (cache / "pinned-external.zip").write_bytes(data)
            (test_base / "manifest.json").write_text(json.dumps({
                "schema": 1, "release": "3.4.1", "containerPrefix": "overrides/",
                "files": {
                    "overrides/shaderpacks/pinned-external.zip": {
                        "bytes": len(data), "sha256": digest, "class": "external-client-shaderpack",
                        "archived": False,
                    }
                },
            }), encoding="utf-8")
            result = overlay.apply(staging, external_cache=cache, require_external=True, base=test_base)
            self.assertEqual(result["written"], 1)
            self.assertEqual(result["missing_external"], [])
            target = staging / "overrides/shaderpacks/pinned-external.zip"
            self.assertEqual(target.read_bytes(), data)
            with self.assertRaises(ValueError):
                overlay.apply(staging, require_external=True, base=test_base)

    def test_apply_refuses_unexpected_existing_file(self):
        """A differing staged target is refused unless explicit replacement is requested."""
        with tempfile.TemporaryDirectory() as temp:
            staging = Path(temp).resolve()
            (staging / "overrides").mkdir()
            (staging / "manifest.json").write_text("{}", encoding="utf-8")
            target = staging / "overrides/config/computercraft-server.toml"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                overlay.apply(staging)
            result = overlay.apply(staging, replace_existing=True)
            self.assertEqual(result["written"], 22)

    def test_check_only_does_not_write(self):
        """Check-only mode reports pending writes without creating staged files."""
        with tempfile.TemporaryDirectory() as temp:
            staging = Path(temp).resolve()
            (staging / "overrides").mkdir()
            (staging / "manifest.json").write_text("{}", encoding="utf-8")
            result = overlay.apply(staging, check_only=True)
            self.assertEqual(result["written"], 22)
            self.assertEqual(result["unchanged"], 0)
            self.assertFalse((staging / "overrides/config").exists())


if __name__ == "__main__":
    unittest.main()
