"""Offline, standard-library checks. No video decoder, browser or game required."""

import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

STUDIO = Path(__file__).resolve().parents[1] / "tools/video-studio"
spec = importlib.util.spec_from_file_location("videokit", STUDIO / "videokit.py")
vk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vk)


class VideoSourceTests(unittest.TestCase):
    def test_guide_wordmark(self):
        entry = next(a for a in vk.read("promo-inputs.json")["files"] if a["path"] == "art/logo.mov")
        spec = importlib.util.spec_from_file_location("wordmark", STUDIO / "guide/wordmark.py")
        mark = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mark)
        self.assertEqual(mark.MASTER_SHA256, entry["sha256"])
        with tempfile.TemporaryDirectory() as tmp, patch.dict("os.environ", {}, clear=True):
            out = Path(tmp)
            for page in ("offline.html", "practice.html", "trail_offline.html"):
                source = (STUDIO / "guide" / page).read_text("utf8")
                self.assertEqual(source.count(mark.PLACEHOLDER), 1)
                self.assertNotIn("M4 29V10", source)
                self.assertNotIn("M3 25V11", source)
                preview = mark.brand(source, out)
                self.assertNotIn(mark.PLACEHOLDER, preview)
                self.assertNotIn("Motiquies-motion.png", preview)
            self.assertFalse(list(out.iterdir()))
            wrong = out / "wrong.mov"
            wrong.write_bytes(bytes(entry["bytes"]))
            with patch.dict("os.environ", {"MQ_LOGO_MOV": str(wrong)}):
                with self.assertRaisesRegex(ValueError, "Unrecognized"):
                    mark.brand(source, out)
            with patch.dict("os.environ", {"MQ_LOGO_MOV": str(wrong)}), patch.object(
                mark, "render", return_value=(b"sequence", b"still")
            ):
                for page in ("offline.html", "practice.html", "trail_offline.html"):
                    markup = mark.brand((STUDIO / "guide" / page).read_text("utf8"), out)
                    self.assertEqual(markup.count("Motiquies-motion.png"), 1)
                    self.assertEqual(markup.count("Motiquies.png"), 1)
                    self.assertIn("prefers-reduced-motion: no-preference", markup)
                    self.assertIn('alt="Motiquies"', markup)
                still = out / "画面索引" / "Motiquies.png"
                self.assertEqual(still.read_bytes(), b"still")
                still.write_bytes(b"different artwork")
                with self.assertRaisesRegex(ValueError, "Different wordmark"):
                    mark.brand(source, out)
                self.assertEqual(still.read_bytes(), b"different artwork")

    def test_source_inventory(self):
        allowed = {".py", ".md", ".txt", ".json", ".html", ".ffmeta"}
        for item in STUDIO.rglob("*"):
            if item.is_file() and "__pycache__" not in item.parts:
                relative = item.relative_to(STUDIO)
                self.assertTrue(item.name == "LICENSE" or item.suffix in allowed, relative)
                content = item.read_text("utf8")
                self.assertNotIn("\0", content, relative)
                self.assertNotRegex(content, r"(?i)data:[^,\r\n]{0,120};base64,")
                self.assertNotRegex(
                    content,
                    r"(?i)\b[A-Z]:[/\\](?:Users|ProgramData|CloudMusic|Music|Down|Video)[/\\]",
                )
                if item.suffix == ".py":
                    compile(content, str(relative), "exec")
                if item.suffix == ".json":
                    json.loads(content, object_pairs_hook=vk.unique_names)

    def test_timeline_and_visual_keys(self):
        cuts = vk.read("guide-checks.json")
        self.assertEqual(
            (60, 361315, 351, 780),
            tuple(cuts[k] for k in ("frame_rate", "frames", "chapters", "subtitles")),
        )
        self.assertEqual({f"{i:02}" for i in range(14)} | {"01A", "02B"}, set(cuts["srt"]))
        self.assertEqual(set(cuts["chapter_sha256"]), set(cuts["srt"]))
        for digest in cuts["chapter_sha256"].values():
            self.assertRegex(digest, r"^[a-f0-9]{64}$")
        for project, n in (("guide", 414), ("promo", 42)):
            rows = vk.read(project + "-inputs.json")["files"]
            self.assertEqual(len(rows), n)
            self.assertEqual(len({r["path"].casefold() for r in rows}), n)
            for row in rows:
                key = row["path"]
                self.assertTrue(vk.child(STUDIO, key).is_relative_to(STUDIO))
                self.assertIn(
                    Path(key).suffix.lower(),
                    {".mp4", ".mov", ".png", ".jpg", ".jpeg", ".webp", ".csv", ".zbuf"},
                )
                self.assertGreater(row["bytes"], 0)
                self.assertRegex(row["sha256"], r"^[a-f0-9]{64}$")
        for script in (
            "promo/test_edit.py",
            "spell/test_timeline.py",
            "guide/test_mouse.py",
            "guide/export_timeline.py",
            "guide/check_links.py",
            "guide/practice_qa.py",
            "guide/test_motion.py",
        ):
            self.assertTrue((STUDIO / script).is_file())

    def test_no_external_writes_on_bad_input(self):
        for name in [
            "",
            "..",
            "./bad",
            "../escape",
            "a/../../b",
            "//a",
            "C:/abc",
            r"C:\abc",
            "evil.exe:ab",
            "dir/NUL.png",
            "/a",
            "a.",
            "a//b",
            "a/.. /x",
            "x/\nbad",
        ]:
            with self.subTest(key=name), self.assertRaises(ValueError):
                vk.child(STUDIO, name)
        with self.assertRaises(ValueError):
            vk.outside(STUDIO / "run")
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with self.assertRaises(FileExistsError):
                vk.outside(root)
            out = root / "never_created"
            with self.assertRaises(ValueError):
                vk.prepare(out, root, "promo")
            self.assertFalse(out.exists())
            with self.assertRaises(ValueError):
                vk.prepare(out, None, "..")
            self.assertFalse(out.exists())
            (root / ".git").mkdir()
            with self.assertRaises(ValueError):
                vk.prepare(out)
            self.assertFalse(out.exists())

    def test_visual_map_is_exact_and_copied_not_linked(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            out = root / "work"
            clip = root / "local-name.mp4"
            key = "take/shot.mp4"
            contents = b"test fixture"
            clip.write_bytes(contents)
            mapping = root / "local.json"
            lock = {
                "files": [
                    dict(path=key, bytes=len(contents), sha256=hashlib.sha256(contents).hexdigest())
                ]
            }
            with patch.object(vk, "read", return_value=lock):
                for text in ["{}", '{"a":"bogus"}', '{"a":"b","a":"c"}']:
                    mapping.write_text(text, encoding="utf8")
                    with self.assertRaises(ValueError):
                        vk.prepare(out, project="promo", local_map=mapping)
                    self.assertFalse(out.exists())
                mapping.write_text(json.dumps({key: clip.name}), encoding="utf8")
                clip.write_bytes(b"x" * len(contents))
                with self.assertRaisesRegex(ValueError, "digest"):
                    vk.prepare(out, project="promo", local_map=mapping)
                self.assertFalse(out.exists())
                clip.write_bytes(contents)
                vk.prepare(out, project="promo", local_map=mapping)
                clip.write_bytes(b"new")
                self.assertEqual((out / key).read_bytes(), contents)
                self.assertFalse((out / mapping.name).exists())
                with self.assertRaises(FileExistsError):
                    vk.prepare(out, project="promo", local_map=mapping)


if __name__ == "__main__":
    unittest.main()
