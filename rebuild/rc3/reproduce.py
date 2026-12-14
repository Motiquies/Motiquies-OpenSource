"""Offline RC2 to RC3 build. No existing instance, network, credentials or RC3 package required."""
import argparse
import copy
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMPONENTS = ROOT / 'modules/rc3'
LOCK = json.loads((HERE / 'release.lock.json').read_bytes())
SOURCE = 'META-INF/ImmersivePaintings-0.7.15-Motiquies-Source.zip'
PAINT = COMPONENTS / 'painting-key'


def check(value, message):
    if not value:
        raise ValueError(message)


def digest(data):
    if isinstance(data, Path):
        with data.open('rb') as f:
            return hashlib.file_digest(f, 'sha256').hexdigest()
    return hashlib.sha256(data).hexdigest()


def verify(data, expected, label):
    actual = digest(data)
    check(actual == expected, f'{label} has unexpected SHA-256 {actual}')
    print(label, actual, flush=True)


def record(spec):
    name, stamp, mode, method = spec
    entry = zipfile.ZipInfo(name, tuple(stamp))
    entry.create_system = 0
    entry.external_attr = mode
    entry.compress_type = method
    return entry


def painting_sources(base, stamp, extra):
    files = {}
    for path in base.rglob('*'):
        key = path.relative_to(base).as_posix()
        if key not in LOCK['paintInputs']:
            continue
        check(not path.is_symlink() and base in path.resolve().parents, 'unsafe external source path')
        if path.is_file():
            data = path.read_bytes()
            expected = LOCK['paintInputs'][key]
            if digest(data) != expected:
                lf = data.replace(b'\r\n', b'\n')
                data = lf if digest(lf) == expected else lf.replace(b'\n', b'\r\n')
            check(digest(data) == expected, 'wrong source input ' + key)
            files[key] = data
    for path in (PAINT / 'src').rglob('*.java'):
        files['neoforge/src/main/java/' + path.relative_to(PAINT / 'src').as_posix()] = path.read_bytes()
    for key, value in extra.items():
        files['common/src/main/resources/' + key] = value
    files['MODIFICATIONS.txt'] = (PAINT / 'MODIFICATIONS.txt').read_bytes()
    check(len(files) == LOCK['paintSourceFiles'], 'expected a clean painting project')
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as out:
        for key, value in sorted(files.items()):
            out.writestr(record([key, stamp, 0o600 << 16, 8]), value)
    verify(buf.getvalue(), LOCK['paintSourceDigest'], 'painting sources')
    return buf.getvalue()


def rebuild_jar(module, sdk, dest, java, paint, rc2):
    spec = json.loads((COMPONENTS / module / 'dependencies.lock.json').read_bytes())
    output = dest / module
    cmd = [sys.executable, '-B', ROOT / 'tools/rebuild_rc3.py', module, '--sdk', sdk, '--output', output]
    if java:
        cmd.extend(['--java-home', java])
    subprocess.run(cmd, check=True)
    result = dest / spec['file']
    entries = (LOCK['modules'] | LOCK['serverComponents'])[module]
    replacements = {}
    if module == 'painting-key':
        delta = json.loads((PAINT / 'translation-delta.json').read_bytes())
        for key, edits in delta.items():
            lang = json.loads(rc2.read(key))
            lang.update(edits)
            replacements[key] = json.dumps(lang, ensure_ascii=False).encode()
        replacements[SOURCE] = painting_sources(paint, LOCK['sourceStamp'], replacements)
        replacements['META-INF/ImmersivePaintings-Modifications.txt'] = (PAINT / 'MODIFICATIONS.txt').read_bytes()
    with zipfile.ZipFile(result, 'x') as out:
        if module == 'painting-key':
            changed = {x[0] for x in entries}
            for name in rc2.namelist():
                if name not in changed:
                    mode = (0o40775 << 16) | 16 if name.endswith('/') else 0o600 << 16
                    out.writestr(record([name, LOCK['sourceStamp'], mode, 8]), rc2.read(name))
        for item in entries:
            name = item[0]
            resource = COMPONENTS / module / 'resources' / name
            if name in replacements:
                data = replacements[name]
            elif name.endswith('.class'):
                data = (output / 'classes' / name).read_bytes()
            elif name == 'LICENSE':
                data = (COMPONENTS / module / 'LICENSE').read_bytes()
            elif name == 'META-INF/MANIFEST.MF' and module == 'jewelry-guide':
                data = b'Manifest-Version: 1.0\r\n\r\n'
            elif resource.is_file():
                data = resource.read_bytes()
                if name == 'META-INF/neoforge.mods.toml' and module in ('menus', 'mobile-lite'):
                    # Preserve the historical binary metadata. The source license is separate.
                    data = data.replace(b'license="MIT"', b'license="All Rights Reserved"')
                if name == 'META-INF/neoforge.mods.toml' and module == 'jewelry-guide':
                    data = data.replace(b'license="MIT"', b'license = "All Rights Reserved"')
            else:
                check(module == 'menus' and name.endswith('.png'), 'unexpected inherited resource')
                data = rc2.read(name)
            if item[2] == 0o100666 << 16:
                # Match ZipFile.write's 8 KiB streaming boundaries with zlib-ng.
                with out.open(record(item), 'w') as stream:
                    shutil.copyfileobj(io.BytesIO(data), stream, 8192)
            else:
                out.writestr(record(item), data)
    verify(result, spec['sha256'], spec['file'])
    return result


