"""Build four client/server overlays from separately supplied, pinned originals."""
from pathlib import Path, PurePosixPath
import json
import re
import shutil
import subprocess
import sys
import zipfile

from guards import deflate, pack
from reproduce import check, digest

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / 'modules/server-overlays'
HOT = 'hotbath-registry-fix'
SLUGS = ('backport-cat-serializer', HOT, 'tracks-block-tag-fix', 'worldedit-direction')


def providers(files, server):
    """Load and validate the four overlay producer specs, mapping input digests to module/spec pairs."""
    sources = {}
    for slug in SLUGS:
        module = BASE / slug
        spec = json.loads((module / 'producer.json').read_bytes())
        key = spec['input']['sha256'] if 'input' in spec else spec['inputSha256']
        name = spec['artifact']
        check(PurePosixPath(name).name == name and name.endswith('.jar')
              and not any(c in name for c in '\\:\0'), 'invalid local artifact name')
        target = spec['productionSha256']
        expected_names = [path for path, sha in server.items() if sha == target]
        check(re.fullmatch('[0-9a-f]{64}', key) and len(expected_names) == 1
              and key != target and key not in sources, 'unexpected shared overlay digest')
        # The historical Tracks mod kept its original filename on both sides.
        check(files['overrides/mods/' + expected_names[0]][0] == target,
              'client and server overlay targets differ')
        sources[key] = (module, spec)
    return sources


def hotbath_order(names, modified):
    """Return sorted archive members with the modified compiled entry placed last."""
    unique = set(names)
    check(len(unique) == len(names) and modified in unique, 'invalid Hot Bath entry set')
    return sorted(unique - {modified}) + [modified]


def repack_hotbath(artifact, spec, java_home):
    """Reproduce the historical Hot Bath ZIP envelope from the verified standalone builder output."""
    # The standalone builder verifies all file contents. Its new container uses different
    # ZIP flags and ordering. Keep that signed-off stage and reproduce the old envelope separately.
    stage = artifact.parent / 'historical'
    stage.mkdir()
    with zipfile.ZipFile(artifact) as archive:
        order = hotbath_order(archive.namelist(), spec['compiledEntry'])
        contents = [archive.read(n) for n in order]
    javac = java_home / 'bin/javac'
    subprocess.run([javac, '--release', '21', '-proc:none', '-d', stage, HERE / 'GuardDeflate.java'], check=True)
    data = pack(order, contents, deflate(java_home / 'bin/java', stage, contents))
    check(digest(data) == spec['productionSha256'], 'historical Hot Bath SHA-256 mismatch')
    output = stage / artifact.name
    with output.open('xb') as f:
        f.write(data)
    return output


def build_shared(args, root, sources, available):
    """Build each available shared overlay, verify its digest, copy notices, and yield final paths."""
    check(args.shared_sdk.is_dir() and args.java_home, 'need --shared-sdk directory and --java-home')
    for key, (module, spec) in sources.items():
        source = available.get(key)
        if source is None:
            print('missing input for', module.name)
            continue
        check(digest(source) == key, 'changed input for ' + module.name)
        stage = root / 'shared-builds' / module.name
        command = [sys.executable, '-B', module / 'build.py', '--input-jar', source,
                   '--dependencies', args.shared_sdk, '--java-home', args.java_home, '--output', stage]
        if module.name == HOT:
            if not args.hotbath_source:
                print('skipping Hot Bath until --hotbath-source is supplied')
                continue
            check(digest(args.hotbath_source) == spec['upstreamSource']['sha256'], 'unexpected Hot Bath source')
            command += ['--upstream-source', args.hotbath_source]
        subprocess.run(command, check=True)
        result = stage / spec['artifact']
        if module.name == HOT:
            result = repack_hotbath(result, spec, args.java_home)
        check(digest(result) == spec['productionSha256'], 'shared overlay mismatch: ' + module.name)
        for side in ('client', 'server'):
            dest = root / side / 'notices' / module.name
            dest.mkdir(parents=True)
            for name in ('LICENSE.txt', 'NOTICE.txt', 'NOTICE.md', 'UPSTREAM.md'):
                if (module / name).is_file():
                    shutil.copyfile(module / name, dest / name)
            if (module / 'licenses').is_dir():
                shutil.copytree(module / 'licenses', dest / 'licenses')
        yield result
