"""Build against an existing NeoForge 1.21.1 server SDK kept outside the repo."""

import argparse
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parent


def build(sdk, javac, output):
    """Compile against the pinned server SDK with extracted MixinExtras and write a deterministic JAR."""
    libraries = sorted((sdk / 'libraries').rglob('*.jar'))
    patched = sdk / 'libraries/net/neoforged/neoforge/21.1.248/neoforge-21.1.248-server.jar'
    dependencies = [sdk / 'mods' / name for name in ('synaxis-1.2.1.jar', 'create-1.21.1-6.0.10.jar', 'sable-neoforge-1.21.1-1.2.2.1.jar')]
    if not patched.is_file() or not all(path.is_file() for path in dependencies):
        raise ValueError('Provide a server SDK containing NeoForge libraries and the specified Synaxis, Create, and Sable JARs')
    with TemporaryDirectory(prefix='motiquies-synaxis-build-') as work:
        temporary = Path(work)
        classes = temporary / 'classes'
        classes.mkdir()
        # Extract nested jarjar mods and MixinExtras because javac cannot load them from nested jars.
        for path in dependencies[1:]:
            with ZipFile(path) as dependency:
                for name in dependency.namelist():
                    if name.startswith('META-INF/jarjar/') and name.endswith('.jar'):
                        (temporary / Path(name).name).write_bytes(dependency.read(name))
        with ZipFile(patched.with_name('neoforge-21.1.248-universal.jar')) as neoforge:
            mixin_extras, = (name for name in neoforge.namelist() if name.startswith('META-INF/jarjar/mixinextras-') and name.endswith('.jar'))
            (temporary / Path(mixin_extras).name).write_bytes(neoforge.read(mixin_extras))
        classpath = os.pathsep.join(path.as_posix() for path in (patched, *libraries, *dependencies, *sorted(temporary.glob('*.jar'))))
        argfile = temporary / 'compile.args'
        argfile.write_text('\n'.join(('-proc:none', '-encoding', 'UTF-8', '--release', '21', '-classpath', f'"{classpath}"',
                                       '-d', f'"{classes.as_posix()}"', *(f'"{p.as_posix()}"' for p in sorted((ROOT / 'src').glob('*.java'))))), encoding='utf-8')
        subprocess.run([str(javac), '@' + str(argfile)], check=True)
        output.parent.mkdir(parents=True, exist_ok=True)
        # Fixed 1980 timestamps keep the packaged archive reproducible.
        with ZipFile(output, 'w') as jar:
            license_entry = ZipInfo('LICENSE', date_time=(1980, 1, 1, 0, 0, 0))
            jar.writestr(license_entry, (ROOT / 'LICENSE').read_bytes(), compress_type=ZIP_DEFLATED)
            for tree in (classes, ROOT / 'resources'):
                for path in sorted(tree.rglob('*')):
                    if path.is_file():
                        info = ZipInfo(path.relative_to(tree).as_posix(), date_time=(1980, 1, 1, 0, 0, 0))
                        jar.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk', required=True, type=Path)
    parser.add_argument('--javac', type=Path, default=Path('javac'))
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    build(args.sdk.resolve(), args.javac, args.output.resolve())
