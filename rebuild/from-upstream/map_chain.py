"""Rebuild the two RC3 MapSyncer targets and optional migration component from verified inputs."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
MODULES = HERE.parents[1] / 'modules'
MAP = MODULES / 'mapsync-hybrid-server'
MIG = MODULES / 'client-data-migration'
SNAPSHOT = 'mapsyncer-motiquies-snapshot-neoforge-1.21.1.jar'
SLF = '0818930dc8d7debb403204611691da58e49d42c50b6ffcfdce02dadb7c3c2b6c'


def checked(path, expected):
    """Raise ValueError unless the file's SHA-256 matches expected, then return the path."""
    with path.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != expected:
            raise ValueError('incorrect map input or artifact: ' + path.name)
    return path


def patch_source(raw):
    """Apply the pinned HashUtils line-range edits and verify both input and result digests."""
    if hashlib.sha256(raw).hexdigest() != 'f488e090ebd62e8f042e157b4fc9dd301e9b76b12598524eabdf4aec8ba64792':
        raise ValueError('incorrect HashUtils source')
    lines = raw.decode('utf8').splitlines()
    for start, end, insert in reversed(json.loads((HERE / 'map-zip/changes.json').read_bytes())):
        lines[start:end] = insert
    result = ('\r\n'.join(lines) + '\r\n').encode('utf8')
    if hashlib.sha256(result).hexdigest() != '0d03828410058afdb4b4c82809daa7029dfd221fcd2f67807b532ddaf2c7d4af':
        raise ValueError('incorrect HashUtils delta')
    return result


def stage_sdk(records, sdk, target, client):
    """Copy verified SDK records into a staging root, substituting the MapSyncer snapshot and rejecting traversal."""
    seen = set()
    for entry in records:
        key = entry['path']
        rel = Path(key)
        if rel.is_absolute() or '..' in rel.parts or ':' in key or '\\' in key:
            raise ValueError('unsafe SDK input')
        if key in seen:
            checked(target / rel, entry['sha256'])
            continue
        seen.add(key)
        if key == 'game/mods/' + SNAPSHOT:
            src = client
        else:
            src = (sdk / rel).resolve(strict=True)
            if not src.is_relative_to(sdk):
                raise ValueError('SDK input outside root')
        dst = target / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        with checked(src, entry['sha256']).open('rb') as source, dst.open('xb') as stream:
            shutil.copyfileobj(source, stream)


def map_chain(args, root, files, server):
    """Build MapSyncer server and client artifacts, test region ZIP I/O, and optionally build migration."""
    import os
    if not all((args.map_sdk, args.map_source, args.map_base, args.java_home, args.sdk)):
        raise ValueError('map rebuild requires --map-sdk, --map-source, --map-base, --java-home and --sdk')
    home = args.java_home.resolve(strict=True)
    source = args.map_source.resolve(strict=True)
    sdk = args.map_sdk.resolve(strict=True)
    slf = checked(args.sdk.resolve() / 'slf4j-api-2.0.9.jar', SLF)
    base = checked(args.map_base.resolve(), '7e96f19dc703fe1a8c22b7deea8144e2b69c3632b3afc591d2bb84024f8c184a')
    raw = (source / 'libs/core/src/main/java/com/mapsyncer/util/HashUtils.java').read_bytes()
    edited = patch_source(raw)
    work = root / 'map-chain'
    work.mkdir()

    def run(*cmd):
        """Run one build or test subprocess inside the map-chain work directory."""
        subprocess.run(cmd, cwd=work, check=True)

    common = ['--sdk-root', sdk, '--java-home', home, '--base', base]
    stage = work / 'stage'
    run(sys.executable, '-B', MAP / 'build.py', *common, '--output', stage, '--upstream-root', source)
    build = [sys.executable, '-B', MAP / 'build_production.py', *common]
    run(*build, '--output', work / 'server', '--stage6i',
        stage / 'mapsyncer-motiquies-hybrid-source-neoforge-1.21.1.jar')
    srv = checked(work / 'server/mapsyncer-motiquies-bandwidth-server-neoforge-1.21.1.jar',
                  server['mapsyncer-motiquies-hybrid-stage6i-neoforge-1.21.1.jar'])
    run(*build, '--output', work / 'client', '--upstream-root', source)
    original = checked(work / 'client' / SNAPSHOT, '7cc91a38f549e4eb411210cf02ff65ee08f80251e0d434d83da68a2657ddfbfe')

    suffix = '.exe' if os.name == 'nt' else ''
    javac, java = [home / 'bin' / (name + suffix) for name in ('javac', 'java')]
    src = work / 'HashUtils.java'
    src.write_bytes(edited)
    classes = work / 'classes'
    key = 'com/mapsyncer/util/HashUtils.class'
    run(javac, '-g', '--release', '17', '-encoding', 'UTF-8', '-proc:none', '-cp', slf, '-d', classes, src)
    artifact = work / SNAPSHOT
    with ZipFile(original) as before, ZipFile(artifact, 'x') as after:
        if before.namelist().count(key) != 1:
            raise ValueError('missing or duplicate HashUtils')
        for item in before.infolist():
            data = (classes / key).read_bytes() if item.filename == key else before.read(item)
            after.writestr(item, data)
        after.comment = before.comment
    checked(artifact, files['overrides/mods/' + SNAPSHOT][0])
    run(javac, '--release', '21', '-encoding', 'UTF-8', '-proc:none', '-cp', artifact,
        '-d', work / 'tests', HERE / 'map-zip/RegionZipIoTest.java')
    run(java, '-Xmx128m', '-cp', os.pathsep.join(map(str, (work / 'tests', artifact, slf))),
        'RegionZipIoTest', work / 'fixture', '5600')
    result = [srv, artifact]
    if args.migration_sdk:
        records = json.loads((MIG / 'dependencies.lock.json').read_bytes())['classpath']
        staged = work / 'migration-sdk'
        stage_sdk(records, args.migration_sdk.resolve(strict=True), staged, original)
        run(sys.executable, '-B', MIG / 'build.py', '--sdk-root', staged,
            '--java-home', home, '--output', work / 'migration')
        name = 'motiquies-client-migration-0.3.26.jar'
        result.append(checked(work / 'migration' / name, files['overrides/mods/' + name][0]))
    return result
