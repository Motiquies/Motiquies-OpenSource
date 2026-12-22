"""Materialize a verified subset from upstream, pinned dependencies and public sources."""
from pathlib import Path, PurePosixPath
from contextlib import ExitStack
from collections import Counter
import argparse
import hashlib
import io
import json
import shutil
import sys
import subprocess
import zipfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'rc3'))
from reproduce import LOCK, digest, check, rebuild_jar, record, ROOT, COMPONENTS
from adjust import transform
from draw_map_markers import marker_files
from terrain import DATA, FALLBACKS, encode, make_frontier, overworld, terrain_names
from overlays import extras
import client_settings

SOURCES = json.loads((HERE / 'inputs.json').read_bytes())
FILES = json.loads((HERE / 'client.json').read_bytes())
BASE = 'overrides/'
DND = 'DnDesires-1.21.1-2.3a-BETA.jar'
DUMMY_MODULE = ROOT / 'modules/server-guards/dummy-damage-log-fix'


def dummy_targets(lock):
    """Return the locked dummy server JAR name and guard member after verifying both RC3 targets."""
    dep, = (x for x in lock['classpath'] if x['fileName'].startswith('powerful_dummy-'))
    name = dep['fileName']
    guard = PurePosixPath(lock['reference']['member']).name
    check(PurePosixPath(name).name == name and SOURCES['server'].get(name) == dep['sha256'],
          'unexpected server dummy dependency')
    check(FILES['overrides/mods/' + name][0] == dep['sha256'], 'unexpected client dummy dependency')
    check(SOURCES['server'].get(guard) == lock['reference']['memberSha256'],
          'unexpected dummy guard target')
    return name, guard


def build_dummy(args, root):
    """Build the server dummy hotfix and yield its pinned input and generated JARs."""
    check(args.java_home, '--dummy-sdk needs --java-home')
    name, guard = dummy_targets(json.loads((DUMMY_MODULE / 'dependencies.lock.json').read_bytes()))
    work = root / 'dummy-damage-log-fix'
    subprocess.run([sys.executable, '-B', DUMMY_MODULE / 'build.py',
                    '--sdk', args.dummy_sdk, '--jdk', args.java_home, '--output', work], check=True)
    # Both RC3 targets use the same hotfix, unlike the original upstream pack.
    for src in (args.dummy_sdk / name, work / guard):
        check(digest(src) == SOURCES['server'][src.name], 'dummy input or generated JAR changed')
        yield src
EXTRA = json.loads((HERE / 'components.json').read_bytes())
CONFIG = json.loads((HERE / 'configs.json').read_bytes())


def book_metadata(raw):
    """Raise the Patchouli version range in the mod metadata."""
    old = b'versionRange="[21.1.241]"'
    check(raw.count(old) == 1, 'unknown Patchouli integration metadata')
    return raw.replace(old, b'versionRange="[21.1.248]"')


