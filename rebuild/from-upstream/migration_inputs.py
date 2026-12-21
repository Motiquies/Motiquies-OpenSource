"""Build historical compatibility components from a pinned public migration checkout."""
from pathlib import Path
from hashlib import sha256
import json
import os
import re
import subprocess

from guards import deflate, pack

LOCK = json.loads(Path(__file__).with_name('migration-inputs.json').read_bytes())


def source(checkout, key, expected):
    """Read a source file inside the pinned checkout, normalizing text line endings and verifying its digest."""
    root = (checkout / 'projects/ports').resolve(strict=True)
    path = (root / key).resolve(strict=True)
    if not path.is_relative_to(root):
        raise ValueError('migration input outside source directory')
    data = path.read_bytes()
    if path.suffix.lower() not in {'.png', '.jpg', '.ogg'}:
        data = data.replace(b'\r\n', b'\n')
    if sha256(data).hexdigest() != expected:
        raise ValueError('migration input mismatch: ' + key)
    return data


def client_templates(checkout, client):
    """Only historical client defaults. No runtime or server config is read."""
    outputs = {}
    for name, spec in LOCK['clientTemplates'].items():
        text = source(checkout, spec['source'], spec['sha256']).decode()
        lines = []
        for line in spec['lines']:
            if isinstance(line, str):
                lines.append(line)
                continue
            prefix, (start, length), suffix = line
            if not (0 <= start < start + length <= len(text)):
                raise ValueError('invalid migration text span')
            lines.append(prefix + text[start:start + length] + suffix)
        data = '\r\n'.join(lines).encode()
        if sha256(data).hexdigest() != client[name][0]:
            raise ValueError('client config mismatch: ' + name)
        outputs[name] = data
    return outputs


def pitch(args, root, client, server, digest):
    """Compile and package the respawn pitch compatibility JAR from verified public sources."""
    spec = LOCK['respawn']
    name = spec['artifact']
    if not args.java_home or not args.sdk:
        raise ValueError('--migration-sources requires --sdk and --java-home')
    if not (spec['sha256'] == client['overrides/mods/' + name][0] == server[name]):
        raise ValueError('respawn target differs between client and server')
    stage = root / 'respawn'
    classes = stage / 'classes'
    classes.mkdir(parents=True)
    libraries = []
    for jar, expected in spec['classpath'].items():
        dep = args.sdk / jar
        if Path(jar).name != jar or digest(dep) != expected:
            raise ValueError('incorrect respawn compiler dependency: ' + jar)
        libraries.append(dep.resolve())
    inputs = {}
    sources = []
    for key, expected in spec['sources'].items():
        data = source(args.migration_sources, key, expected)
        rel = key.removeprefix('respawn-pitch-compat/')
        if rel.endswith('.java'):
            path = stage / Path(rel).name
            path.write_bytes(data)
            sources.append(path)
        else:
            inputs[rel.removeprefix('src/main/resources/')] = data
    properties = dict(line.split('=', 1) for line in inputs.pop('gradle.properties').decode().splitlines()
                      if '=' in line and not line.startswith('#'))
    meta = 'META-INF/neoforge.mods.toml'
    inputs[meta] = re.sub(r'\$\{(\w+)\}', lambda match: properties[match[1]], inputs[meta].decode()).encode()
    jdk = args.java_home / 'bin'
    javac, java = [jdk / (n + ('.exe' if os.name == 'nt' else '')) for n in ('javac', 'java')]
    compile_args = [javac, '--release', '21', '-proc:none', '-encoding', 'UTF-8']
    subprocess.run([*compile_args, '-g', '-classpath', os.pathsep.join(map(str, libraries)),
                    '-d', classes, *sources], check=True)
    subprocess.run([*compile_args, '-d', stage, Path(__file__).with_name('GuardDeflate.java')], check=True)
    members = {'META-INF/': b'', 'META-INF/MANIFEST.MF': b'Manifest-Version: 1.0\r\n\r\n'}
    for item in sorted(classes.rglob('*'), key=lambda p: p.relative_to(classes).as_posix()):
        members[item.relative_to(classes).as_posix() + ('/' if item.is_dir() else '')] = (
            b'' if item.is_dir() else item.read_bytes())
    mixin = 'respawn_pitch_compat.mixins.json'
    members[mixin] = inputs.pop(mixin)
    members[meta] = inputs.pop(meta)
    for directory in ('assets/', 'assets/minecraft/', 'assets/minecraft/lang/'):
        members[directory] = b''
    for key, data in sorted(inputs.items()):
        if not key.startswith('assets/minecraft/lang/') or not key.endswith('.json'):
            raise ValueError('unexpected respawn resource')
        members[key] = data.replace(b'\n', b'\r\n')
    contents = list(members.values())
    result = pack(list(members), contents, deflate(java, stage, contents))
    if sha256(result).hexdigest() != spec['sha256']:
        raise ValueError('respawn JAR digest mismatch')
    output = stage / name
    output.write_bytes(result)
    return output
