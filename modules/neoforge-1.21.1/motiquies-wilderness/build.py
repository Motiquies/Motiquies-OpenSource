"""Build the isolated 1.21.1 Wilderness JAR from an operator-provided offline SDK."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parent
SDK_JARS = ('neoforge-21.1.248-server.jar', 'neoforge-21.1.248-universal.jar',
            'server-1.21.1-20240808.144430-srg.jar')


def classpath(server_sdk, client_sdk, terra_blender, content_backport, staging):
    """Resolve pinned server/client SDK jars and stage MixinExtras for compilation."""
    libraries = sorted(server_sdk.rglob('*.jar'))
    patched = []
    for name in SDK_JARS:
        matches = [jar for jar in libraries if jar.name == name]
        if len(matches) != 1:
            raise ValueError(f'Expected one server SDK file {name}, found {len(matches)}')
        patched.extend(matches)
    client = (client_sdk / 'net/neoforged/neoforge/21.1.248/neoforge-21.1.248-client.jar',
              client_sdk / 'net/minecraft/client/1.21.1-20240808.144430/client-1.21.1-20240808.144430-srg.jar')
    for file in (*client, terra_blender, content_backport):
        if not file.is_file():
            raise FileNotFoundError(file)
    # Use the loader's compile dependency. It is kept out of the finished JAR.
    mixin_extras = staging / 'mixinextras-neoforge-0.5.3.jar'
    with ZipFile(patched[1]) as universal:
        mixin_extras.write_bytes(universal.read(f'META-INF/jarjar/{mixin_extras.name}'))
    return [*patched, mixin_extras, terra_blender, *client, content_backport,
            *(jar for jar in libraries if jar not in patched)]


def compile_java(sources, classes, libraries, javac, staging):
    """Compile all Java sources through a quoted argfile against the resolved classpath."""
    classes.mkdir()
    args = ['--release', '21', '-proc:none', '-encoding', 'UTF-8', '-classpath',
            os.pathsep.join(path.as_posix() for path in libraries), '-d', classes.as_posix()]
    args.extend(path.as_posix() for path in sorted(sources.rglob('*.java')))
    argfile = staging / 'javac.args'
    argfile.write_text('\n'.join(f'"{arg}"' for arg in args), encoding='utf-8')
    subprocess.run([javac, '-J-Duser.language=en', '-J-Dfile.encoding=UTF-8', f'@{argfile}'], check=True)


def generate(staging):
    """Run each generator script in staging so generated assets stay out of the source tree."""
    tools = staging / 'tools'
    tools.mkdir()
    for generator in sorted((ROOT / 'tools').glob('generate_*.py')):
        copy = tools / generator.name
        shutil.copyfile(generator, copy)
        subprocess.run([sys.executable, '-B', str(copy)], check=True)
    return sorted((staging / 'src/generated').glob('*/'))


def package(roots, destination):
    """Merge resources, combine language fragments, and write a deterministic release JAR."""
    entries = {}
    language = {}
    for source in roots:
        for path in sorted(path for path in source.rglob('*') if path.is_file()):
            name = path.relative_to(source).as_posix()
            # Language fragments from multiple generators are merged key-by-key.
            if name.startswith('assets/motiquies_wilderness/lang/') and name.endswith('.json'):
                target = language.setdefault(name, {})
                fragment = json.loads(path.read_text(encoding='utf-8'))
                if target.keys() & fragment.keys():
                    raise ValueError(f'Duplicate translated keys in {path}')
                target.update(fragment)
                continue
            if name in entries:
                raise ValueError(f'Duplicate resource {name}: {path}')
            entries[name] = path.read_bytes()
    for name, strings in language.items():
        entries[name] = (json.dumps(strings, ensure_ascii=False, indent=2, sort_keys=True) + '\n').encode('utf-8')
    entries['META-INF/MANIFEST.MF'] = b'Manifest-Version: 1.0\r\n\r\n'
    with ZipFile(destination, 'w') as archive:
        for name, content in sorted(entries.items()):
            # Fixed timestamp and maximum deflate level keep the archive deterministic.
            info = ZipInfo(name, (2026, 12, 9, 0, 0, 0))
            archive.writestr(info, content, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(destination) as archive:
        if archive.testzip() is not None:
            raise ValueError('The built archive failed the CRC check')
    return len(entries)


def main():
    """Generate sources, compile, and package the Wilderness JAR at an output outside the repository."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--server-sdk', type=Path, required=True)
    parser.add_argument('--client-sdk', type=Path, required=True)
    parser.add_argument('--terra-blender', type=Path, required=True)
    parser.add_argument('--content-backport', type=Path, required=True)
    parser.add_argument('--javac', default='javac')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    output = args.out.resolve()
    repo = next((parent for parent in ROOT.parents if (parent / '.git').exists()), ROOT)
    # Outputs must stay outside the repository and use a .jar suffix.
    if output.suffix != '.jar' or output.is_relative_to(repo):
        parser.error('--out must name a JAR outside the source repository')
    output.parent.mkdir(parents=True, exist_ok=True)
    # Stage next to the destination so the final package replace stays on the same filesystem.
    with tempfile.TemporaryDirectory(prefix='wilderness-build-', dir=output.parent) as temporary:
        staging = Path(temporary)
        generated = generate(staging)
        libraries = classpath(args.server_sdk.resolve(strict=True), args.client_sdk.resolve(strict=True),
                              args.terra_blender.resolve(strict=True), args.content_backport.resolve(strict=True), staging)
        classes = staging / 'classes'
        compile_java(ROOT / 'src/main/java', classes, libraries, args.javac, staging)
        package_path = staging / output.name
        count = package((classes, ROOT / 'src/main/resources', *generated), package_path)
        package_path.replace(output)
    with output.open('rb') as file:
        fingerprint = hashlib.file_digest(file, 'sha256').hexdigest()
    print(f'{output}\nSHA-256 {fingerprint}, {count} entries')


if __name__ == '__main__':
    main()
