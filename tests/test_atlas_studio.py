"""Atlas public text and private input boundaries. No rendering libraries required."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


STUDIO = Path(__file__).resolve().parents[1] / 'tools/video-studio'
spec = importlib.util.spec_from_file_location('atlas_kit', STUDIO / 'atlas_kit.py')
kit = importlib.util.module_from_spec(spec)
with patch.object(sys, 'path', [str(STUDIO), *sys.path]):
    spec.loader.exec_module(kit)
vk = kit.vk


class AtlasTests(unittest.TestCase):
    def test_lesson_set(self):
        sheet = vk.read('atlas-checks.json')
        ids = '00 01 01A 01B 01C 01D 02 02B 03 04 06 07 08 09 10 10A 10B 10C 11 11A 11B 12 12A 12B 12C 13 13A'
        self.assertEqual(list(sheet['episodes']), ids.split())
        self.assertEqual(set(sheet['examples']), {'sample', 'uninstall', 'logclip'})
        self.assertEqual(sheet['frame_rate'], 60)
        for field in ['frames', 'chapters', 'subtitles']:
            self.assertEqual(sum(row[field] for row in sheet['episodes'].values()), sheet[field])
        for row in [*sheet['episodes'].values(), *sheet['examples'].values()]:
            self.assertGreater(row['frames'], 0)
            self.assertGreater(row['chapters'], 0)
            self.assertGreater(row['subtitles'], 0)
            for field in ('srt', 'chapter_sha256'):
                self.assertRegex(row[field], r'^[0-9a-f]{64}$')

    def test_voice_preview_is_optional(self):
        base = vk.read('atlas-checks.json')['episodes']['08']
        alt = vk.read('voice-352-checks.json')
        self.assertEqual((base['frames'], alt['frames']), (17659, 20025))
        self.assertEqual((alt['chapters'], alt['subtitles']), (22, 53))
        self.assertEqual((alt['start'], alt['excerpt']), (10669, 5516))
        self.assertEqual(alt['frames'] - base['frames'], alt['excerpt'] - 3150)
        self.assertLessEqual(alt['start'] + alt['excerpt'], alt['frames'])
        shots = list(zip(alt['shot_starts'], alt['shot_lengths'], strict=True))
        self.assertEqual(len(shots), 4)
        self.assertEqual(sum(length for _, length in shots), 5127)
        end = 0
        for start, length in shots:
            self.assertGreaterEqual(start, end)
            self.assertGreater(length, 0)
            end = start + length
        self.assertLessEqual(end, alt['excerpt'])
        for field in ('srt', 'chapter_sha256'):
            self.assertRegex(alt[field], r'^[0-9a-f]{64}$')
            self.assertNotEqual(alt[field], base[field])

    def test_lock_and_gallery(self):
        rows = vk.read('atlas-inputs.json')['files']
        names = {row['path']: row['sha256'] for row in rows}
        self.assertEqual(len(rows), len(set(name.casefold() for name in names)))
        for row in rows:
            self.assertEqual(set(row), {'path', 'bytes', 'sha256', 'kind'})
            self.assertGreater(row['bytes'], 0)
            self.assertRegex(row['sha256'], r'^[a-f0-9]{64}$')
            key = row['path']
            self.assertEqual(key, vk.child(STUDIO, key).relative_to(STUDIO).as_posix())
            self.assertIn(row['kind'], {'visual', 'retouch-cache', 'previous-export'})
            if row['kind'] == 'retouch-cache':
                self.assertTrue(key.startswith('pointers/') and key.endswith('.sqlite'))
            else:
                self.assertIn(Path(key).suffix.lower(), {'.mp4', '.mov', '.jpg', '.jpeg', '.png', '.webp'})
        gallery = vk.read('atlas-timing/gallery/index.json')
        self.assertEqual({'gallery/' + v['name'] for v in gallery.values()},
                         {name for name in names if name.startswith('gallery/')})
        for tag, pointer in gallery.items():
            self.assertEqual(pointer['name'], tag + '.mp4')
            self.assertEqual(pointer['sha256'], names['gallery/' + pointer['name']])

    def test_rejects_tampered_missing_or_ambiguous_inputs(self):
        row = dict(path='a.png', bytes=3, sha256=hashlib.sha256(b'abc').hexdigest(), kind='visual')
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            with patch.object(vk, 'read', return_value=dict(files=[row])):
                with self.assertRaises(ValueError):
                    kit.prepare(base / 'work', media=base)
                self.assertFalse((base / 'work').exists())
                file = base / row['path']
                file.write_bytes(b'xyz')
                with self.assertRaisesRegex(ValueError, 'checksum'):
                    kit.assets(base)
                file.write_bytes(b'abc')
                self.assertEqual(kit.assets(base), [('a.png', file, row['sha256'])])
                incoming = base / 'map.json'
                for content in ['{}', '{"a.png":"a.png","a.png":"a.png"}']:
                    incoming.write_text(content, encoding='utf-8')
                    with self.assertRaises(ValueError):
                        vk.read_map(incoming, 'atlas')
            for wrong in (dict(row, path='../a.png'), dict(row, path='a.zip'), dict(row, kind='sound')):
                with patch.object(vk, 'read', return_value=dict(files=[wrong])):
                    with self.assertRaises(ValueError):
                        kit.assets(base)
            with patch.object(vk, 'read', return_value=dict(files=[row, dict(row, path='A.png')])):
                with self.assertRaisesRegex(ValueError, 'Ambiguous'):
                    kit.assets(base)

    def test_isolated_overlay(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / 'new'
            focus = kit.prepare(folder)
            self.assertEqual(focus, folder.resolve() / 'v2/focus')
            for p in [*list((STUDIO / 'atlas').iterdir()), *list((STUDIO/'atlas-timing').rglob('*'))]:
                if not p.is_file():
                    continue
                self.assertIn(p.suffix, {'.py', '.html', '.json', '.txt'})
                code = p.read_text(encoding='utf-8')
                if p.suffix == '.py':
                    compile(code, p.name, 'exec')
                if p.suffix == '.json':
                    json.loads(code, object_pairs_hook=vk.unique_names)
                target = focus / p.name if p.parent == STUDIO / 'atlas' else folder / p.relative_to(STUDIO / 'atlas-timing')
                self.assertEqual(target.read_bytes(), p.read_bytes())
            self.assertEqual((focus/'wordmark.py').read_bytes(), (STUDIO/'guide/wordmark.py').read_bytes())
            self.assertFalse(any(p.is_file() and p.suffix not in vk.TEXT for p in folder.rglob('*')))
            self.assertNotIn('MQ_PLAN_ONLY', kit.environment(focus, plan=False))
            self.assertEqual(kit.environment(focus)['MQ_PLAN_ONLY'], '1')
            with self.assertRaises(FileExistsError):
                kit.prepare(folder)


if __name__ == '__main__':
    unittest.main()
