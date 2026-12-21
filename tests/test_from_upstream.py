"""Broad coverage of rebuild/from-upstream locks and helpers: server/client overlay targets,
generated settings, guard layout and deterministic archives, downloads, restaurant workpoint
inputs, and CurseForge cache routing."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'rebuild/from-upstream'))
import build as direct
import dh_budget as budget
import fetch as downloader


class TestDirect(unittest.TestCase):
    """Contract tests for the rebuild/from-upstream lock and build helpers."""

    def test_server_overlay_targets_are_distinct_from_clients(self):
        """Server-only overlay specs resolve allowed inputs and differ from client targets."""
        selected = direct.overlay_specs(direct.SOURCES['server'])
        self.assertEqual(len(selected), 3)
        allowed = set(direct.SOURCES['modrinth']) | {v['sha256'] for v in direct.SOURCES['dependencies']}
        for _, spec in selected:
            self.assertIn(spec['inputSha256'], allowed)
            self.assertEqual(spec['outputSha256'], direct.SOURCES['server'][spec['artifact']])
            self.assertNotEqual(spec['outputSha256'], direct.FILES.get(
                'overrides/mods/' + spec['artifact'], [None])[0])
        with self.assertRaises(ValueError):
            direct.overlay_specs({})

    def test_generated_settings_and_attribute_limits(self):
        """Generated settings match file locks and attribute range edits stay narrow."""
        import pack_settings as settings
        for name, data in settings.client_defaults().items():
            self.assertEqual(hashlib.sha256(data).hexdigest(), direct.FILES[name][0])
        template = {'modify_range': {'value': False, '//default': False},
                    'min': {'value': 0.0, '//default': 0.0}, 'max': {'value': 10.0, '//default': 10.0}}
        item = settings.attribute(json.dumps(template).encode(), 0.0, 60000000.0)
        self.assertEqual(item.count(b'6.0E7'), 2)
        self.assertEqual(json.loads(item)['min'], template['min'])
        template['modify_range']['value'] = True
        with self.assertRaises(ValueError):
            settings.attribute(json.dumps(template).encode(), 0.0, 100.0)

    def test_guard_inputs_and_layout(self):
        """Guard modules pin exact inputs and derive a duplicate-free deterministic archive layout."""
        import guards
        self.assertEqual(len(guards.MODULES), 5)
        for slug in guards.MODULES:
            module = direct.ROOT / 'modules/server-guards' / slug
            spec = json.loads((module / 'module.json').read_bytes())
            provenance = json.loads((module / 'PROVENANCE.json').read_bytes())
            path, checksum = guards.target(spec, provenance, direct.FILES, direct.SOURCES['server'])
            self.assertEqual(checksum, direct.FILES['overrides/mods/' + path][0])
            with self.assertRaises(ValueError):
                guards.target(spec, provenance, direct.FILES, {path: 'changed'})
            expected = guards.layout(spec)
            self.assertEqual(expected[:2], ['META-INF/', 'META-INF/MANIFEST.MF'])
            self.assertEqual(len(expected), len(set(expected)))
            self.assertEqual(set(n for n in expected if not n.endswith('/')),
                             set(spec['classes'] + spec['resources'] + ['META-INF/MANIFEST.MF']))
            self.assertTrue(all(name not in expected for name in spec['packageNotices']))
            with self.assertRaises(ValueError):
                guards.layout(dict(spec, resources=spec['resources'] + ['../unexpected']))
            with self.assertRaises(ValueError):
                guards.layout(dict(spec, classes=spec['classes'] * 2))

    def test_local_resources_are_pinned_and_optional(self):
        """Optional carrier resources are pinned separately from guard module layouts."""
        import guards
        self.assertNotIn(guards.CARRIER, guards.MODULES)
        path = 'assets/minecraft/models/item/netherite_horse_armor.json'
        self.assertEqual(guards.normalized(path, b'a\r\nb\nc'), b'a\r\nb\r\nc')
        module = direct.ROOT / 'modules/server-guards' / guards.CARRIER
        spec = json.loads((module / 'module.json').read_bytes())
        provenance = json.loads((module / 'PROVENANCE.json').read_bytes())
        names = guards.local_entries(provenance)
        self.assertEqual(len(names), 2)
        self.assertTrue(all(n.startswith('assets/minecraft/textures/') for n in names))
        self.assertTrue(set(names).isdisjoint(guards.layout(spec)))
        name, sha = guards.target(spec, provenance, direct.FILES, direct.SOURCES['server'])
        self.assertEqual(direct.SOURCES['server'][name], sha)
        with self.assertRaises(ValueError):
            guards.local_entries(dict(provenance, excludedAssets=provenance['excludedAssets'][:1]))
        with self.assertRaises(ValueError):
            guards.require_client(Path('unused'), lambda path: 'incorrect')

    def test_guard_archive_reader(self):
        """Guard packing preserves member order, payloads, directory flags, and fixed timestamps."""
        import guards
        import io
        import zipfile
        import zlib
        names = ['META-INF/', 'META-INF/MANIFEST.MF', 'A.class']
        payloads = [b'', b'Manifest-Version: 1.0\r\n\r\n', b'fixture\r\n']
        compressed = [zlib.compress(b, level=6, wbits=-15) for b in payloads]
        result = guards.pack(names, payloads, compressed)
        with zipfile.ZipFile(io.BytesIO(result)) as z:
            self.assertEqual(z.namelist(), names)
            self.assertEqual([z.read(n) for n in names], payloads)
            self.assertTrue(z.getinfo(names[0]).is_dir())
            self.assertTrue(all(i.date_time == (1980, 2, 1, 0, 0, 0) for i in z.infolist()))
        with self.assertRaises(ValueError):
            guards.pack(names, payloads, compressed[:-1])

    def test_guard_normalization_and_license_retention(self):
        """Text resources normalize line endings while class/manifest bytes and notices are preserved."""
        import guards
        self.assertEqual(guards.normalized('mod.json', b'a\r\nb'), b'a\nb')
        self.assertEqual(guards.normalized('A.class', b'\r\n'), b'\r\n')
        self.assertEqual(guards.normalized('META-INF/MANIFEST.MF', b'\r\n'), b'\r\n')
        spec = json.loads((direct.ROOT / 'modules/server-guards/create-chute-unload-guard/module.json').read_bytes())
        files = [p for p in guards.layout(spec) if not p.endswith('/')]
        with self.assertRaises(ValueError):
            guards.audit_entries(files, spec)
        with self.assertRaises(ValueError):
            guards.audit_entries(files + spec['packageNotices'] + ['unlisted'], spec)
        guards.audit_entries(files + spec['packageNotices'], spec)

    def test_maps_require_original_source(self):
        """Map chain requires the pinned source and stages SDK files without altering originals."""
        from map_chain import patch_source, stage_sdk
        with self.assertRaisesRegex(ValueError, 'HashUtils'):
            patch_source(b'wrong version')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            record = {'path': 'game/mods/mapsyncer-motiquies-snapshot-neoforge-1.21.1.jar',
                      'sha256': hashlib.sha256(b'fresh').hexdigest()}
            local = root / record['path']
            local.parent.mkdir(parents=True)
            local.write_bytes(b'old')
            fresh = root / local.name
            fresh.write_bytes(b'fresh')
            stage_sdk([record], root, root / 'build', fresh)
            self.assertEqual((root / 'build' / record['path']).read_bytes(), b'fresh')
            self.assertEqual(local.read_bytes(), b'old')
            with self.assertRaises(ValueError):
                stage_sdk([dict(record, path='../bad')], root, root / 'other', fresh)

    def test_mobile_source_inputs(self):
        """Mobile-lite inputs separate SDK, DH, and Iris pins and require the full classpath."""
        lock = json.loads((direct.COMPONENTS / 'mobile-lite/dependencies.lock.json').read_bytes())
        sdk, dh, iris = direct.mobile_inputs(lock)
        self.assertEqual(len(sdk), 8)
        self.assertIn(dh, direct.SOURCES['modrinth'])
        self.assertEqual(iris, next(r['sha256'] for r in direct.SOURCES['dependencies'] if r['fileID'] == 8242804))
        self.assertFalse(any('menus' in r['file'] or 'local' in r['file'] for r in sdk))
        self.assertEqual(lock['sha256'], direct.FILES['overrides/mods/' + lock['file']][0])
        lock['classpath'].pop()
        with self.assertRaises(ValueError):
            direct.mobile_inputs(lock)

    def test_availability_of_exact_loot_input(self):
        """End City overlay refuses to patch an unrecognized source version."""
        from overlays import end_city
        with self.assertRaisesRegex(ValueError, 'End City'):
            end_city(b'wrong version')

    def test_supplemental_sources(self):
        """Legacy archives and license inputs remain optional and hash-verified."""
        self.assertEqual(direct.legacy_files(None), {})
        self.assertEqual(len(direct.LEGACY_PATHS), 3)
        self.assertEqual(direct.speed_hash(), direct.FILES['overrides/mods/' + direct.SPEED][0])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'old.zip'
            path.write_bytes(b'incorrect')
            with self.assertRaisesRegex(ValueError, 'legacy archive'):
                direct.legacy_files(path)
            self.assertEqual(direct.license_inputs([Path(tmp)]), {})
            for filename in ('LICENSE', 'gpl-3.0.txt'):
                (Path(tmp) / filename).write_bytes(b'unrelated')
            self.assertEqual(direct.license_inputs([Path(tmp)]), {})

    def test_legacy_whitelist(self):
        """Legacy extraction accepts only whitelisted members whose bytes match pins."""
        import zipfile
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'fixture.zip'
            members = {name: name.encode() for name in direct.LEGACY_PATHS}
            with zipfile.ZipFile(path, 'w') as archive:
                for name, data in members.items():
                    archive.writestr(name, data)
                archive.writestr('../unrelated', b'ignored')
            with patch.object(direct, 'LEGACY_SHA', direct.digest(path)):
                with self.assertRaisesRegex(ValueError, 'incorrect legacy member'):
                    direct.legacy_files(path)
                fixture = {k: [direct.digest(v), None] for k, v in members.items()}
                with patch.dict(direct.FILES, fixture):
                    self.assertEqual(direct.legacy_files(path), members)

    def test_local_metadata(self):
        """Synthesized local metadata matches file locks and omits excluded licenses."""
        files = direct.local_metadata({})
        self.assertGreaterEqual(len(files), 11)
        for name, raw in files.items():
            self.assertEqual(direct.digest(raw), direct.FILES[name][0], name)
        self.assertNotIn('overrides/licenses/Create-Factory-Controller/LICENSE.txt', files)

    def test_ftb_author_maven(self):
        """FTB Maven entries stay pinned across client/server locks and reject unsafe coordinates."""
        for sha, entry in direct.SOURCES['ftb'].items():
            mod, version = entry['artifact'], entry['version']
            name = f'{mod}-{version}.jar'
            self.assertEqual(sha, direct.FILES['overrides/mods/' + name][0])
            self.assertEqual(sha, direct.SOURCES['server'][name])
            self.assertEqual(downloader.LOCK[sha], entry)
            self.assertEqual(downloader.ftb_url(entry),
                             f'https://maven.ftb.dev/releases/dev/ftb/mods/{mod}/{version}/{name}')
            for invalid in (dict(entry, artifact='unrelated'), dict(entry, version='../')):
                with self.assertRaises(ValueError):
                    downloader.ftb_url(invalid)

    def test_veil_pinned_maven(self):
        """Veil Maven URLs are derived from locked entries and reject drift or query strings."""
        name = 'veil-neoforge-1.21.1-4.1.3.jar'
        key = direct.FILES['overrides/mods/' + name][0]
        self.assertEqual(key, direct.SOURCES['server'][name])
        entry = direct.SOURCES['veil'][key]
        self.assertEqual(entry, downloader.LOCK[key])
        self.assertEqual(downloader.veil_url(entry),
                         'https://maven.blamejared.com/foundry/veil/veil-neoforge-1.21.1/4.1.3/' + name)
        for url in ['http://maven.blamejared.com/' + name, entry['url'] + '?file=x',
                    entry['url'].replace('4.1.3', '4.1.4')]:
            with self.assertRaises(ValueError):
                downloader.veil_url(dict(entry, url=url))

    def test_mineastr_github_asset(self):
        """MineAstr CDN redirects are accepted only for the exact pinned release URL."""
        name = 'mineastr-neoforge-1.21.1-0.8.jar'
        key = direct.FILES['overrides/mods/' + name][0]
        self.assertNotIn(name, direct.SOURCES['server'])
        self.assertEqual(downloader.LOCK[key]['url'], downloader.MINEASTR)
        allowed = downloader.MINEASTR_CDN + '?example=value'
        first = downloader.Request(downloader.MINEASTR)
        handler = downloader.MineAstrRedirect()
        def redirect(request, destination, status=302):
            """Invoke the redirect handler with a fixed response fixture."""
            return handler.redirect_request(request, None, status, '', {}, destination)
        second = redirect(first, allowed)
        self.assertEqual(second.full_url, allowed)
        self.assertIsNone(redirect(second, allowed))
        self.assertIsNone(redirect(first, allowed, 301))
        for url in (allowed.replace('https:', 'http:'), allowed.replace('1314608752', '0'),
                    allowed.replace('.com/', '.com.example/'), allowed + '#fragment', allowed + '#'):
            self.assertIsNone(redirect(first, url))
        self.assertIsNone(downloader.NoRedirect().redirect_request(first, None, 302, '', {}, allowed))
        with tempfile.TemporaryDirectory() as path:
            (Path(path) / (key + '.jar')).write_bytes(b'incorrect')
            with self.assertRaises(ValueError):
                downloader.fetch(Path(path), key)

    def test_restaurant_workpoint_inputs(self):
        """Restaurant workpoint spec pins source inputs and builds only from verified classpath JARs."""
        import workpoint
        from types import SimpleNamespace
        spec = workpoint.SPEC
        name = spec['artifact']
        self.assertEqual(spec['sha256'], direct.SOURCES['server'][name])
        self.assertEqual(spec['sha256'], direct.FILES['overrides/mods/' + name][0])
        self.assertEqual(len(spec['classes']), 3)
        self.assertEqual(len(spec['sourceFiles']), 5)
        for path, key in spec['sourceFiles'].items():
            self.assertTrue(workpoint.checked(workpoint.BASE, path, key).is_file())
        restaurant, maid = spec['classpath'][-2:]
        self.assertEqual(restaurant['sha256'], direct.SOURCES['server'][restaurant['fileName']])
        self.assertEqual(maid['sha256'], next(x['sha256'] for x in direct.SOURCES['dependencies']
                                             if x['fileID'] == 8061852))
        with tempfile.TemporaryDirectory() as path:
            args = SimpleNamespace(sdk=Path(path), java_home=Path(path))
            self.assertIsNone(workpoint.build(args, Path(path), direct.FILES, direct.SOURCES['server'], {}))
            with self.assertRaises(ValueError):
                workpoint.build(args, Path(path), direct.FILES, {name: 'incorrect'}, {})
            with self.assertRaises(ValueError):
                workpoint.package(Path(path) / name, Path(path))
            self.assertFalse(list(Path(path).iterdir()))

    def test_restaurant_workpoint_resource_layout(self):
        """Generated workpoint metadata, config, and mixin list match their pinned hashes."""
        import workpoint
        data = workpoint.resources()
        self.assertIn(b'version="1.1.0"\r\n', data[workpoint.META])
        self.assertIn(b'versionRange="[21.1.248]"', data[workpoint.META])
        self.assertEqual(json.loads(data[workpoint.CONFIG])['mixins'],
                         ['StockpotWorkpointMixin', 'PotWorkpointMixin'])
        self.assertEqual(hashlib.sha256(data[workpoint.META]).hexdigest(),
                         '7c5ad6ceb0cc4ff45f916e069b1144c212eabe98308467698ec84795ef42a786')
        self.assertEqual(hashlib.sha256(data[workpoint.CONFIG]).hexdigest(),
                         '1570a7a547400b403494c0d2113f5a56dc4ae4363d480b1ae2fcc4069a8942f7')

    def test_official_curseforge_cache(self):
        """CurseForge cache routing selects the correct original/client/server artifacts and CDN URLs."""
        import cardboard
        import courier
        files = direct.SOURCES['curseforge']
        self.assertEqual(files[cardboard.OLD]['fileID'], 8379522)
        self.assertEqual(files[courier.ORIGINAL]['fileID'], 8127223)
        for sha, entry in files.items():
            name, fid = entry['file'], entry['fileID']
            if sha == cardboard.OLD:
                self.assertNotIn('overrides/mods/' + name, direct.FILES)
                self.assertNotIn(name, direct.SOURCES['server'])
            elif sha == courier.ORIGINAL:
                self.assertEqual(name, courier.FILE)
                self.assertNotEqual(sha, direct.SOURCES['server'][name])
                self.assertEqual(direct.FILES['overrides/mods/' + name][0], direct.SOURCES['server'][name])
            elif fid in (8317049, 8422238):
                import verified_overlays as overlays
                pin, target = ((overlays.WAND_SHA, overlays.WAND_TARGET) if fid == 8317049
                               else (overlays.MAID_SHA, overlays.MAID_TARGET))
                self.assertEqual(sha, pin)
                self.assertNotEqual(sha, direct.SOURCES['server'][target])
                self.assertEqual(direct.FILES['overrides/mods/' + target][0], direct.SOURCES['server'][target])
            elif fid == 8012314:
                self.assertEqual(name, 'smsn-neoforge-1.4.1-1.21.1.jar')
                self.assertEqual(sha, direct.SOURCES['server'][name])
                self.assertNotIn('overrides/mods/' + name, direct.FILES)
            elif fid == 8399041:
                self.assertEqual(name, 'smsn-neoforge-1.4.3-1.21.1.jar')
                self.assertEqual(sha, direct.FILES['overrides/mods/' + name][0])
                self.assertNotIn(name, direct.SOURCES['server'])
            else:
                self.assertEqual(sha, direct.FILES['overrides/mods/' + name][0])
                self.assertEqual(sha, direct.SOURCES['server'][name])
            self.assertIn(sha, downloader.LOCK)
            encoded = 'Epic%20Villages%201.3.0%20%281.21%2B%29.jar' if fid == 7996778 else name
            self.assertEqual(downloader.official_url(entry),
                             f'https://mediafilez.forgecdn.net/files/{fid // 1000}/{fid % 1000}/{encoded}')
            with self.assertRaises(ValueError):
                downloader.official_url(dict(entry, file='../file.jar'))
            with self.assertRaises(ValueError):
                downloader.official_url(dict(entry, fileID=123))
            with tempfile.TemporaryDirectory() as tmp:
                (Path(tmp) / (sha + '.jar')).write_bytes(b'broken')
                with self.assertRaisesRegex(ValueError, 'artifact verification failed'):
                    downloader.fetch(Path(tmp), sha)

    def test_dummy_source_matches_server_lock(self):
        """Dummy mod targets derive from its lock and reject a corrupted reference digest."""
        lock = json.loads((direct.DUMMY_MODULE / 'dependencies.lock.json').read_bytes())
        dummy, guard = direct.dummy_targets(lock)
        self.assertEqual(dummy, 'powerful_dummy-21-0.0.9-hotfix.jar')
        self.assertEqual(guard, 'motiquies-dummy-quiet-0.1.0.jar')
        lock['reference']['memberSha256'] = '0' * 64
        with self.assertRaises(ValueError):
            direct.dummy_targets(lock)

    def test_locks(self):
        """Overall lock counts, sample server digest, manifest digest, and path hygiene are stable."""
        self.assertEqual(len(direct.FILES), 4874)
        self.assertEqual(len(direct.SOURCES['dependencies']), 199)
        self.assertEqual(len(direct.SOURCES['modrinth']), 121)
        dnd = direct.SOURCES['modrinth'][direct.SOURCES['server'][direct.DND]]
        self.assertEqual(dnd['version'], 'bqMxf6Ua')
        self.assertEqual(dnd['url'], 'https://cdn.modrinth.com/data/JmybsfWs/versions/bqMxf6Ua/' + direct.DND)
        self.assertEqual(len(direct.SOURCES['server']), 258)
        inv = json.dumps(direct.SOURCES['server'], sort_keys=True, separators=(',', ':')).encode()
        self.assertEqual(hashlib.sha256(inv).hexdigest(), direct.LOCK['sampleServer']['digest'])
        self.assertEqual(direct.digest(direct.manifest()), direct.FILES['manifest.json'][0])
        for key in list(direct.FILES) + list(direct.SOURCES['server']):
            self.assertNotIn('..', Path(key).parts)
            self.assertNotIn(':', key)
            self.assertFalse(key.startswith('/'))

    def test_rejects_paths_and_corruption(self):
        """Child paths reject absolute/traversal inputs and emit verifies bytes before writing."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ('/test', '../test', 'D:/test', 'dir\\test'):
                with self.assertRaises(ValueError):
                    direct.child(root, name)
            with self.assertRaises(ValueError):
                direct.emit(root / 'bad', b'abc', '0' * 64)
            self.assertFalse((root / 'bad').exists())

    def test_tuning(self):
        """DH budget tuning edits only the common section and can restore the untouched original."""
        raw = (b'[common.multiThreading]\r\nnumberOfThreads = 4 # personal comment\r\n'
               b'threadRunTimeRatio = "1.0"\r\nthreadPriority = 5\r\n[other]\r\nnumberOfThreads = 4\r\n')
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / 'DistantHorizons.toml'
            cfg.write_bytes(raw)
            budget.apply(cfg)
            tuned = cfg.read_bytes()
            self.assertIn(b'numberOfThreads = 1 # personal comment', tuned)
            self.assertTrue(tuned.endswith(b'numberOfThreads = 4\r\n'))
            budget.apply(cfg, True)
            self.assertEqual(raw, cfg.read_bytes())
            cfg.write_bytes(tuned + b'# custom\n')
            with self.assertRaises(ValueError):
                budget.apply(cfg, True)
            with self.assertRaises(ValueError):
                budget.apply(cfg)
