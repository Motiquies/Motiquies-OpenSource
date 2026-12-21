"""Build Immersive Paintings from source, including the original-colors and F7 overlays.

Build tools are separate from the GPL-3.0-only code in modules/rc3/painting-key.
No JAR from a previous Motiquies release is an input.
"""
from pathlib import Path, PurePosixPath
from io import BytesIO
import json
import os
import re
import subprocess
import zipfile

from guards import deflate, pack
from reproduce import LOCK, PAINT, SOURCE, check, digest, painting_sources, record

HERE = Path(__file__).resolve().parent
SPEC = json.loads((HERE / 'painting.lock.json').read_bytes())
RGB = json.loads((PAINT / 'rgb-delta.json').read_bytes())
CLIENT = json.loads((PAINT / 'dependencies.lock.json').read_bytes())
SDK_JARS = [k for k in SPEC['sdk'] if k.startswith(('common-', 'imageio-'))]
COMMON = 'common/src/main/resources/'
NEO = 'neoforge/src/main/resources/'
NOTICES = 'THIRD_PARTY_NOTICES.md'
LICENSE = 'LICENSE_Immersive Paintings'
BSD = 'licenses/TwelveMonkeys-BSD-3-Clause.txt'


def safe(base, name):
    """Resolve a safe relative path under base, rejecting traversal, symlinks, and escaping targets."""
    path = PurePosixPath(name)
    check(path.parts and not path.is_absolute() and '..' not in path.parts
          and name == path.as_posix() and not any(c in name for c in '\\:\0'), 'unsafe painting path')
    location = base.joinpath(*path.parts)
    check(not location.is_symlink() and location.resolve().is_relative_to(base.resolve()), 'unsafe painting target')
    return location


def read_pinned(base, name, expected):
    """Read a pinned source file, tolerating only a CRLF/LF conversion when the raw digest differs."""
    data = safe(base, name).read_bytes()
    if digest(data) != expected:
        lf = data.replace(b'\r\n', b'\n')
        data = lf if digest(lf) == expected else lf.replace(b'\n', b'\r\n')
    check(digest(data) == expected, 'changed painting input ' + name)
    return data


def put(base, name, data):
    """Write bytes to a new safe path, creating parent directories and refusing overwrites."""
    target = safe(base, name)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as stream:
        stream.write(data)


def apply_changes(raw, rule):
    """Apply line-range additions to a source file and verify the resulting digest."""
    lines = raw.decode('utf8').splitlines()
    cursor = 0
    output = []
    for start, end, additions in rule['edits']:
        check(cursor <= start <= end <= len(lines), 'invalid original-colors edit')
        output.extend(lines[cursor:start])
        output.extend(additions)
        cursor = end
    result = ('\n'.join(output + lines[cursor:]) + '\n').encode('utf8')
    check(digest(result) == rule['sha256'], 'unexpected original-colors source')
    return result


def jarjar():
    """Return the nested JAR metadata for the TwelveMonkeys SDK libraries."""
    jars = []
    for name in SDK_JARS:
        group = 'com.twelvemonkeys.' + name.split('-')[0]
        artifact = name.removesuffix('-3.12.0.jar')
        jars.append(dict(identifier=dict(group=group, artifact=artifact),
                         version=dict(range='[3.12.0,)', artifactVersion='3.12.0'),
                         path='META-INF/jarjar/' + name, isObfuscated=False))
    return {'jars': jars}


def tools(args, available):
    """Verify compiler version and all development/SDK JAR digests, returning javac, java, and libraries."""
    check(args.java_home and args.sdk and args.painting_sdk and args.painting_source,
          'paintings require --java-home, --sdk, --painting-sdk and --painting-source')
    suffix = '.exe' if os.name == 'nt' else ''
    javac, java = [args.java_home.resolve() / 'bin' / (name + suffix) for name in ('javac', 'java')]
    check(subprocess.check_output([javac, '-version'], text=True).strip().split()[-1] == '21.0.10',
          'use the pinned javac 21.0.10')
    libraries = {}
    for name, key in SPEC['development'].items():
        path = safe(args.sdk.resolve(), name)
        check(digest(path) == key, 'incorrect development JAR ' + name)
        libraries[name] = path
    for name, spec in SPEC['sdk'].items():
        key = spec['sha256']
        path = available.get(key) or safe(args.painting_sdk.resolve(), name)
        check(digest(path) == key, 'incorrect painting dependency ' + name)
        libraries[name] = path
    return javac, java, libraries


