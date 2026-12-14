"""Materialize a verified subset from upstream, pinned dependencies and public sources."""
from pathlib import Path, PurePosixPath
from contextlib import ExitStack
from collections import Counter
import argparse
import json
import shutil
import sys
import zipfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'rc3'))
from reproduce import LOCK, digest, check, rebuild_jar
from adjust import transform
from terrain import DATA, FALLBACKS, encode, make_frontier, overworld, terrain_names
from overlays import extras

SOURCES = json.loads((HERE / 'inputs.json').read_bytes())
FILES = json.loads((HERE / 'client.json').read_bytes())
BASE = 'overrides/'
DND = 'DnDesires-1.21.1-2.3a-BETA.jar'


def child(root, name):
    path = PurePosixPath(name)
    check(path.parts and not path.is_absolute() and '..' not in path.parts
          and not any(c in name for c in '\\:\0'), 'invalid name')
    dst = root.joinpath(*path.parts)
    check(dst.resolve().is_relative_to(root.resolve()), 'outside stage')
    return dst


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
    allowed = set(deps.values()) | set(SOURCES['modrinth']) | {SOURCES['server'][DND]}
    available = {}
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
            if name in edits:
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
    cli.add_argument('--vanilla', type=Path)
    cli.add_argument('--java-home', type=Path)
    sys.exit(build(cli.parse_args()))
