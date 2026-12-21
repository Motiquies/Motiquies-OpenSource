"""Build the isolated performance UI without any Motiquies binary or game profile."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import sys
import zipfile

HERE = Path(__file__).resolve().parent
# This candidate is nested two levels deeper than modules/rc4/performance, so
# the repository root is parents[3] (candidate -> mobile-lite -> neoforge-1.21.1 -> modules -> root).
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / 'tools'))
from rebuild_rc3 import compile_module, digest, output, verify_inputs


def read(path):
    """Load a JSON document from a lock file."""
    return json.loads(path.read_bytes())


def require(ok, description):
    """Raise ValueError with description when the check fails."""
    if not ok:
        raise ValueError(description)


def run(args):
    """Verify pinned inputs, compile the menu and module sources, run tests, and check the archive digest."""
    dst = output(args.output)
    old = ROOT / 'modules/rc3'
    cfg = read(HERE / 'dependencies.lock.json')
    src = read(ROOT / 'rebuild/from-upstream/inputs.json')
    deps = {r['fileID']: r['sha256'] for r in src['dependencies']}
    menu = read(old / 'menus/dependencies.lock.json')
    base = read(old / 'mobile-lite/dependencies.lock.json')['classpath']
    dh = next(i for i in base if i['file'].startswith('DistantHorizons-'))
    # Check each external mod input against the reviewed hash locks before compiling.
    require(digest(args.dh) == dh['sha256'], 'DH input differs')
    require(digest(args.iris) == deps[cfg['irisFileID']], 'Iris input differs')
    so = cfg['sodium']
    require(digest(args.sodium) == deps[so['fileID']], 'Sodium input differs')
    # Extract the nested Sodium API jar and verify its own digest before use.
    with zipfile.ZipFile(args.sodium) as z:
        api = z.read(so['member'])
    require(hashlib.sha256(api).hexdigest() == so['sha256'], 'nested Sodium API differs')
    (dst / 'sodium-api.jar').write_bytes(api)
    sdk = args.sdk.resolve()
    home = args.java_home.resolve()
    # Reuse the locked menus build, then compile module sources and tests against the verified classpath.
    compile_module('menus', old / 'menus', menu, verify_inputs(sdk, menu['classpath']), home, dst / 'menu')
    cp = verify_inputs(sdk, base[:-3]) + [
        args.dh.resolve(), args.iris.resolve(), dst / 'sodium-api.jar', dst / 'menu/classes']
    java, javac = [home / 'bin' / (p + ('.exe' if os.name == 'nt' else '')) for p in ['java','javac']]
    classes = dst / 'classes'
    for folder in ('src', 'test'):
        subprocess.run([javac, '-J-Xmx320m', '-proc:none', '--release', '21', '-encoding', 'UTF-8',
                        '-cp', os.pathsep.join(map(str, cp if folder == 'src' else [classes])),
                        '-d', classes if folder == 'src' else dst / 'tests',
                        *sorted((HERE / folder).glob('*.java'))], check=True)
    # Compare every compiled class byte-for-byte with the lock before testing.
    got = {f.relative_to(classes).as_posix(): digest(f) for f in classes.rglob('*.class')}
    require(got == cfg['classes'], 'compiled classes differ: ' + str(sorted(
        k for k in got.keys() | cfg['classes'].keys() if got.get(k) != cfg['classes'].get(k))))
    subprocess.run([java, '-ea', '-Xmx128m', '-cp', os.pathsep.join(map(str, [classes, dst / 'tests'])),
                    'org.motiquies.mobilelite.LiteTest'], cwd=dst, check=True)
    parts = {'META-INF/LICENSE-Motiquies.txt': (HERE / 'LICENSE').read_bytes()}
    for root in [classes, HERE / 'resources']:
        for f in root.rglob('*'):
            if f.is_file():
                key = f.relative_to(root).as_posix()
                # Reject duplicate resource paths and entries outside their source tree.
                require(key not in parts and f.resolve().is_relative_to(root), 'invalid resource')
                parts[key] = f.read_bytes()
    target = dst / 'motiquies-mobile-lite-0.3.7-lab.jar'
    with zipfile.ZipFile(target, 'x') as z:
        for k in sorted(parts):
            # Fixed timestamps and DOS-compatible system metadata keep the archive deterministic.
            entry = zipfile.ZipInfo(k, (2026, 12, 16, 0, 0, 0))
            entry.create_system = 0
            z.writestr(entry, parts[k])
    print(target.name, digest(target))
    require(digest(target) == cfg['sha256'], 'final archive differs')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('sdk', 'dh', 'sodium', 'iris', 'java-home', 'output'):
        p.add_argument('--' + name, required=True, type=Path)
    run(p.parse_args())