def compile_sources(javac, dest, sources, libraries, options):
    """Compile sorted sources via a quoted javac argfile and return the resulting class bytes by path."""
    dest.mkdir()
    arguments = [*options, '--release', '21', '-encoding', 'UTF-8', '-proc:none',
                 '-classpath', os.pathsep.join(map(str, libraries)), '-d', dest, *sorted(sources)]
    check(all(not any(c in str(value) for c in '"\n\r') for value in arguments), 'invalid javac path')
    argfile = dest.with_suffix('.args')
    argfile.write_bytes('\n'.join('"' + str(arg).replace('\\', '/') + '"' for arg in arguments).encode())
    subprocess.run([javac, '-J-Duser.language=en', '-J-XX:ActiveProcessorCount=2', '@' + str(argfile)], check=True)
    return {file.relative_to(dest).as_posix(): file.read_bytes() for file in dest.rglob('*.class')}


def verify_classes(classes, expected):
    """Check that compiled class names and SHA-256 digests match the pinned expectation exactly."""
    check(classes.keys() == expected.keys(), 'wrong painting class set')
    for name, data in classes.items():
        check(digest(data) == expected[name], 'wrong painting bytecode ' + name)


def resources(source, libraries):
    """Build server resource bytes, manifest, notices, and nested SDK JARs for the painting module."""
    props = dict(line.split('=', 1) for line in source['gradle.properties'].decode().splitlines()
                 if '=' in line and not line.lstrip().startswith('#'))
    props['version'] = '0.7.15'
    files = {}
    for prefix in [COMMON, NEO]:
        for key, raw in source.items():
            if not key.startswith(prefix):
                continue
            name = key[len(prefix):]
            if name in ('META-INF/neoforge.mods.toml', 'immersive_paintings.mixins.json', 'pack.mcmeta'):
                text = raw.decode('utf8').replace('\r\n', '\n')
                raw = re.sub(r'\$\{(\w+)\}', lambda match: props[match[1]], text).encode()
            # The source tree includes additional data pack examples excluded from the upstream JAR.
            if name in SPEC['serverOrder']:
                files[name] = raw
    lines = ['Manifest-Version: 1.0', 'Specification-Title: ' + props['mod_name'],
             'Specification-Vendor: ' + props['mod_author'], 'Specification-Version: 0.7.15',
             'Implementation-Title: neoforge', 'Implementation-Version: 0.7.15',
             'Implementation-Vendor: ' + props['mod_author'], 'Built-On-Minecraft: ' + props['minecraft_version']]
    files['META-INF/MANIFEST.MF'] = ('\r\n'.join(lines) + '\r\n\r\n').encode()
    files[NOTICES] = source[NOTICES]
    files[LICENSE] = source['LICENSE']
    files['META-INF/' + BSD] = source[BSD]
    for name in SDK_JARS:
        files['META-INF/jarjar/' + name] = libraries[name].read_bytes()
    files['META-INF/jarjar/metadata.json'] = (json.dumps(jarjar(), indent=2) + '\n').replace('\n', '\r\n').encode()
    return files


def server_stamp(name):
    """Return the fixed ZIP timestamp expected for a server painting archive member."""
    if name in (NOTICES, LICENSE, 'META-INF/' + BSD):
        return (2026, 8, 19, 13, 57, 42)
    if name == 'META-INF/licenses/':
        return (2026, 8, 19, 14, 11, 10)
    if name.startswith(('net/', 'owens/')):
        return (2026, 8, 19, 14, 11, 6)
    return (2026, 8, 19, 14, 11, 8)


def server_jar(javac, java, work, entries):
    """Pack the server painting JAR in pinned order with fixed timestamps and verify its digest."""
    subprocess.run([javac, '--release', '21', '-proc:none', '-d', work, HERE / 'GuardDeflate.java'], check=True)
    names = SPEC['serverOrder']
    check(len(set(names)) == len(names) and {x for x in names if not x.endswith('/')} == entries.keys(),
          'wrong server archive members')
    contents = [b'' if k.endswith('/') else entries[k] for k in names]
    data = pack(names, contents, deflate(java, work, contents), [server_stamp(n) for n in names])
    check(digest(data) == SPEC['serverSha256'], 'wrong server painting archive')
    return data


