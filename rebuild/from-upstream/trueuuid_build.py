"""Compile the external TrueUUID 1.2.1 production sources without altering login logic."""
from hashlib import sha256
from pathlib import Path
import json
import os
import re
import shutil
import subprocess

from guards import deflate, pack
from migration_inputs import source

LOCK = json.loads(Path(__file__).with_name('trueuuid.lock.json').read_bytes())
BASE = 'trueuuid-login-proxy-fix/'


def classpath(folders, digest):
    """Locate and verify each locked TrueUUID compiler JAR across the supplied SDK folders."""
    result = {}
    for name, expected in LOCK['classpath'].items():
        if Path(name).name != name:
            raise ValueError('invalid classpath entry')
        path = next((folder / name for folder in folders if folder and (folder / name).is_file()), None)
        if not path or digest(path) != expected:
            raise ValueError('missing or different TrueUUID SDK file: ' + name)
        result[name] = path.resolve()
    return result


def materialize(inputs):
    """Build archive resources, expanding Gradle placeholders in mod metadata and normalizing JSON."""
    meta = 'META-INF/neoforge.mods.toml'
    contents = {'META-INF/MANIFEST.MF': b'Manifest-Version: 1.0\r\n\r\n'}
    settings = dict(line.split('=', 1) for line in inputs['gradle.properties'].decode().splitlines()
                    if line.startswith('mod_'))
    settings.update(neoforge_version_range='[21.1.213,)', minecraft_version_range='[1.21.1,1.21.2)',
                    javafml_version_range='[4,)')
    for name, path in LOCK['resources'].items():
        raw = inputs[path]
        if name == meta:
            raw = re.sub(r'\$\{(\w+)\}', lambda m: settings[m[1]], raw.decode()).encode()
        elif name.endswith('.json'):
            raw = raw.replace(b'\n', b'\r\n')
        contents[name] = raw
    return contents


def build(args, root, client, digest):
    """Compile Java 17 protocol and Java 21 sources, pack the release JAR, and verify its digest."""
    if not args.migration_sources or not args.java_home:
        raise ValueError('TrueUUID needs migration sources and both JDKs')
    name = LOCK['artifact']
    if client['overrides/mods/' + name][0] != LOCK['sha256']:
        raise ValueError('wrong TrueUUID release')
    libs = classpath([args.sdk, args.guard_sdk, args.codec_sdk, args.uuid_sdk], digest)
    inputs = {k: source(args.migration_sources, BASE + k, v, getattr(args, 'cache', ())) for k, v in LOCK['inputs'].items()}
    work = root / 'trueuuid'
    work.mkdir()
    classes = work / 'classes'
    suffix = '.exe' if os.name == 'nt' else ''
    jdk = args.java_home / 'bin'
    compiler = jdk / ('javac' + suffix)
    for version, javac in [('17', args.protocol_jdk / 'bin' / ('javac' + suffix)), ('21', compiler)]:
        paths = []
        for path, data in inputs.items():
            if not path.endswith('.java') or path.startswith('shared/protocol/') != (version == '17'):
                continue
            if '/src/acceptanceHooks/' in path:
                raise ValueError('test hooks are not release inputs')
            dst = work / Path(path).name
            with dst.open('xb') as stream:
                stream.write(data)
            paths.append(dst)
        cp = [libs['gson-2.10.1.jar']] if version == '17' else [*libs.values(), classes]
        subprocess.run([javac, '-encoding', 'UTF-8', '-proc:none', '-g', '--release', version,
                        '-cp', os.pathsep.join(map(str, cp)), '-d', classes, *paths], check=True, timeout=120)
    contents = materialize(inputs)
    for path in classes.rglob('*.class'):
        contents[path.relative_to(classes).as_posix()] = path.read_bytes()
    names = LOCK['layout']
    if len(names) != len(set(names)) or set(contents) != {n for n in names if not n.endswith('/')}:
        raise ValueError('incorrect TrueUUID class or asset set')
    blocks = [contents.get(n, b'') for n in names]
    subprocess.run([compiler, '-proc:none', '-d', work, Path(__file__).with_name('GuardDeflate.java')],
                   check=True, timeout=60)
    data = pack(names, blocks, deflate(jdk / ('java' + suffix), work, blocks))
    if sha256(data).hexdigest() != LOCK['sha256']:
        raise ValueError('incorrect TrueUUID archive')
    target = work / name
    target.write_bytes(data)
    shutil.copyfile(args.migration_sources / 'projects/ports' / BASE / 'LICENSE', work / 'LICENSE')
    return target
