"""Materialize a verified subset from upstream, pinned dependencies and public sources."""
from pathlib import Path, PurePosixPath
from contextlib import ExitStack
from collections import Counter
import argparse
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

SOURCES = json.loads((HERE / 'inputs.json').read_bytes())
FILES = json.loads((HERE / 'client.json').read_bytes())
BASE = 'overrides/'
DND = 'DnDesires-1.21.1-2.3a-BETA.jar'
DUMMY_MODULE = ROOT / 'modules/server-guards/dummy-damage-log-fix'


def dummy_targets(lock):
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
    old = b'versionRange="[21.1.241]"'
    check(raw.count(old) == 1, 'unknown Patchouli integration metadata')
    return raw.replace(old, b'versionRange="[21.1.248]"')


def build_books(args, root):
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
    path = PurePosixPath(name)
    check(path.parts and not path.is_absolute() and '..' not in path.parts
          and not any(c in name for c in '\\:\0'), 'invalid name')
    dst = root.joinpath(*path.parts)
    check(dst.resolve().is_relative_to(root.resolve()), 'outside stage')
    return dst


def component_resource(slug, name):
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
    check(digest(data) == expected, f'content mismatch for {path.name}')
    path.parent.mkdir(exist_ok=True, parents=True)
    if isinstance(data, Path):
        with data.open('rb') as src, path.open('xb') as out:
            shutil.copyfileobj(src, out)
    else:
        with path.open('xb') as out:
            out.write(data)


def manifest():
    release = dict(author='Motiquies', files=[dict(projectID=864781, fileID=8037481, required=True)],
                   manifestType='minecraftModpack', manifestVersion=1,
                   minecraft=dict(modLoaders=[dict(id='neoforge-21.1.248', primary=True)], version='1.21.1'),
                   name='Motiquies 3.4.0-RC3', overrides='overrides', version='3.4.0-RC3')
    return json.dumps(release, indent=2).encode()


def server_edit(name, data):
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


def build(args):
    check(digest(args.upstream) == SOURCES['upstream'], 'incorrect Mechanomania ZIP')
    root = args.output.resolve()
    root.mkdir(parents=True, exist_ok=False)
    deps = {e['fileID']: e['sha256'] for e in SOURCES['dependencies']}
    allowed = set(deps.values()) | set(SOURCES['modrinth']) | set(SOURCES['curseforge']) | set(SOURCES['ftb'])
    available = {}
    if args.dummy_sdk:
        for result in build_dummy(args, root):
            available[digest(result)] = result
    if args.book_sdk:
        for result in build_books(args, root):
            available[digest(result)] = result
    for folder in args.cache:
        check(folder.is_dir() and not root.is_relative_to(folder.resolve()), 'use a dedicated cache')
        for src in folder.rglob('*'):
            if src.is_file() and src.suffix.lower() in {'.jar', '.zip'}:
                key = digest(src)
                if key in allowed:
                    available[key] = src
    if args.sdk:
        for slug in ['updater', *LOCK['serverComponents']]:
            result = rebuild_jar(slug, args.sdk.resolve(), root, args.java_home, None, None)
            available[digest(result)] = result
        for slug in EXTRA:
            result = build_extra(slug, args, root)
            if result:
                available[digest(result)] = result
    gaps, counts = {}, Counter()
    client = root / 'client'
    with ExitStack() as stack:
        archive = stack.enter_context(zipfile.ZipFile(args.upstream))
        terrain = dict(make_frontier(archive, terrain_names(FILES)))
        terrain[DATA + 'minecraft/dimension/overworld.json'] = overworld()
        edits = dict(extras(archive, FILES, available))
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
        nested = {}
        for name, (expected, recipe) in FILES.items():
            method, *parts = recipe or ['dependency']
            data = None
            if name in CONFIG:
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
    for name, expected in SOURCES['server'].items():
        key = 'server/mods/' + name
        if expected in available:
            emit(child(root, key), available[expected], expected)
        else:
            gaps[key] = expected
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
    cli.add_argument('--output', type=Path, required=True)
    cli.add_argument('--cache', type=Path, action='append', default=[])
    cli.add_argument('--sdk', type=Path)
    cli.add_argument('--book-sdk', type=Path, help='SDK root for both Patchouli integrations')
    cli.add_argument('--dummy-sdk', type=Path, help='Locked server dummy and Sponge Mixin directory')
    cli.add_argument('--vanilla', type=Path)
    cli.add_argument('--java-home', type=Path)
    sys.exit(build(cli.parse_args()))