def pack(kind, base, dest, files):
    spec = LOCK[kind]
    path = dest / spec['filename']
    verify(base, spec['base'], kind + ' input')
    with zipfile.ZipFile(base) as src, zipfile.ZipFile(path, 'x') as out:
        note = src.read(spec['note']).decode().replace('3.4.0-RC2', '3.4.0-RC3').splitlines(True)
        for a, b, lines in reversed(spec['edits']):
            note[a:b] = lines
        files[spec['note']] = ''.join(note).encode()
        if kind == 'standard':
            title = 'overrides/kubejs/config/client.json'
            files[title] = src.read(title).replace(b'3.4.0-RC2', b'3.4.0-RC3')
            manifest = json.loads(src.read('manifest.json'))
            manifest.update(name='Motiquies 3.4.0-RC3', version='3.4.0-RC3')
            files['manifest.json'] = json.dumps(manifest, indent=2).encode()
            files['overrides/.motiquies-update/current'] = b'3.4.0-RC3\n'
        check(set(files) == {e[0] for e in spec['write']}, 'incorrect overlay entries')
        # Preserve compressed bytes, file order and local headers of all unchanged entries.
        order = sorted(src.infolist(), key=lambda e: e.header_offset)
        out.comment = src.comment
        for i, entry in enumerate(order):
            if entry.filename in files or entry.filename in spec['removed']:
                continue
            end = order[i + 1].header_offset if i + 1 < len(order) else src.start_dir
            copy_entry = copy.copy(entry)
            copy_entry.header_offset = out.fp.tell()
            src.fp.seek(entry.header_offset)
            remaining = end - entry.header_offset
            while remaining:
                block = src.fp.read(min(1048576, remaining))
                check(block, 'truncated release input')
                out.fp.write(block)
                remaining -= len(block)
            out.filelist.append(copy_entry)
            out.NameToInfo[entry.filename] = copy_entry
            out.start_dir = out.fp.tell()
        for item in spec['write']:
            entry = record(item)
            data = files[entry.filename]
            if isinstance(data, Path):
                entry.file_size = data.stat().st_size
                entry.compress_level = 2 if entry.compress_type else None
                with data.open('rb') as f, out.open(entry, 'w') as stream:
                    shutil.copyfileobj(f, stream, 8192)
            else:
                out.writestr(entry, data, compresslevel=2)
    verify(path, spec['target'], kind + ' RC3')
    return path


def safe_name(name):
    check(name.endswith('.jar') and all(c not in name for c in ':/\\'), 'invalid mod filename')
    return name


def gameplay(src, root):
    lock = LOCK['gameplay']
    prefix = 'kubejs/data/minecraft/'
    tags = prefix + 'tags/block/'
    updates = set(lock['changed'])
    inventory = {}
    originals = {n[len('overrides/'):] for n in src.namelist()
                 if n.startswith(('overrides/kubejs/', 'overrides/tlm_custom_pack/', 'overrides/configureddefaults/'))}
    for name in sorted((originals - set(lock['omit'])) | updates):
        dst = root / name
        check(dst.resolve().is_relative_to(root) and not dst.exists(), 'invalid source path')
        dst.parent.mkdir(parents=True, exist_ok=True)
        data = src.read('overrides/' + name) if name in originals else None
        if name in updates:
            obj = json.loads(data) if data else {'replace': False, 'values': []}
            if name == prefix + 'dimension_type/overworld.json':
                obj.update(height=544, logical_height=544)
            elif name in (tags + 'logs.json', tags + 'logs_that_burn.json'):
                obj['values'] = ['minecraft:' + variant + 'pale_oak_' + kind
                                 for variant in ('', 'stripped_') for kind in ('log', 'wood')]
            elif name in (tags + 'mineable/pickaxe.json', tags + 'needs_stone_tool.json'):
                if 'minecraft:chain' not in obj['values']:
                    obj['values'].append('minecraft:chain')
            data = (json.dumps(obj, indent=2) + '\n').encode()
            verify(data, lock['changed'][name], name)
        dst.write_bytes(data)
        inventory[name] = digest(dst)
    check(len(inventory) == lock['count'], 'unexpected gameplay inventory')
    verify(json.dumps(inventory, sort_keys=True, separators=(',', ':')).encode(), lock['sha256'],
           'isolated server gameplay files')


