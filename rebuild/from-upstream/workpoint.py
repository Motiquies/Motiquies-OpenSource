"""Local reproduction of the shared 1.1.0 restaurant compatibility addon, not the restaurant itself."""
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import zipfile

from reproduce import ROOT, check, digest

BASE = ROOT / 'modules/restaurant-workpoint'
SPEC = json.loads((BASE / 'rc3/dependencies.lock.json').read_bytes())
META = 'META-INF/neoforge.mods.toml'
CONFIG = 'motiquies_restaurant_workpoint.mixins.json'
PREFIX = 'org/motiquies/restaurantworkpoint/'
STOCK = PREFIX + 'mixin/StockpotWorkpointMixin.class'
POT = PREFIX + 'mixin/PotWorkpointMixin.class'
ENTRY = PREFIX + 'RestaurantWorkpointMod.class'


def checked(root, name, sha):
    """Validate a safe relative path under root and verify its SHA-256 digest."""
    rel = PurePosixPath(name)
    check(rel.parts and rel.as_posix() == name and not rel.is_absolute() and '..' not in rel.parts
          and not any(c in name for c in '\\:\0'), 'invalid workpoint path')
    path = root / name
    check(path.resolve().is_relative_to(root.resolve()) and digest(path) == sha,
          'workpoint input changed: ' + name)
    return path


def resources():
    """Return patched mod metadata and mixin config for the workpoint addon."""
    source = BASE / 'src/main/resources'
    text = (source / META).read_text(encoding='utf8')
    # Restore the historical manifest only. BSD-3-Clause and attribution must stay beside the result.
    for old, new in [
        ('license="BSD-3-Clause"', 'license="All Rights Reserved"'),
        ('version="1.0.0"', 'version="1.1.0"'),
        ('versionRange="[21.1.241]"', 'versionRange="[21.1.248]"'),
        ('Keep native stockpot selection eligible for an available native cook chair.',
         'Keep restaurant workpoints eligible for native cook chairs and require heat for the stir-fry pot.'),
    ]:
        check(text.count(old) == 1, 'unexpected workpoint metadata')
        text = text.replace(old, new)
    config = json.loads((source / CONFIG).read_bytes())
    check(config['mixins'] == ['StockpotWorkpointMixin'], 'unexpected workpoint mixins')
    config['mixins'].append('PotWorkpointMixin')
    return {META: text.replace('\n', '\r\n').encode(), CONFIG: (json.dumps(config, indent=2) + '\n').encode()}


def package(path, classes):
    """Pack verified classes and resources in historical order with fixed timestamps and check the digest."""
    check({p.relative_to(classes).as_posix() for p in classes.rglob('*.class')}
          == SPEC['classes'].keys() == {STOCK, POT, ENTRY}, 'unexpected workpoint classes')
    entries = {k: checked(classes, k, sha).read_bytes() for k, sha in SPEC['classes'].items()}
    entries.update(resources())
    with zipfile.ZipFile(path, 'x') as output:
        for member in [STOCK, ENTRY, META, CONFIG, POT]:
            info = zipfile.ZipInfo(member, (2026, 11, 29, 21, 39, 38))
            info.create_system = 0
            info.external_attr = 0x81B60000 if member == POT else 0x01800000
            output.writestr(info, entries[member], compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
    check(digest(path) == SPEC['sha256'], 'incorrect workpoint JAR')


def build(args, root, files, server, available):
    """Compile the workpoint addon against locked dependencies, package it, copy notices, or return None."""
    name = SPEC['artifact']
    check(PurePosixPath(name).name == name and name.endswith('.jar') and not any(c in name for c in '\\:\0')
          and files['overrides/mods/' + name][0] == server[name] == SPEC['sha256'],
          'inconsistent workpoint target')
    locked = SPEC['classpath']
    if not (args.sdk and args.java_home and all(item['sha256'] in available for item in locked[-2:])):
        return None
    paths = [checked(args.sdk, item['fileName'], item['sha256']) for item in locked[:-2]]
    for item in locked[-2:]:
        path = available[item['sha256']]
        check(digest(path) == item['sha256'], 'changed restaurant or maid mod')
        paths.append(path)
    check(all(os.pathsep not in str(p) for p in paths), 'ambiguous workpoint classpath')
    sources = [checked(BASE, key, sha) for key, sha in SPEC['sourceFiles'].items()]
    javac = args.java_home.resolve() / 'bin' / ('javac.exe' if os.name == 'nt' else 'javac')
    check(subprocess.check_output([javac, '-version'], stderr=subprocess.STDOUT).strip().decode()
          == SPEC['javacVersion'], 'unexpected workpoint compiler')
    work = root / 'workpoint-build'
    work.mkdir()
    classes = work / 'classes'
    subprocess.run([javac, '--release', '21', '-proc:none', '-encoding', 'UTF-8',
                    '-cp', os.pathsep.join(map(str, paths)), '-d', classes,
                    *(p for p in sources if p.suffix == '.java')], check=True)
    for path, item in zip(paths, locked, strict=True):
        check(digest(path) == item['sha256'], 'workpoint dependency changed during build')
    result = work / name
    package(result, classes)
    for side in ('client', 'server'):
        notices = root / side / 'notices/restaurant-workpoint'
        notices.mkdir(parents=True)
        for notice in ('LICENSE.txt', 'THIRD-PARTY-NOTICES.txt', 'rc3/README.md'):
            shutil.copyfile(BASE / notice, notices / Path(notice).name)
    return result