def build_books(args, root):
    """Build both Patchouli integration JARs with deterministic archive ordering and emit them."""
    check(args.java_home is not None, '--book-sdk requires --java-home')
    for slug in ('patchouli-flagged-icons', 'patchouli-jei-keys'):
        work = root / slug
        subprocess.run([sys.executable, '-B', ROOT / 'modules' / slug / 'build.py',
                        '--sdk-root', args.book_sdk, '--java-home', args.java_home,
                        '--output', work], check=True)
        name = 'motiquies-' + slug + '-1.0.0.jar'
        buf = io.BytesIO()
        with zipfile.ZipFile(work / name) as src, zipfile.ZipFile(buf, 'w') as dst:
            # Historical archive order is license, classes, resources (case insensitive).
            def order(key):
                """Place LICENSE first, then classes, then remaining resources, each case-insensitively sorted."""
                return (key != 'LICENSE' and not key.endswith('.class'), key.lower())
            for key in sorted(src.namelist(), key=order):
                raw = src.read(key)
                if key == 'META-INF/neoforge.mods.toml':
                    raw = book_metadata(raw)
                info = zipfile.ZipInfo(key, (2026, 11, 16, 0, 0, 0))
                info.create_system = 0
                dst.writestr(info, raw, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
        result = work / 'rc3' / name
        emit(result, buf.getvalue(), FILES['overrides/mods/' + name][0])
        yield result


def restore_config(raw, recipe):
    """Rebuild a configuration file by mixing recipe literals and line references from a source archive."""
    lines = raw.decode('utf-8').splitlines()
    output = []
    for ref in recipe['index']:
        if isinstance(ref, str):
            output.append(ref)
        else:
            check(type(ref) is int and 0 <= ref < len(lines), 'invalid configuration reference')
            output.append(lines[ref])
    if recipe['end']:
        output.append('')
    return recipe['newline'].join(output).encode('utf-8')


def child(root, name):
    """Resolve a safe relative path under root, rejecting traversal and absolute or drive-like names."""
    path = PurePosixPath(name)
    check(path.parts and not path.is_absolute() and '..' not in path.parts
          and not any(c in name for c in '\\:\0'), 'invalid name')
    dst = root.joinpath(*path.parts)
    check(dst.resolve().is_relative_to(root.resolve()), 'outside stage')
    return dst


def component_resource(slug, name):
    """Return a pinned non-class resource for an independently packaged module or map glyph."""
    check(slug in EXTRA, 'not an independently packaged module')
    module = child(COMPONENTS, slug)
    if name == 'LICENSE':
        return (module / name).read_bytes()
    if name == 'META-INF/MANIFEST.MF' and slug == 'wilderness-sable-portal-compat':
        return b'Manifest-Version: 1.0\r\n\r\n'
    if slug == 'map-facing' and name.endswith('.png'):
        glyphs = dict(marker_files())
        check(name in glyphs, 'unknown map icon')
        return glyphs[name]
    data = child(module / 'resources', name).read_bytes()
    # The historical binary metadata predates the MIT source release.
    if name == 'META-INF/neoforge.mods.toml':
        if slug == 'railways-atlas-compat':
            data = data.replace(b'license="MIT"', b'license="All Rights Reserved"')
        elif slug in ('lookup-cache', 'pottery', 'wilderness-dynamic-jei', 'wilderness-sable-portal-compat', 'map-facing'):
            data = data.replace(b'license = "MIT"', b'license="MIT"')
            data = data.replace(b'license="MIT"', b'license = "Internal development build"')
    return data


def build_extra(slug, args, root):
    """Build and verify an optional component JAR, or return None when SDK inputs are absent."""
    spec = json.loads((child(COMPONENTS, slug) / 'dependencies.lock.json').read_bytes())
    sdk = args.sdk.resolve()
    # An SDK for the original five modules is still usable.
    if not all(child(sdk, item['file']).is_file() for item in spec['classpath']):
        print('missing optional SDK inputs for', slug)
        return None
    work = child(root, slug)
    cmd = [sys.executable, '-B', ROOT / 'tools/rebuild_rc3.py', slug, '--sdk', sdk, '--output', work]
    if args.java_home:
        cmd.extend(['--java-home', args.java_home])
    subprocess.run(cmd, check=True)
    jar = child(root, spec['file'])
    with zipfile.ZipFile(jar, 'x') as out:
        for item in EXTRA[slug]:
            name = item[0]
            if name.endswith('.class'):
                data = child(work / 'classes', name).read_bytes()
            else:
                data = component_resource(slug, name)
            out.writestr(record(item), data, compresslevel=9 if slug == 'wilderness-sable-portal-compat' else None)
    check(digest(jar) == spec['sha256'], 'archive mismatch: ' + slug)
    return jar


def emit(path, data, expected):
    """Write bytes or a file only if its digest matches expected, refusing existing destinations."""
    check(digest(data) == expected, f'content mismatch for {path.name}')
    path.parent.mkdir(exist_ok=True, parents=True)
    if isinstance(data, Path):
        with data.open('rb') as src, path.open('xb') as out:
            shutil.copyfileobj(src, out)
    else:
        with path.open('xb') as out:
            out.write(data)


def manifest():
    """Return the pinned CurseForge modpack manifest bytes."""
    release = dict(author='Motiquies', files=[dict(projectID=864781, fileID=8037481, required=True)],
                   manifestType='minecraftModpack', manifestVersion=1,
                   minecraft=dict(modLoaders=[dict(id='neoforge-21.1.248', primary=True)], version='1.21.1'),
                   name='Motiquies 3.4.0-RC3', overrides='overrides', version='3.4.0-RC3')
    return json.dumps(release, indent=2).encode()


def server_edit(name, data):
    """Apply the fixed gameplay server edits for overworld dimensions, logs, and tool tags."""
    obj = json.loads(data) if data is not None else dict(replace=False, values=[])
    if name.endswith('/dimension_type/overworld.json'):
        obj.update(height=544, logical_height=544)
    elif name.endswith(('/logs.json', '/logs_that_burn.json')):
        obj['values'] = [f'minecraft:{prefix}pale_oak_{item}'
                         for prefix in ('', 'stripped_') for item in ('log', 'wood')]
    elif name.endswith(('/mineable/pickaxe.json', '/needs_stone_tool.json')):
        if 'minecraft:chain' not in obj['values']:
            obj['values'].append('minecraft:chain')
    else:
        raise ValueError(name)
    return (json.dumps(obj, indent=2) + '\n').encode()


LEGACY_SHA = '2672612ba7f111d728c8bb546d7e45c3311cc3dad32e5759d80a85dc198549a3'
LEGACY_PATHS = (
    'overrides/config/clientsort.json',
    'overrides/config/ftbquests/quests/chapters/lifestyle.snbt',
    'overrides/kubejs/data/cmpackagecouriers/recipe/cardboard_plane_parts.json',
)
SPEED = 'createspeedplus-0.1.0.jar'


def speed_hash():
    """Verify and return the shared SpeedPlus JAR digest used by client and server."""
    key = SOURCES['server'][SPEED]
    check(key == FILES['overrides/mods/' + SPEED][0], 'inconsistent SpeedPlus targets')
    return key


def legacy_files(path):
    """Validate the legacy archive digest and extract pinned files plus an optional C2ME fix."""
    if path is None:
        return {}
    result = {}
    with path.open('rb') as src:
        check(hashlib.file_digest(src, 'sha256').hexdigest() == LEGACY_SHA, 'incorrect legacy archive')
        src.seek(0)
        with zipfile.ZipFile(src) as archive:
            names = Counter(archive.namelist())
            for name in LEGACY_PATHS:
                check(names[name] == 1, 'missing or duplicate legacy member')
                data = archive.read(name)
                check(digest(data) == FILES[name][0], 'incorrect legacy member')
                result[name] = data
            name = client_settings.C2ME
            if name in names:
                check(names[name] == 1, 'duplicate C2ME configuration')
                data = client_settings.legacy_c2me(archive.read(name))
                check(digest(data) == FILES[name][0], 'incorrect legacy C2ME result')
                result[name] = data
    return result


def license_inputs(caches):
    """Find expected third-party licence texts in cache folders, normalizing the LICENSE line endings."""
    result = {}
    base = 'overrides/licenses/'
    for folder in caches:
        for file, target in [('LICENSE', 'Create-SpeedPlus/COPYING.LESSER'),
                             ('gpl-3.0.txt', 'Create-SpeedPlus/COPYING')]:
            src = folder / file
            if not src.is_file() or src.stat().st_size > 65536:
                continue
            raw = src.read_bytes()
            if file == 'LICENSE':
                raw = raw.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
            if digest(raw) == FILES[base + target][0]:
                result[base + target] = raw
                if file == 'gpl-3.0.txt':
                    result[base + 'TaCZ/GPL-3.0.txt'] = raw
    return result


def player_defaults():
    """Return initial configured-default options.txt keys without touching a player's live options."""
    # Initial defaults only. Never read from or write to an installed player's options.txt.
    controls = {
        'key_key.inventory': 'e',
        'key_gui.xaero_new_waypoint': 'unknown',
        'key_hotKey.fxntstorage.toggle_backpack': 'v',
        'key_key.toms_storage.open_terminal': 'b',
        'key_iris.keybind.reload': 'unknown',
    }
    values = ['version:3955', 'autoJump:true', 'soundCategory_music:0.0']
    values.extend(f'{name}:key.keyboard.{key}' for name, key in controls.items())
    return ('\n'.join(values) + '\n').encode()


def local_metadata(available):
    """Assemble local config, notices, and optional defaults derived from available upstream JARs."""
    config = {
        'drivebywire-common.toml': 'shouldConsumeWires = false\r\n',
        'libjf_config_core_v2.json5': '{\n    watchForChanges: true\n}',
        'punchy/config_profiles/active_profile.txt': 'config_profile',
        'punchy/mix_profiles/.active_mix_profile': 'mix_profile',
        'punchy/profiles/.active_profile': 'diamond_sword_main_specific',
        'tm_archery_server.jsonc': json.dumps(dict(enableFletchingTable=True), indent=4),
        'tt20/block_entity_mask.json': json.dumps(dict(type='whitelist', blocks=['*:*']), indent=2),
    }
    more = client_settings.settings()
    check(config.keys().isdisjoint(more), 'duplicate client setting')
    config.update(more)
    files = {'overrides/config/' + k: v.encode() for k, v in config.items()}
    files['overrides/configureddefaults/options.txt'] = player_defaults()
    files['overrides/data/fabricDefaultResourcePacks.dat'] = client_settings.fabric_default()
    kube = available.get(FILES['overrides/mods/kubejs-neoforge-2101.7.2-build.368.jar'][0])
    if kube:
        files['overrides/kubejs/server_scripts/main.js'] = client_settings.script_example(kube)
    files.update({k: v.encode() for k, v in json.loads((HERE / 'notices.json').read_bytes()).items()})
    for name, src in [('ConstructionWand-MIT.txt', 'wand-toms-null-guard/LICENSE-UPSTREAM-ConstructionWand.txt'),
                      ('Motiquies-compat-e31-MIT.txt', 'common-compat/LICENSE.txt')]:
        files['overrides/config/motiquies-notices/' + name] = (ROOT / 'modules' / src).read_bytes().replace(b'\r\n', b'\n')
    jar = available.get(FILES['overrides/mods/createfactorycontroller-1.2.4-neoforge-1.21.1.jar'][0])
    if jar:
        with zipfile.ZipFile(jar) as archive:
            files['overrides/licenses/Create-Factory-Controller/LICENSE.txt'] = archive.read('META-INF/LICENSE')
    return files


def mobile_inputs(lock):
    """Split mobile-lite classpath entries and verify the menu, local Iris, and official DH pins."""
    sdk, dh, iris, menu = lock['classpath'][:-3], *lock['classpath'][-3:]
    menu_lock = json.loads((COMPONENTS / 'menus/dependencies.lock.json').read_bytes())
    check(menu['file'] == menu_lock['file'] and menu['sha256'] == menu_lock['sha256'],
          'unexpected menu dependency')
    check(iris['file'] == 'iris-neoforge-1.8.13-snapshot+mc1.21.1-local.jar'
          and iris['sha256'] == FILES['overrides/mods/' + iris['file']][0], 'unexpected local Iris target')
    check(dh['sha256'] in SOURCES['modrinth'] and dh['sha256'] == FILES['overrides/mods/' + dh['file']][0],
          'unexpected DH target')
    official = next(i for i in SOURCES['dependencies'] if i['fileID'] == 8242804)
    check(official['projectID'] == 455508, 'unexpected Iris project')
    return sdk, dh['sha256'], official['sha256']


def build_mobile(args, root, available):
    """Compile against public menu classes and the API in upstream Iris. Do not install that Iris."""
    sys.path.insert(0, str(ROOT / 'tools'))
    from rebuild_rc3 import compile_module, verify_inputs
    sdk = args.sdk.resolve()
    src = COMPONENTS / 'mobile-lite'
    lock = json.loads((src / 'dependencies.lock.json').read_bytes())
    menus = COMPONENTS / 'menus'
    menu_lock = json.loads((menus / 'dependencies.lock.json').read_bytes())
    base, dh, iris = mobile_inputs(lock)
    if dh not in available or iris not in available or not all(
            child(sdk, r['file']).is_file() for r in base + menu_lock['classpath']):
        print('missing optional mobile-lite inputs')
        return None
    api = [available[dh], available[iris]]
    check([digest(p) for p in api] == [dh, iris], 'unverified compile dependency')
    target = root / 'menu-api'
    compile_module('menus', menus, menu_lock, verify_inputs(sdk, menu_lock['classpath']),
                   args.java_home, target)
    work = root / 'mobile-lite'
    compile_module('mobile-lite', src, lock, verify_inputs(sdk, base) + api + [target / 'classes'],
                   args.java_home, work)
    jar = child(root, lock['file'])
    with zipfile.ZipFile(jar, 'x') as archive:
        for name in lock['classes']:
            entry = record([name, [2026, 12, 14, 15, 43, 14], 2176188416, 8])
            archive.writestr(entry, child(work / 'classes', name).read_bytes())
        for name in ['META-INF/neoforge.mods.toml', 'motiquies-mobile-lite.mixins.json']:
            raw = child(src / 'resources', name).read_bytes()
            if name.endswith('.toml'):
                raw = raw.replace(b'license="MIT"', b'license="All Rights Reserved"')
            archive.writestr(record([name, [2026, 12, 14, 15, 43, 16], 25165824, 8]), raw)
    check(digest(jar) == lock['sha256'], 'mobile-lite archive mismatch')
    return jar


def overlay_specs(server):
    """Load the three server-overlay producer specs and validate their artifact names and digests."""
    modules = ROOT / 'modules/server-overlays'
    selected = []
    for slug in ('create-dragons-plus-server-resources', 'kaleidoscope-nether-server-resources',
                 'yuushya-patchouli-safe'):
        module = modules / slug
        spec = json.loads((module / 'producer.json').read_bytes())
        name = spec['artifact']
        check(PurePosixPath(name).name == name and not any(c in name for c in '\\:\0')
              and spec['outputSha256'] == server.get(name), 'unexpected server resource overlay')
        selected.append((module, spec))
    return selected


def build_server_resources(args, root, available):
    """Build each pinned server resource overlay from an available upstream JAR and verify its digest."""
    check(args.java_home, '--server-resources needs --java-home')
    for module, spec in overlay_specs(SOURCES['server']):
        source = available.get(spec['inputSha256'])
        if source is None:
            print('missing upstream JAR for', module.name)
            continue
        check(digest(source) == spec['inputSha256'], 'changed server resource input')
        stage = root / 'resource-builds' / module.name
        subprocess.run([sys.executable, '-B', module / 'build.py', '--input-jar', source,
                        '--output', stage, '--java-home', args.java_home], check=True)
        result = child(stage, spec['artifact'])
        check(digest(result) == spec['outputSha256'], 'server resource overlay digest mismatch')
        yield result


def build(args):
    """Validate top-level inputs and run assembly with a compiler SDK overlay for historical inputs."""
    check(not args.yuushya_winrar or args.server_resources, '--yuushya-winrar requires --server-resources')
    check(digest(args.upstream) == SOURCES['upstream'], 'incorrect Mechanomania ZIP')
    import history_inputs
    historical, templates = history_inputs.load(args.history_upstream, FILES)
    modules = ['updater', 'menus', 'mobile-lite', *LOCK['serverComponents'], *EXTRA]
    with history_inputs.compiler_sdk(args.sdk, historical, COMPONENTS, modules) as sdk:
        return assemble(argparse.Namespace(**(vars(args) | {'sdk': sdk, 'theme_sdk': args.sdk})), historical, templates)


def assemble(args, historical, templates):
    """Build every required artifact, emit the client and server trees, and write coverage.json."""
    if args.carrier_client:
        from guards import require_client
        check(args.guard_sdk, '--carrier-client needs --guard-sdk')
        require_client(args.carrier_client, digest)
    legacy = legacy_files(args.legacy_upstream)
    import cardboard
    import courier
    if args.legacy_fluid:
        check(args.sdk and digest(args.legacy_fluid) == cardboard.OLD, 'need --sdk and original Fluid Logistics 1.2.0')
    root = args.output.resolve()
    root.mkdir(parents=True, exist_ok=False)
    deps = {e['fileID']: e['sha256'] for e in SOURCES['dependencies']}
    allowed = set(deps.values())
    for registry in ('modrinth', 'curseforge', 'ftb', 'veil', 'mineastr'):
        allowed.update(SOURCES[registry])
    allowed.add(speed_hash())
    # Shared and codec modules contribute additional allowed input digests.
    check(not args.hotbath_source or args.shared_sdk, '--hotbath-source requires --shared-sdk')
    if args.shared_sdk:
        from shared_fixes import providers, build_shared
        shared = providers(FILES, SOURCES['server'])
        allowed.update(shared)
    if args.codec_sdk:
        import codec_rebuild
        codec_key = codec_rebuild.input_key(FILES, SOURCES['server'])
        allowed.add(codec_key)
    available = {}
    # --- Optional component builders: map chain, dummy, books ---
    if any((args.map_sdk, args.map_source, args.map_base, args.migration_sdk)):
        from map_chain import map_chain
        for result in map_chain(args, root, FILES, SOURCES['server']):
            available[digest(result)] = result
    if args.dummy_sdk:
        for result in build_dummy(args, root):
            available[digest(result)] = result
    if args.book_sdk:
        for result in build_books(args, root):
            available[digest(result)] = result
    # --- Cache discovery: accept only allowed JAR/ZIP digests from dedicated folders ---
    for folder in args.cache:
        check(folder.is_dir() and not root.is_relative_to(folder.resolve()), 'use a dedicated cache')
        for src in folder.rglob('*'):
            if src.is_file() and src.suffix.lower() in {'.jar', '.zip'}:
                key = digest(src)
                if key in allowed:
                    available[key] = src
    # --- Optional component builders: core profiles, cardboard, DH pass, courier, codec ---
    import core_profiles
    for result in core_profiles.build(root, FILES, SOURCES, available):
        available[digest(result)] = result
    if args.legacy_fluid or (args.sdk and cardboard.OLD in available):
        original = args.legacy_fluid or available[cardboard.OLD]
        result = cardboard.rebuild(args, root, FILES, SOURCES['server'], original)
        available[digest(result)] = result
    if args.pass_sdk:
        import dh_pass
        result = dh_pass.build(args, root, FILES, available, historical)
        available[digest(result)] = result
    if courier.ORIGINAL in available:
        result = courier.rebuild(available[courier.ORIGINAL], root, FILES, SOURCES['server'])
        available[digest(result)] = result
    if args.codec_sdk:
        if codec_key in available:
            result = codec_rebuild.rebuild(args, root, available[codec_key])
            available[digest(result)] = result
            if args.sdk:
                result = codec_rebuild.build_e31(args, root, FILES, SOURCES['server'], available)
                if result:
                    available[digest(result)] = result
        else:
            print('missing original ZstdNet 1.4.9')
    if args.shared_sdk:
        for result in build_shared(args, root, shared, available):
            available[digest(result)] = result
    # --- Optional component builders: search isolation, mobile, server components, extras ---
    if args.sdk:
        import search_isolation
        search = search_isolation.rebuild(args, root, FILES)
        if search:
            available[digest(search)] = search
        mobile = build_mobile(args, root, available)
        if mobile:
            available[digest(mobile)] = mobile
        for slug in ['updater', *LOCK['serverComponents']]:
            result = rebuild_jar(slug, args.sdk.resolve(), root, args.java_home, None, None)
            available[digest(result)] = result
        for slug in EXTRA:
            result = build_extra(slug, args, root)
            if result:
                available[digest(result)] = result
    # --- Optional component builders: verified overlays, workpoint, menu art, paintings, TrueUUID, migration, guards ---
    import verified_overlays
    for result in verified_overlays.build(args, root, FILES, SOURCES['server'], available):
        available[digest(result)] = result
    import workpoint
    result = workpoint.build(args, root, FILES, SOURCES['server'], available)
    if result:
        available[digest(result)] = result
    if args.menu_art:
        from menu_assets import build_menu
        result = build_menu(args, root, FILES)
        available[digest(result)] = result
    if args.painting_source or args.painting_sdk:
        from painting import paintings
        for result in paintings(args, root, available, FILES, SOURCES['server']):
            available[digest(result)] = result
    if args.protocol_jdk:
        import trueuuid_build
        result = trueuuid_build.build(args, root, FILES, digest)
        available[digest(result)] = result
    if args.migration_sources:
        import migration_inputs
        import migration_ports
        result = migration_inputs.pitch(args, root, FILES, SOURCES['server'], digest)
        available[digest(result)] = result
        for result in migration_ports.build(args, root, FILES, SOURCES['server'], digest):
            available[digest(result)] = result
    if args.guard_sdk:
        from guards import build_guards
        modules = ROOT / 'modules/server-guards'
        for result in build_guards(args, root, modules, FILES, SOURCES['server'], available, digest):
            available[digest(result)] = result
        import scarecrow
        crow = scarecrow.build(args, root, FILES, SOURCES, available)
        if crow:
            available[digest(crow)] = crow
    # --- Client emission: build the edit map and emit verified client overrides ---
    gaps, counts = {}, Counter()
    client = root / 'client'
    with ExitStack() as stack:
        archive = stack.enter_context(zipfile.ZipFile(args.upstream))
        terrain = dict(make_frontier(archive, terrain_names(FILES)))
        terrain[DATA + 'minecraft/dimension/overworld.json'] = overworld()
        # Edit map construction: collect every transformation keyed by relative path.
        from pack_settings import pack_settings
        edits = dict(extras(archive, FILES, available))
        edits.update(pack_settings(archive))
        import history_settings
        edits.update(history_settings.convert(templates, available, FILES))
        edits.update(local_metadata(available))
        from community_defaults import generated
        edits.update(generated())
        from animation_settings import settings as animation_settings
        edits.update(animation_settings())
        from profile_templates import materialize
        edits.update(materialize(available, FILES))
        if args.migration_sources:
            edits.update(migration_inputs.client_templates(args.migration_sources, FILES, args.cache))
        import menu_themes
        import archived_menu
        import storage_defaults
        edits.update(storage_defaults.generate(FILES))
        edits.update(archived_menu.export(args.theme_source, available, FILES))
        edits.update(menu_themes.export(args.theme_source, args.theme_sdk, args.java_home, root, FILES))
        notices = root / 'notices/toms_storage'
        notices.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(storage_defaults.MODULE / 'LICENSE', notices / 'LICENSE')
        edits.update(license_inputs(args.cache))
        if args.vanilla:
            check(digest(args.vanilla) == 'fd02f80f4eec9dfaa1714cb62595d013cbac03d52d19dd0623d1922b999c40b7',
                  'unexpected client extra JAR')
            with zipfile.ZipFile(args.vanilla) as vanilla:
                for rel in FALLBACKS:
                    key = 'data/minecraft/' + rel
                    terrain['overrides/kubejs/' + key] = encode(json.loads(vanilla.read(key)))
                for path, (_, recipe) in FILES.items():
                    if not recipe and path.startswith((DATA + 'minecraft/worldgen/noise/', DATA + 'minecraft/worldgen/density_function/')):
                        terrain[path] = vanilla.read(path[len('overrides/kubejs/'):])
        # Emit files by source priority: historical/legacy, config recipes, edits, terrain, archives, then deps.
        nested = {}
        for name, (expected, recipe) in FILES.items():
            method, *parts = recipe or ['dependency']
            data = None
            if name in historical:
                method = 'history'
                data = historical[name]
            elif name in legacy:
                method = 'legacy'
                data = legacy[name]
            elif name in CONFIG:
                method = 'config'
                data = restore_config(archive.read(name), CONFIG[name])
            elif name in edits:
                method = 'edits'
                data = edits[name]
            elif name in terrain and recipe is None:
                method = 'terrain'
                data = terrain[name]
            elif method == 'zip':
                data = archive.read(parts[0])
            elif method == 'generate':
                data = manifest() if name == 'manifest.json' else b'3.4.0-RC3\n'
            elif method == 'inner' and deps[parts[0]] in available:
                fid, key = parts
                if fid not in nested:
                    nested[fid] = stack.enter_context(zipfile.ZipFile(available[deps[fid]]))
                data = nested[fid].read(key)
            elif method == 'adjust' and deps[parts[1]] in available:
                data = transform(parts[0], available[deps[parts[1]]])
            elif method in ('dep', 'dependency'):
                data = available.get(expected)
            if data is None:
                gaps['client/' + name] = expected
                continue
            dst = child(client, name)
            emit(dst, data, expected)
            available[expected] = dst
            counts[method] += 1
    # --- Server deltas: server resource overlays and optional townscape client patches ---
    if args.server_resources:
        # Apply server deltas only after the unmodified client inputs have been emitted.
        for result in build_server_resources(args, root, available):
            available[digest(result)] = result
        if args.yuushya_winrar:
            import townscape_client
            entries = townscape_client.build(root, available, args.yuushya_winrar, FILES)
            for name, content in entries.items():
                key = 'client/' + name
                check(key in gaps and gaps[key] == FILES[name][0], 'unexpected client overlay')
                emit(child(client, name), content, gaps[key])
                del gaps[key]
                counts['townscape'] += 1
    # --- Server mods inventory ---
    for name, expected in SOURCES['server'].items():
        key = 'server/mods/' + name
        if expected in available:
            emit(child(root, key), available[expected], expected)
        else:
            gaps[key] = expected
    # --- Gameplay inventory: emit server copies/edits and verify the aggregate digest ---
    lock = LOCK['gameplay']
    bases = {n[len(BASE):] for n in FILES if n.startswith(
        ('overrides/kubejs/', 'overrides/tlm_custom_pack/', 'overrides/configureddefaults/'))}
    targets = (bases - set(lock['omit'])) | set(lock['changed'])
    check(len(targets) == lock['count'], 'unexpected gameplay scope')
    inventory = {}
    for name in sorted(targets):
        key = 'server/' + name
        src = child(client, BASE + name)
        if name in lock['changed']:
            expected = lock['changed'][name]
            data = server_edit(name, src.read_bytes() if src.exists() else None)
            if digest(data) != expected:
                gaps[key] = expected
                continue
        else:
            expected = FILES[BASE + name][0]
            if not src.is_file():
                gaps[key] = expected
                continue
            data = src
        emit(child(root, key), data, expected)
        inventory[name] = expected
    if len(inventory) == len(targets):
        check(digest(json.dumps(inventory, sort_keys=True, separators=(',', ':')).encode()) == lock['sha256'],
              'gameplay digest mismatch')
    report = dict(client=sum(counts.values()), serverMods=len(SOURCES['server']) - sum(
        n.startswith('server/mods/') for n in gaps), gameplay=len(inventory), methods=counts,
        missingUpstreamIds=sorted(i for i, sha in deps.items() if sha not in available))
    print(json.dumps(report, indent=2))
    report['unresolved'] = gaps
    (root / 'coverage.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
    return 2 if gaps else 0


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--upstream', type=Path, required=True)
    cli.add_argument('--legacy-upstream', type=Path, help='Optional official Mechanomania 1.1.12.0 archive')
    cli.add_argument('--history-upstream', type=Path, action='append', default=[],
                     help='Repeat for original 1.1.11.1 and aviation 0.0.8 or 0.0.10 archives')
    cli.add_argument('--pass-sdk', type=Path,
                     help='B10 SDK library root, requires the 0.0.8 aviation archive and DH original')
    cli.add_argument('--legacy-fluid', type=Path, help='Optional original Fluid Logistics 1.2.0 for legacy cardboard')
    cli.add_argument('--menu-art', type=Path, help='Optional twelve original menu PNGs supplied by the rights holder')
    cli.add_argument('--wand-sdk', type=Path, help='ASM 9.8 SDK for Construction Wand (or reuse matching --map-sdk)')
    cli.add_argument('--output', type=Path, required=True)
    cli.add_argument('--cache', type=Path, action='append', default=[])
    cli.add_argument('--sdk', type=Path)
    cli.add_argument('--map-sdk', type=Path)
    cli.add_argument('--map-source', type=Path)
    cli.add_argument('--map-base', type=Path)
    cli.add_argument('--migration-sdk', type=Path)
    cli.add_argument('--book-sdk', type=Path, help='SDK root for both Patchouli integrations')
    cli.add_argument('--dummy-sdk', type=Path, help='Locked server dummy and Sponge Mixin directory')
    cli.add_argument('--guard-sdk', type=Path, help='Additional locked dependencies for five shared guards')
    cli.add_argument('--migration-sources', type=Path,
                     help='Optional migration source root; use archive/migration-baseline for the in-repository snapshot')
    cli.add_argument('--protocol-jdk', type=Path, help='JDK 17 home to enable TrueUUID release reconstruction')
    cli.add_argument('--uuid-sdk', type=Path, help='Additional locked TrueUUID compiler dependencies')
    cli.add_argument('--carrier-client', type=Path, help='Local Java 1.21.11 client JAR for the legacy carrier only')
    cli.add_argument('--painting-source', type=Path, help='Pinned Immersive Paintings source checkout')
    cli.add_argument('--painting-sdk', type=Path, help='Pinned painting compilation and ImageIO dependencies')
    cli.add_argument('--codec-sdk', type=Path, help='ASM 9.8 and locked Netty APIs for ZstdNet 1.4.9')
    cli.add_argument('--shared-sdk', type=Path, help='Compile-time dependencies for the four shared overlays')
    cli.add_argument('--hotbath-source', type=Path, help='Original LF ExtraEventsRegister.java for Hot Bath 3.0.0')
    cli.add_argument('--server-resources', action='store_true', help='Build the three pinned server resource overlays')
    cli.add_argument('--yuushya-winrar', type=Path,
                     help='Optional pinned local WinRAR 7.22.0 executable for historical client language streams')
    cli.add_argument('--vanilla', type=Path)
    cli.add_argument('--java-home', type=Path)
    cli.add_argument('--theme-source', type=Path, help='Optional external FancyMenu 3.9.10 NeoForge original')
    sys.exit(build(cli.parse_args()))
