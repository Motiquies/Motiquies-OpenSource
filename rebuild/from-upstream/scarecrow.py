"""Historical scarecrow guard via the class literal exported by upstream Cookery.

Only the guard is produced. The runtime Cookery migration remains a separate
requirement, including its own locked hash on both sides.
"""
import json
from pathlib import Path
import os
import subprocess
import zipfile

from guards import layout, target, normalized, pack, deflate, MANIFEST
from reproduce import check, digest, ROOT

SLUG = 'kaleidoscope-cookery-scarecrow-compat'
MODULE = ROOT / 'modules/server-guards' / SLUG
API = 'com/github/ysbbbbbb/kaleidoscopecookery/entity/ScarecrowEntity.class'
UPSTREAM = 'ff86a0651cad2061b2580ae978d18ad2900d5373c75d0318e00ac6dac98b6465'


def inputs(client, server, dependencies):
    """Validate the Cookery API and runtime pins and return the required javac version and libraries."""
    pinned, = [d for d in dependencies if d['projectID'] == 1309203 and d['fileID'] == 8945532]
    check(pinned['sha256'] == UPSTREAM, 'unexpected Cookery API')
    lock = json.loads((MODULE / 'dependencies.lock.json').read_bytes())
    *libs, runtime = lock['classpath']
    name = runtime['fileName']
    check(name == 'kaleidoscopecookery-1.4.1.7-migration.3-neoforge+mc1.21.1.jar' and
          runtime['sha256'] == server[name] == client['overrides/mods/' + name][0],
          'incorrect Cookery runtime target')
    return lock['javacVersion'], libs


def build(args, root, files, sources, available):
    """Compile, pack, and verify the scarecrow guard, copy notices, and return its path or None."""
    if UPSTREAM not in available:
        return None
    api = available[UPSTREAM]
    check(digest(api) == UPSTREAM, 'Cookery input changed')
    with zipfile.ZipFile(api) as upstream:
        check(upstream.namelist().count(API) == 1, 'unexpected scarecrow API')
    server = sources['server']
    version, libs = inputs(files, server, sources['dependencies'])
    spec = json.loads((MODULE / 'module.json').read_bytes())
    provenance = json.loads((MODULE / 'PROVENANCE.json').read_bytes())
    name, expected = target(spec, provenance, files, server)
    check(not provenance['excludedAssets'], 'additional asset audit required')
    for row in provenance['exportedSources']:
        check(digest(MODULE / row['path']) == row['sha256'], 'source changed')
    cp = []
    for row in libs:
        filename = row['fileName']
        check(Path(filename).name == filename and not set(':/\\') & set(filename), 'bad library name')
        for directory in [args.sdk.resolve(), args.guard_sdk.resolve()]:
            path = directory / filename
            if path.exists():
                check(path.resolve().parent == directory and digest(path) == row['sha256'], 'wrong ' + filename)
                cp.append(path)
                break
        else:
            raise ValueError('missing ' + filename)
    work = root / 'guard-builds'
    classes = work / SLUG / 'classes'
    classes.mkdir(parents=True)
    java, javac = [args.java_home.resolve() / 'bin' / (v + ('.exe' if os.name == 'nt' else ''))
                   for v in ('java', 'javac')]
    check(subprocess.check_output([javac, '-version'], text=True).strip() == version, 'wrong compiler')
    subprocess.run([javac, '-J-Xmx256m', '-g', '-encoding', 'UTF-8', '--release', '21', '-proc:none',
                    '-classpath', os.pathsep.join(map(str, [*cp, api])), '-d', classes,
                    *[MODULE / s for s in spec['sources']]], check=True)
    check({f.relative_to(classes).as_posix() for f in classes.rglob('*.class')} == set(spec['classes']),
          'unexpected scarecrow class output')
    names = layout(spec)
    parts = []
    for key in names:
        if key.endswith('/'):
            data = b''
        elif key == MANIFEST:
            data = b'Manifest-Version: 1.0\r\n\r\n'
        elif key in spec['classes']:
            data = (classes / key).read_bytes()
        else:
            data = normalized(key, (MODULE / 'src/main/resources' / key).read_bytes())
        parts.append(data)
    result = pack(names, parts, deflate(java, work, parts))
    check(digest(result) == expected, 'historical scarecrow digest mismatch')
    for notice in spec['packageNotices']:
        for side in ('client', 'server'):
            path = root / side / 'notices' / SLUG / notice
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes((MODULE / notice).read_bytes())
    dest = classes.parent / name
    dest.write_bytes(result)
    return dest
