"""Recompile the B10 compatibility layer for the verified client archive, preserving separate notices."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import shutil
import subprocess
import sys
import zipfile

from reproduce import ROOT, check, digest

PROJECT = ROOT / 'modules/dh-iris-pass-compat'
DEPS = json.loads((PROJECT / 'dependencies.lock.json').read_bytes())
ARTIFACT = 'motiquies-shader-compat-b10-0.0.1.jar'
PREFIX = 'org/motiquies/shadercompat/'
LICENSE = 'LICENSE-Motiquies.txt'
META = 'META-INF/neoforge.mods.toml'
MIXINS = 'motiquies-shader-compat.mixins.json'
ORDER = [PREFIX + 'mixin/DhPassSelectionMixin.class', PREFIX + 'MotiquiesShaderCompat.class',
         LICENSE, META, MIXINS]


def restore(member, raw):
    """Restore historical B10 metadata version range and license text for one archive member."""
    if member == META:
        old = b'versionRange="[21.1.241]"'
        check(raw.count(old) == 1, 'incorrect B10 metadata')
        return raw.replace(old, b'versionRange="[21.1.248]"')
    if member == LICENSE:
        historical, marker, _ = raw.partition(b'\n\nPublic first-party scope clarification')
        check(marker and digest(historical) == 'f1a20d2dcf0e2467553199176d513f450d99c0c539eff067816e5577fbd5c084',
              'incorrect original B10 license')
        return historical
    return raw


def repackage(candidate, target, expected):
    """Repackage the B10 candidate in fixed member order with deterministic timestamps and verify it."""
    with zipfile.ZipFile(candidate) as archive:
        check(sorted(archive.namelist()) == sorted(ORDER), 'unexpected B10 files')
        with zipfile.ZipFile(target, 'x') as out:
            for member in ORDER:
                entry = zipfile.ZipInfo(member, (2026, 11, 15, 0, 0, 0))
                entry.create_system = 0
                out.writestr(entry, restore(member, archive.read(member)),
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
    check(digest(target) == expected, 'B10 client JAR differs')


def build(args, root, files, available, historical):
    """Stage verified B10 dependencies, build the module, emit notices, and return the repackaged JAR."""
    check(args.java_home and args.pass_sdk.is_dir(), '--pass-sdk needs the library tree and --java-home')
    work = root / 'dh-pass-build'
    with TemporaryDirectory(prefix='dh-pass-') as temp:
        sdk = Path(temp)
        for item in DEPS['classpath']:
            member = item['path']
            dst = sdk / member
            check(dst.resolve().is_relative_to(sdk.resolve()), 'B10 dependency escapes staging directory')
            dst.parent.mkdir(parents=True, exist_ok=True)
            if member in (DEPS['targets']['iris'], DEPS['targets']['dh']):
                client = 'overrides/mods/' + dst.name
                check(files[client][0] == item['sha256'], 'incorrect client reference for B10')
                if member == DEPS['targets']['iris']:
                    check(client in historical, 'B10 needs the 0.0.8 aviation archive')
                    dst.write_bytes(historical[client])
                else:
                    check(item['sha256'] in available, 'B10 needs the pinned DH original')
                    shutil.copyfile(available[item['sha256']], dst)
            else:
                src = args.pass_sdk / member
                check(src.resolve().is_relative_to(args.pass_sdk.resolve()), 'library outside B10 SDK')
                shutil.copyfile(src, dst)
            check(digest(dst) == item['sha256'], 'incorrect B10 dependency: ' + member)
        subprocess.run([sys.executable, '-B', PROJECT / 'build.py', '--sdk-root', sdk,
                        '--java-home', args.java_home, '--output', work], check=True)
    target = root / ARTIFACT
    notice = root / 'client/notices/dh-iris-pass-compat'
    notice.mkdir(parents=True)
    shutil.copyfile(PROJECT / LICENSE, notice / LICENSE)
    repackage(work / ARTIFACT, target, files['overrides/mods/' + ARTIFACT][0])
    return target
