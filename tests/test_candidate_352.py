"""Cross-check the reviewed offline build and the separate video edit without private inputs."""
import hashlib
import json
import runpy
from types import SimpleNamespace
from pathlib import Path
import unittest

REPO = Path(__file__).resolve().parents[1]
BUILD = REPO / "tools/releases/release-352"
STUDIO = REPO / "tools/video-studio"

def read(p):
    return json.loads(p.read_bytes())

class Candidate352(unittest.TestCase):
    def test_candidate13(self):
        audit = read(BUILD / "audit/client.json")
        repeat = read(BUILD / "audit/rebuild-13.json")
        self.assertEqual((audit['source'], audit['target']), ('3.5.1','3.5.2'))
        sources = read(BUILD / 'sources.json')
        self.assertEqual(len(sources), repeat['source_files'])
        for path, sha in sources.items():
            p = (BUILD / path).resolve()
            self.assertTrue(p.is_relative_to(BUILD))
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),sha,path)
        self.assertFalse(audit['published'])
        self.assertEqual(audit['signatures_created'], 0)
        self.assertFalse(repeat['signed'])
        for section, prefix in [('full','delivery'),('unsigned_mq1','unsigned'),('changed_files','changes')]:
            for path, sha in audit[section].items():
                self.assertEqual(repeat["identical_files"][f"{prefix}/{path}"], sha)
        common = 'Motiquies-3.5.2-CurseForge.zip'
        self.assertNotEqual(audit['full'][common], audit['unsigned_mq1'][common])
        self.assertEqual(audit['delta_bytes'],426992)
        self.assertEqual(set(audit['mq1_payloads']), set(audit['changed_files'])-{'mods/motiquies-updater.jar'})
        self.assertEqual(audit['bootstrap_handoff']['target'], audit['changed_files']['mods/motiquies-updater.jar'])

    def test_manual_updater_uses_shipped_members(self):
        manual = SimpleNamespace(**runpy.run_path(str(BUILD / 'updater-only/manual_352.py')))
        release = read(BUILD / 'audit/release-13.json')
        audit = read(BUILD / 'audit/client.json')
        self.assertEqual((manual.STD_BYTES, manual.STD_SHA),
                         (release['github'][manual.STANDARD]['bytes'], release['github'][manual.STANDARD]['sha256']))
        for name, size, digest_sha in [(manual.MENU, manual.MENU_BYTES, manual.MENU_SHA),
                                       (manual.JAR, manual.JAR_BYTES, manual.JAR_SHA)]:
            self.assertEqual(release['standardMembers'][name], {'bytes': size, 'sha256': digest_sha})
            self.assertEqual(digest_sha, audit['changed_files']['mods/' + name])

    def test_author_input(self):
        lock = read(BUILD / "inputs.lock.json")
        addon = lock['jadeliquid']
        self.assertIs(addon['default_enabled'], False)
        for filename, key in [('LICENSE','license_sha256'), ('build_jade.py','builder_sha256'),
                              ('jade-liquid-0.1.0-mqs352.patch','patch_sha256')]:
            data = (BUILD / 'jade' / filename).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), addon[key], filename)
        self.assertIn(addon['notice'],(BUILD/'jade/LICENSE').read_text('utf8'))
        for name, sha in lock['source'].items():
            file = (BUILD.parent/name).resolve()
            self.assertTrue(file.is_relative_to(BUILD.parent.resolve()))
            self.assertEqual(hashlib.sha256(file.read_bytes().replace(b'\r\n', b'\n')).hexdigest(),sha,name)
        self.assertEqual(lock['sdk'],read(BUILD/'spell/inputs.lock.json')['sdk'])

    def test_android_edits(self):
        baseline = read(STUDIO / 'atlas-checks.json')['episodes']
        revised = read(STUDIO / 'android-352/timing.json')
        voice = read(STUDIO / 'voice-352-checks.json')
        fps = revised['fps']
        self.assertEqual(fps,60)
        self.assertEqual(list(baseline),list(revised['episodes']))
        self.assertEqual(revised['total'], dict(frames=484524,chapters=454,captions=1052,episodes=27))
        for key,val in revised['total'].items():
            if key != 'episodes':
                self.assertEqual(val,sum(row[key] for row in revised['episodes'].values()))
        for key, original in baseline.items():
            fresh = revised['episodes'][key]
            if key=='08':
                self.assertEqual(fresh['frames'],voice['frames']-878+(77+138)*fps)
            elif key=='13':
                self.assertEqual(fresh['frames'],original['frames']-1022+(76+126)*fps)
            else:
                self.assertEqual(fresh['frames'],original['frames'])
                self.assertEqual(fresh['captions'],original['subtitles'])
                self.assertEqual(fresh['chapters'],original['chapters'])
        for src in (STUDIO/'android-352').iterdir():
            if src.suffix=='.py':
                compile(src.read_text('utf8'),src.name,'exec')

if __name__ == '__main__':
    unittest.main()