def assemble_client(source, server_files, classes, f7, rgb, work):
    """Combine server, RGB, and F7 classes with translations to reconstruct the historical client JAR."""
    # The two unchanged nested classes retain their original Gradle build flags.
    classes = {**classes, **{name: rgb[name] for name in SPEC['rgbClasses']}, **f7}
    verify_classes(classes, SPEC['clientClasses'])
    changes = json.loads((PAINT / 'translation-delta.json').read_bytes())
    translations = {}
    for name, delta in changes.items():
        old = json.loads(server_files[name])
        old.update(RGB['translations'].get(name, {}))
        old.update(delta)
        translations[name] = json.dumps(old, ensure_ascii=False).encode()
    # Preserve the historical ZIP for comparison, and provide the five missing source edits separately.
    historical = painting_sources(source, LOCK['sourceStamp'], translations)
    with zipfile.ZipFile(BytesIO(historical)) as archive:
        for key in archive.namelist():
            data = archive.read(key)
            if key in RGB['java']:
                data = apply_changes(data, RGB['java'][key])
            put(work / 'client-source', key, data)
    put(work / 'client-source', COMMON + 'icon.png', server_files['icon.png'])
    put(work / 'client-source', 'SOURCE-NOTES.md', (PAINT / 'SOURCE-NOTES.md').read_bytes())
    changed = LOCK['modules']['painting-key']
    patched = {k[0] for k in changed}
    contents = {**server_files, **classes, **translations, SOURCE: historical,
                'META-INF/ImmersivePaintings-Modifications.txt': (PAINT / 'MODIFICATIONS.txt').read_bytes()}
    buf = BytesIO()
    with zipfile.ZipFile(buf, 'x') as archive:
        for name in SPEC['serverOrder']:
            if name in patched:
                continue
            folder = name.endswith('/')
            attr = (0o40775 << 16) | 16 if folder else 0o600 << 16
            archive.writestr(record([name, LOCK['sourceStamp'], attr, 8]), b'' if folder else contents[name])
        for entry in changed:
            archive.writestr(record(entry), contents[entry[0]])
    data = buf.getvalue()
    check(digest(data) == CLIENT['sha256'], 'wrong client painting archive')
    return data


def paintings(args, root, available, files, server):
    """Compile and verify both painting JARs from pinned sources, yielding the server then client output."""
    javac, java, libs = tools(args, available)
    check(server[SPEC['server']] == SPEC['serverSha256'], 'unexpected server target')
    check(files['overrides/mods/' + CLIENT['file']][0] == CLIENT['sha256'], 'unexpected client target')
    work = root / 'painting-build'
    work.mkdir()
    upstream = args.painting_source.resolve(strict=True)
    metadata = LOCK['paintInputs'] | SPEC['extraSources']
    sources = {name: read_pinned(upstream, name, expected) for name, expected in metadata.items()}
    src = work / 'server-source'
    for name, content in sources.items():
        put(src, name, content)
    inputs = [src / name for name in sources if name.startswith(('common/src/main/java/', 'neoforge/src/main/java/'))
              and name.endswith('.java')]
    cp = list(libs.values())
    # The public KotlinForForge input supplies compile-only Kotlin annotation definitions for Fzzy Config.
    kotlin = available.get('2785a4dd6de5c6c56065fd8eb789c82771bd2ee773c30794c23160a3b2c39139')
    if kotlin:
        with zipfile.ZipFile(kotlin) as jar:
            data = jar.read('META-INF/jarjar/kotlin-stdlib-2.4.0.jar')
        check(digest(data) == 'ccb14ff83fabcb11458b798dbc9824748ccdffeec79c9aba789e6ed1cda86b1c',
              'unexpected KotlinForForge library')
        put(work, 'kotlin-stdlib.jar', data)
        cp.append(work / 'kotlin-stdlib.jar')
    classes = compile_sources(javac, work / 'base', inputs, cp, ['-g'])
    verify_classes(classes, SPEC['serverClasses'])
    resources_map = resources(sources, libs)
    original = server_jar(javac, java, work, {**classes, **resources_map})
    for name, recipe in RGB['java'].items():
        put(work / 'original-colors', name, apply_changes(sources[name], recipe))
    api = [work / 'base', *cp]
    rgb = compile_sources(javac, work / 'rgb', (work / 'original-colors').rglob('*.java'), api, ['-g', '-parameters'])
    f7 = compile_sources(javac, work / 'f7', (PAINT / 'src').rglob('*.java'), api, [])
    verify_classes(f7, CLIENT['classes'])
    current = assemble_client(src, resources_map, classes, f7, rgb, work)
    for name, data in [(SPEC['server'], original), (CLIENT['file'], current)]:
        put(work, name, data)
        yield work / name
