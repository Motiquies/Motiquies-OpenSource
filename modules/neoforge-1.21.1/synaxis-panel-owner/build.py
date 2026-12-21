"""Compile the panel-owner module with an operator-provided 1.21.1 server SDK."""

import argparse
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile


MODULE = Path(__file__).resolve().parent


def build(sdk, javac, output):
    """Compile against the pinned server SDK, extracting jarjar dependencies, and package the module."""
    mods = sdk / 'mods'
    libraries = sdk / 'libraries'
    dependencies = [mods / name for name in (
        'synaxis-1.2.1.jar', 'sable-neoforge-1.21.1-1.2.2.1.jar', 'create-1.21.1-6.0.10.jar',
    )]
    if not libraries.is_dir() or not all(path.is_file() for path in dependencies):
        raise ValueError('Use the NeoForge 21.1.248 server SDK and pinned Synaxis, Sable, and Create versions')
    with TemporaryDirectory(prefix='motiquies-panel-owner-') as directory:
        temporary = Path(directory)
        classes = temporary / 'classes'
        classes.mkdir()
        # Extract nested jarjar libraries so their classes are available on javac's classpath.
        for dependency in dependencies[1:]:
            with ZipFile(dependency) as archive:
                for name in archive.namelist():
                    if name.startswith('META-INF/jarjar/') and name.endswith('.jar'):
                        (temporary / Path(name).name).write_bytes(archive.read(name))
        inputs = (*libraries.rglob('*.jar'), *mods.glob('*.jar'), *temporary.glob('*.jar'))
        classpath = os.pathsep.join(path.as_posix() for path in inputs)
        arguments = [
            '-proc:none', '--release', '21', '-classpath', f'"{classpath}"', '-d', f'"{classes.as_posix()}"',
            *(f'"{source.as_posix()}"' for source in sorted((MODULE / 'src').glob('*.java'))),
        ]
        argfile = temporary / 'compile.args'
        argfile.write_text('\n'.join(arguments) + '\n', encoding='utf-8')
        subprocess.run([str(javac), '-J-Xmx256m', '@' + str(argfile)], check=True)
        output.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(output, 'w', ZIP_DEFLATED) as archive:
            for tree in (classes, MODULE / 'resources'):
                for path in sorted(tree.rglob('*')):
                    if path.is_file():
                        archive.write(path, path.relative_to(tree).as_posix())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk', type=Path, required=True)
    parser.add_argument('--javac', type=Path, default=Path('javac'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    build(args.sdk.resolve(), args.javac, args.output.resolve())
