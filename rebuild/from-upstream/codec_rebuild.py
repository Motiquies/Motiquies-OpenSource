"""Historical local ZstdNet container following the pinned public source build.

Keep the full source build with its additional MIT notices and accompanying files.
The comparison copy is not an authorization to distribute a binary.
"""
from pathlib import Path
import copy
import json
import os
import shutil
import subprocess
import sys
import zipfile

from reproduce import check, digest

MODULE = Path(__file__).resolve().parents[2] / 'modules/server-overlays/zstdnet-production-frame-fix'
PIN = json.loads((MODULE / 'dependencies.lock.json').read_bytes())
ARTIFACT = 'zstdnet-1.21.1-neoforge-1.4.9-framefix.2.jar'
SOURCE = PIN['javaSources'][-1]
HELPER = SOURCE.removeprefix('src/main/java/').removesuffix('.java') + '.class'
HELPER_SHA = 'f14f418e10c577f06ccba1c48bc114da0b526a0b24e3611887902a53e40665c0'
# Exact pre-release notice from the old container, including its historical QA status.
NOTICE = (b'Private compatibility candidate, not an upstream release. Original licenses retained. '
          b'Only bounded frame length reading/passthrough changed; compression and cipher implementations '
          b'unchanged. Not yet tested in a real NeoForge login.\n')


def input_key(files, server):
    """Verify historical ZstdNet targets and return the original input digest to allow."""
    target = PIN['historicalProductionSha256']
    check(target == server[ARTIFACT] == files['overrides/mods/' + ARTIFACT][0],
          'unexpected ZstdNet historical targets')
    check(PIN['inputSha256'] != target, 'need an unmodified ZstdNet original')
    return PIN['inputSha256']


def align_source(raw):
    """Remove the extra SPDX-induced blank line so public source matches the historical layout."""
    # The public file has an extra line for SPDX. Remove one blank line instead of the license.
    body = raw.replace(b'\r\n', b'\n')
    before = b';\n\nimport io.netty.buffer.ByteBuf;'
    check(body.startswith(b'// SPDX-License-Identifier: MIT\n') and body.count(before) == 1,
          'unexpected source layout')
    return body.replace(before, b';\nimport io.netty.buffer.ByteBuf;')


def historical_helper(stage, java_home, sdk):
    """Compile the single frame-length helper with historical debug flags and return its class bytes."""
    cp = []
    for dep in PIN['classpath']:
        match = next((p for p in sdk.rglob(dep['fileName']) if p.is_file() and digest(p) == dep['sha256']), None)
        check(match is not None, 'missing pinned codec dependency')
        cp.append(str(match.resolve()))
    original = (MODULE / SOURCE).read_bytes()
    check(digest(original) == PIN['sourceSha256'][SOURCE], 'changed codec source')
    source = stage / 'BoundedVanillaFrame.java'
    source.write_bytes(align_source(original))
    # The old class carried LineNumberTable and SourceFile without local variable tables.
    subprocess.run([java_home / 'bin/javac.exe', '--release', '21', '-proc:none', '-encoding', 'UTF-8',
                    '-g:source,lines', '-implicit:none', '-sourcepath', '', '-cp', os.pathsep.join(cp),
                    '-d', stage, source], check=True)
    contents = (stage / HELPER).read_bytes()
    check(digest(contents) == HELPER_SHA, 'unexpected historical codec helper class')
    return contents


