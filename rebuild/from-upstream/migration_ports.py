"""Rebuild additional 1.21.1 migration artifacts using only verified external sources."""
from pathlib import Path
from hashlib import sha256
import io
import os
import re
import struct
import subprocess
import zlib

from guards import deflate, pack
from migration_inputs import LOCK, source


def streamed(names, contents, blocks, stamps, nerfad):
    """Reproduce the two old ZIP32 layouts, including the JAR marker and descriptors."""
    data = io.BytesIO()
    central = []
    for index, (name, raw, compressed, stamp) in enumerate(zip(names, contents, blocks, stamps, strict=True)):
        path = name.encode('ascii')
        directory = name.endswith('/')
        # The legacy Potted Farms repack retained bit 3 in the headers but
        # stored sizes inline and omitted the trailing descriptor.
        flagged = not directory and (nerfad or index != len(names) - 1)
        descriptor = flagged and nerfad
        version = 10 if directory and nerfad else 20
        flags = (2048 if nerfad else 0) | (8 if flagged else 0)
        extra = b'\xfe\xca\x00\x00' if not index else b''
        offset = data.tell()
        year, month, day, hour, minute, second = stamp
        clock = hour << 11 | minute << 5 | second >> 1
        date = (year - 1980) << 9 | month << 5 | day
        block = b'' if directory else compressed
        header = struct.pack('<5H', version, flags, 0 if directory else 8, clock, date)
        sizes = struct.pack('<III', zlib.crc32(raw), len(block), len(raw))
        lengths = struct.pack('<HH', len(path), len(extra))
        data.write(b'PK\x03\x04' + header + (bytes(12) if descriptor else sizes) + lengths + path + extra + block)
        if descriptor:
            data.write(b'PK\x07\x08' + sizes)
        central.append(b'PK\x01\x02' + struct.pack('<H', version) + header + sizes + lengths
                       + struct.pack('<HHHII', 0, 0, 0, 0, offset) + path + extra)
    offset = data.tell()
    for entry in central:
        data.write(entry)
    data.write(struct.pack('<I4H2IH', 0x06054b50, 0, 0, len(names), len(names), data.tell() - offset, offset, 0))
    return data.getvalue()


def adjust_unbreaking(data):
    """Rewrite the Potted Farms unbreaking predicate to use the modern data-component check."""
    lines = data.decode().splitlines(keepends=True)
    original = lines[-1]
    condition = 'if data entity @s Item.components."minecraft:enchantments".levels."minecraft:unbreaking"'
    if 'unbreaking_10' not in original or 'if entity @s[' not in original:
        raise ValueError('unexpected legacy Potted Farms condition')
    lines[-1] = re.sub(r'if entity @s\[.*?\] unless predicate', condition + ' unless predicate', original)
    return ''.join(lines).encode()


def build(args, root, client, server, digest):
    """Yield each verified migration port JAR, compiling sources or repacking fixed layouts as needed."""
    work = root / 'migration-ports'
    work.mkdir()
    javac, java = [args.java_home / 'bin' / (name + ('.exe' if os.name == 'nt' else ''))
                   for name in ('javac', 'java')]
    compiler = [javac, '--release', '21', '-proc:none', '-g', '-encoding', 'UTF-8']
    subprocess.run([*compiler, '-d', work, Path(__file__).with_name('GuardDeflate.java')], check=True)
    classpath = []
    if args.guard_sdk:
        for group, folder in [('guard', args.guard_sdk), ('main', args.sdk)]:
            for key, checksum in LOCK['portSDK'][group].items():
                if Path(key).name != key or digest(folder / key) != checksum:
                    raise ValueError('incorrect migration dependency: ' + key)
                classpath.append(str((folder / key).resolve()))
    for slug, spec in LOCK['ports'].items():
        name = spec['artifact']
        if not (spec['sha256'] == client['overrides/mods/' + name][0] == server[name]):
            raise ValueError('migration target mismatch: ' + name)
        if spec['sourceRoot'] and not classpath:
            continue
        stage = work / slug
        stage.mkdir()
        files, sources = {}, []
        for key, checksum in spec['inputs'].items():
            raw = source(args.migration_sources, spec['base'] + '/' + key, checksum, getattr(args, 'cache', ()))
            if key.endswith('.java'):
                path = stage / Path(key).name
                with path.open('xb') as out:
                    out.write(raw)
                sources.append(path)
            else:
                files[key.removeprefix(spec['sourceRoot'])] = raw
        if sources:
            classes = stage / 'classes'
            subprocess.run([*compiler, '-cp', os.pathsep.join(classpath), '-d', classes, *sources], check=True)
            for path in classes.rglob('*.class'):
                files[path.relative_to(classes).as_posix()] = path.read_bytes()
            props = dict(s.split('=', 1) for s in files.pop('gradle.properties').decode().splitlines()
                         if '=' in s and not s.startswith('#'))
            meta = 'META-INF/neoforge.mods.toml'
            files[meta] = re.sub(r'\$\{(\w+)\}', lambda m: props[m[1]], files[meta].decode()).encode()
            files['META-INF/MANIFEST.MF'] = b'Manifest-Version: 1.0\r\n\r\n'
        if slug == 'create-nerfad':
            files['META-INF/MANIFEST.MF'] = b'Manifest-Version: 1.0\r\nCreated-By: 21.0.10 (Eclipse Adoptium)\r\n\r\n'
        if slug == 'potted-farms':
            fn = 'data/potted_farms/function/take_unbreaking_damage.mcfunction'
            files[fn] = adjust_unbreaking(files[fn])
        for key in spec['crlf']:
            files[key] = files[key].replace(b'\n', b'\r\n')
        names, stamps = zip(*spec['layout'])
        if set(files) != {k for k in names if not k.endswith('/')} or len(names) != len(set(names)):
            raise ValueError('unexpected migration archive contents: ' + name)
        contents = [files.get(k, b'') for k in names]
        blocks = list(deflate(java, work, contents))
        if sources:
            result = pack(names, contents, blocks, stamps)
        else:
            result = streamed(names, contents, blocks, stamps, slug == 'create-nerfad')
        if sha256(result).hexdigest() != spec['sha256']:
            raise ValueError('incorrect migration archive: ' + name)
        output = stage / name
        output.write_bytes(result)
        yield output