def server(standard, extra, dest, external):
    spec = LOCK['serverOverlay']
    path = dest / 'server-overlay.tar'
    with zipfile.ZipFile(standard) as src, tarfile.open(path, 'x', format=tarfile.USTAR_FORMAT) as out:
        for name, expected in spec['files'].items():
            key = 'overrides/' + name
            data = src.read(key) if key in src.namelist() else extra.read_bytes()
            verify(data, expected, name)
            info = tarfile.TarInfo(name)
            info.size = len(data)
            out.addfile(info, io.BytesIO(data))
    verify(path, spec['sha256'], path.name)
    if external:
        sample = dest / 'server' / 'mods'
        sample.mkdir(parents=True)
        with zipfile.ZipFile(standard) as src:
            for dst, original in LOCK['sampleServer']['clientFiles'].items():
                with src.open('overrides/mods/' + safe_name(original)) as jar, (sample / safe_name(dst)).open('xb') as out:
                    shutil.copyfileobj(jar, out)
            gameplay(src, dest / 'server')
            for key in spec['files']:
                if 'DnDesires' in key:
                    shutil.copyfile(extra, sample / safe_name(Path(key).name))
        for key, expected in LOCK['sampleServer']['external'].items():
            path = external / safe_name(key)
            verify(path, expected, key)
            shutil.copyfile(path, sample / key)
        for module in LOCK['serverComponents']:
            name = safe_name(json.loads((COMPONENTS / module / 'dependencies.lock.json').read_bytes())['file'])
            shutil.copyfile(dest / name, sample / name)
        jars = {p.name: digest(p) for p in sample.glob('*.jar')}
        check(len(jars) == LOCK['sampleServer']['count'], 'server mod count differs from test fixture')
        verify(json.dumps(jars, sort_keys=True, separators=(',', ':')).encode(),
               LOCK['sampleServer']['digest'], 'isolated server mod set')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ('rc2', 'sdk', 'paint', 'output'):
        cli.add_argument('--' + name, required=True, type=Path)
    for name in ('portable', 'dndesires', 'external-mods', 'java-home'):
        cli.add_argument('--' + name, type=Path)
    args = cli.parse_args()
    check(not args.external_mods or args.dndesires, '--external-mods requires --dndesires')
    dest = args.output.resolve()
    check(ROOT not in dest.parents and not dest.exists(), 'choose a new directory outside source checkout')
    verify(args.rc2, LOCK['standard']['base'], 'RC2')
    dest.mkdir(parents=True)
    sdk = dest / 'sdk'
    sdk.mkdir()
    mods = {}
    with zipfile.ZipFile(args.rc2) as base:
        selected = ['menus', 'updater', 'painting-key', 'mobile-lite']
        if args.external_mods:
            selected.extend(LOCK['serverComponents'])
        for module in selected:
            lock = json.loads((COMPONENTS / module / 'dependencies.lock.json').read_bytes())
            for dep in lock['classpath']:
                name = dep['file']
                check(Path(name).name == name and name.endswith('.jar'), 'invalid SDK path')
                to = sdk / name
                if to.exists():
                    continue
                key = 'overrides/mods/' + name
                if key in mods:
                    shutil.copyfile(mods[key], to)
                elif key in base.namelist():
                    to.write_bytes(base.read(key))
                else:
                    shutil.copyfile(args.sdk / name, to)
            prior = None
            if module in ('menus', 'painting-key'):
                prefix = 'motiquies-menus-' if module == 'menus' else 'immersive_paintings-'
                key = next(k for k in LOCK['standard']['removed'] if Path(k).name.startswith(prefix))
                prior = zipfile.ZipFile(io.BytesIO(base.read(key)))
            jar = rebuild_jar(module, sdk, dest, args.java_home, args.paint.resolve(), prior)
            if module in LOCK['modules']:
                mods['overrides/mods/' + jar.name] = jar
    standard = pack('standard', args.rc2, dest, mods)
    if args.portable:
        pack('portable', args.portable, dest, {'modpack.zip': standard})
    if args.dndesires:
        server(standard, args.dndesires, dest, args.external_mods)


if __name__ == '__main__':
    main()