def rebuild(args, root, original):
    """Rebuild the historical ZstdNet JAR from the pinned source and copy its licence notices."""
    check(digest(original) == PIN['inputSha256'], 'ZstdNet source JAR mismatch')
    check(args.java_home and args.codec_sdk.is_dir(), 'need --codec-sdk and --java-home')
    stage = root / 'codec-build'
    subprocess.run([sys.executable, '-B', MODULE / 'build.py', '--input-jar', original,
                    '--java-home', args.java_home, '--dependencies', args.codec_sdk, '--output', stage], check=True)
    helper = historical_helper(stage, args.java_home, args.codec_sdk)
    output = stage / ARTIFACT
    with zipfile.ZipFile(original) as base, zipfile.ZipFile(stage / 'source-tool-output.jar') as changed:
        check(len(set(base.namelist())) == len(base.namelist()) and HELPER not in base.namelist(),
              'unexpected base archive entries')
        with zipfile.ZipFile(output, 'x') as dst:
            for item in base.infolist():
                dst.writestr(copy.copy(item), changed.read(item.filename), compresslevel=6)
            # Fixed timestamp and creator system keep the appended archive entries deterministic.
            for name, data in [(HELPER, helper), ('LOCAL-COMPATIBILITY-NOTICE.txt', NOTICE)]:
                item = zipfile.ZipInfo(name, (2026, 11, 1, 2, 0, 8))
                item.create_system = 0
                dst.writestr(item, data)
    check(digest(output) == PIN['historicalProductionSha256'], 'wrong historical ZstdNet archive')
    for side in ('client', 'server'):
        parent = root / side / 'notices' / MODULE.name
        parent.mkdir(parents=True)
        for name in ('LICENSE.txt', 'THIRD_PARTY_NOTICES.md', 'src/main/resources/LICENSES/ZstdNet-MIT.txt'):
            shutil.copyfile(MODULE / name, parent / Path(name).name)
    return output


COMMON = MODULE.parents[1] / 'common-compat'
E31 = 'motiquies-compat-e31-0.0.1.jar'


def e31_descriptor(data):
    """Update the E31 mod metadata version range to the RC3 NeoForge target."""
    # This field changed in the pack after the source snapshot. Keep the public build intact.
    old = b'versionRange="[21.1.241]"'
    check(data.count(old) == 1, 'unknown E31 descriptor')
    return data.replace(old, b'versionRange="[21.1.248]"')


def build_e31(args, root, files, server, available):
    """E31 uses the historical ZstdNet JAR as a compile-time identity guard."""
    spec = json.loads((COMMON / 'module.json').read_bytes())
    deps = json.loads((COMMON / 'dependencies.lock.json').read_bytes())['classpath']
    check(files['overrides/mods/' + E31][0] == server[E31], 'unexpected E31 targets')
    work = root / 'e31-build'
    cp = work / 'sdk'
    cp.mkdir(parents=True)
    for row in deps:
        name, key = row['fileName'], row['sha256']
        check(Path(name).name == name and name.endswith('.jar') and not any(c in name for c in '\\:\0'),
              'unsafe compile dependency')
        if name == ARTIFACT:
            check(key == PIN['historicalProductionSha256'], 'wrong ZstdNet guard')
        path = available.get(key)
        if path is None:
            path = next((base / name for base in (args.sdk, args.codec_sdk) if (base / name).is_file()), None)
        if not path:
            print('missing E31 input', name)
            return None
        check(digest(path) == key, 'unexpected E31 input')
        shutil.copyfile(path, cp / name)
    stage = work / 'public'
    subprocess.run([sys.executable, '-B', COMMON / 'build.py', '--jdk', args.java_home,
                    '--sdk', cp, '--output', stage], check=True)
    target = work / E31
    with zipfile.ZipFile(stage / spec['artifact']) as built, zipfile.ZipFile(target, 'x') as jar:
        for name in sorted(spec['classes'], key=str.lower) + spec['resources']:
            data = built.read(name)
            if name == 'META-INF/neoforge.mods.toml':
                data = e31_descriptor(data)
            info = zipfile.ZipInfo(name, (2026, 11, 15, 0, 0, 0))
            info.create_system = 0
            jar.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
    check(digest(target) == server[E31], 'wrong historical E31 archive')
    for side in ('client', 'server'):
        dest = root / side / 'notices' / 'common-compat'
        dest.mkdir(parents=True)
        shutil.copyfile(COMMON / 'LICENSE.txt', dest / 'LICENSE.txt')
    return target
