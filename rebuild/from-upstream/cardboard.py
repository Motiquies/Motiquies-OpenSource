"""Recover the registered legacy block using a local, unmodified Fluid Logistics 1.2.0 JAR."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import zipfile

from reproduce import COMPONENTS, ROOT, check, digest

MODULE = COMPONENTS / 'fluid-cardboard'
SPEC = json.loads((MODULE / 'dependencies.lock.json').read_bytes())
OLD = '6c6a6081e5feda8aa2cdd380dfd8a56354317aca7c9d37f740ff92da06deeae6'
ID = 'waterproof_cardboard_block'
KEY = 'block.fluidlogistics.' + ID
BLOCK = 'fluidlogistics:' + ID
AXES = 'data/minecraft/tags/block/mineable/axe.json'
LANG = ['assets/fluidlogistics/lang/' + code + '.json' for code in ('en_us', 'zh_cn')]


def legacy_block(old):
    """Extract the legacy block assets and translations from verified Fluid Logistics 1.2.0."""
    check(digest(old) == OLD, 'need original Fluid Logistics 1.2.0 (8379522)')
    data = {}
    with zipfile.ZipFile(old) as archive:
        check(len(set(archive.namelist())) == len(archive.namelist()), 'duplicate original resource')
        for entry in archive.infolist():
            name = entry.filename
            if entry.is_dir():
                continue
            if name in LANG:
                value = json.loads(archive.read(entry))[KEY]
                check(isinstance(value, str) and value, 'invalid original translation')
                data[name] = (json.dumps({KEY: value}, ensure_ascii=False) + '\n').encode()
            elif ID in name and name.startswith(('assets/fluidlogistics/', 'data/fluidlogistics/')):
                data[name] = archive.read(entry)
        check(BLOCK in json.loads(archive.read(AXES))['values'], 'missing old axe tag')
        check(len(data) == 12 and all(name in data for name in LANG), 'wrong legacy block set')
        data[AXES] = json.dumps(dict(replace=False, values=[BLOCK])).encode()
    return data


def rebuild(args, root, files, server, original):
    """Recompile the compatibility module, repackage the legacy block JAR, and copy notices."""
    check(args.sdk, '--legacy-fluid requires --sdk')
    name = SPEC['file']
    check(files['overrides/mods/' + name][0] == SPEC['sha256'] == server[name],
          'wrong cardboard targets')
    contents = legacy_block(original)
    work = root / 'cardboard-build'
    command = [sys.executable, '-B', ROOT / 'tools/rebuild_rc3.py', MODULE.name, '--sdk', args.sdk,
               '--output', work]
    if args.java_home:
        command += ['--java-home', args.java_home]
    subprocess.run(command, check=True)
    for key, expected in SPEC['classes'].items():
        compiled = (work / 'classes' / key).read_bytes()
        check(digest(compiled) == expected, 'changed cardboard class')
        contents[key] = compiled
    descriptor = 'META-INF/neoforge.mods.toml'
    source = (MODULE / 'resources' / descriptor).read_bytes()
    check(source.count(b'license="MIT"') == 1, 'unknown cardboard descriptor')
    contents[descriptor] = source.replace(
        b'license="MIT"',
        b'license="Local compatibility trial. Legacy assets remain under their original licenses."')
    output = work / name
    with zipfile.ZipFile(output, 'x') as archive:
        # Deterministic entries: zero timestamp and Unix-neutral creator system.
        for key, content in contents.items():
            entry = zipfile.ZipInfo(key)
            entry.create_system = 0
            archive.writestr(entry, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
    check(digest(output) == SPEC['sha256'], 'cardboard comparison failed')
    for side in ('client', 'server'):
        notices = root / side / 'notices' / MODULE.name
        notices.mkdir(parents=True)
        for filename in ('LICENSE', 'README.md'):
            shutil.copyfile(MODULE / filename, notices / filename)
    return output
