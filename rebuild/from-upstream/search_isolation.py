"""Reconstruct the historical client-only search bridge from the seven public Java sources."""
import json
import os
from pathlib import Path
import subprocess
import sys
import zipfile

from reproduce import ROOT, check, digest

sys.path.insert(0, str(ROOT / 'tools'))
from rebuild_rc3 import verify_inputs

PROJECT = ROOT / 'modules/tom-jei-isolation'
JAR = 'motiquies-tom-jei-isolation-1.0.3-production.jar'
ORDER = ('mixin/TomJeiRuntimeAccess', 'mixin/TomJeiRuntimeLifecycleMixin',
         'mixin/TomJeiSearchHandlerMixin', 'mixin/TomTerminalSearchMixin',
         'TomJeiFocusKey', 'TomJeiIsolationMod', 'TomSearchFocusGuard')


def inputs(files):
    """Return the pinned javac version and API records after validating the Tom runtime target."""
    manifest = json.loads((PROJECT / 'dependencies.lock.json').read_bytes())
    target, *api = manifest['classpath']
    # Tom is a string-valued mixin target, never a Java import. Verify its exact
    # identity against the client lock. The actual mod stays a separate required output.
    check(target['fileName'] == 'toms_storage-neoforge-1.21.1-2.4.1-perf5.2.jar' and
          files['overrides/mods/' + target['fileName']][0] == target['sha256'], 'wrong Tom target')
    return manifest['javacVersion'], [dict(file=i['fileName'], sha256=i['sha256']) for i in api]


def rebuild(args, root, files):
    """Compile and package the client search bridge, verifying its digest, or return None without SDK inputs."""
    version, records = inputs(files)
    sdk = args.sdk.resolve()
    if not all((sdk / item['file']).is_file() for item in records):
        return None
    libs = verify_inputs(sdk, records)
    compiler = (args.java_home.resolve() / 'bin' / ('javac.exe' if os.name == 'nt' else 'javac')
                if args.java_home else 'javac')
    check(subprocess.check_output([compiler, '-version'], text=True).strip() == version,
          'unexpected isolation compiler')
    src = PROJECT / 'src/main'
    work = root / 'search-isolation'
    work.mkdir()
    classes = work / 'classes'
    subprocess.run([compiler, '-J-Xmx320m', '-encoding', 'UTF-8', '--release', '21', '-proc:none',
                    '-classpath', os.pathsep.join(map(str, libs)), '-d', classes,
                    *sorted((src / 'java').rglob('*.java'))], check=True)
    entries = {'META-INF/MANIFEST.MF': b'Manifest-Version: 1.0\r\n\r\n'}
    paths = ['org/motiquies/tomjei/' + name + '.class' for name in ORDER]
    check(set(paths) == {p.relative_to(classes).as_posix() for p in classes.rglob('*.class')},
          'unexpected search classes')
    entries.update((key, (classes / key).read_bytes()) for key in paths)
    for name in ('META-INF/neoforge.mods.toml', 'motiquies_tom_jei_isolation.mixins.json'):
        data = (src / 'resources' / name).read_bytes()
        if name.endswith('.toml'):
            data = data.replace(b'license = "MIT"', b'license = "All Rights Reserved"', 1)
        entries[name] = data
    jar = work / JAR
    with zipfile.ZipFile(jar, 'x') as archive:
        for i, (name, data) in enumerate(entries.items()):
            entry = zipfile.ZipInfo(name, (2026, 11, 16, 0, 0, 0))
            entry.create_system = 0
            archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED if i else zipfile.ZIP_STORED,
                             compresslevel=6)
    check(digest(jar) == files['overrides/mods/' + JAR][0], 'search archive mismatch')
    (work / 'LICENSE.txt').write_bytes((PROJECT / 'LICENSE.txt').read_bytes())
    return jar
