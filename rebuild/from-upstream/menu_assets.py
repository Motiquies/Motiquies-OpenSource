"""Rebuild the historical menu with twelve original rights-holder-supplied textures."""
from pathlib import Path
import json
import shutil
import sys
import zipfile

from reproduce import COMPONENTS, ROOT, check, digest

MODULE = COMPONENTS / 'menus'
HERE = Path(__file__).resolve().parent
LOCK = json.loads((HERE / 'menu-assets.lock.json').read_bytes())
SPEC = json.loads((MODULE / 'dependencies.lock.json').read_bytes())
ART = 'assets/motiquies_menus/textures/gui/'
STAMPS = {
    'motiquies_menus.mixins.json': (2026, 12, 11, 7, 20, 20),
    'META-INF/licenses/lucide-theme-icons.txt': (2026, 12, 10, 7, 23, 40),
    'META-INF/neoforge.mods.toml': (2026, 12, 13, 16, 49, 22),
}


def supplied(art):
    """Load verified rights-holder menu PNGs, rejecting unsafe or symlinked paths."""
    textures = {}
    for name, key in LOCK.items():
        check(name.endswith('.png') and Path(name).name == name and not any(c in name for c in '\\:\0'),
              'invalid menu texture name')
        path = art / name
        check(not path.is_symlink() and path.resolve().parent == art.resolve()
              and path.is_file() and digest(path) == key, 'missing or different menu texture: ' + name)
        textures[ART + name] = path.read_bytes()
    return textures


def build_menu(args, root, files):
    """Compile the menu module, pack verified classes and textures with pinned timestamps, and copy notices."""
    check(args.sdk and args.menu_art.is_dir(), 'need --sdk and a directory of original brand textures')
    name = SPEC['file']
    check(files['overrides/mods/' + name][0] == SPEC['sha256'], 'changed menu target')
    textures = supplied(args.menu_art)
    work = root / 'menu-api'
    if not work.exists():
        sys.path.insert(0, str(ROOT / 'tools'))
        from rebuild_rc3 import compile_module, verify_inputs
        compile_module('menus', MODULE, SPEC, verify_inputs(args.sdk.resolve(), SPEC['classpath']),
                       args.java_home, work)
    contents = {}
    for i, path in enumerate(sorted(SPEC['classes'], key=str.lower)):
        data = (work / 'classes' / path).read_bytes()
        check(digest(data) == SPEC['classes'][path], 'unexpected menu class')
        contents[path] = (data, (2026, 12, 13, 16, 49, 26 if i < 14 else 28))
    resources = MODULE / 'resources'
    for item in resources.rglob('*'):
        if item.is_file():
            path = item.relative_to(resources).as_posix()
            data = item.read_bytes()
            if path == 'META-INF/neoforge.mods.toml':
                data = data.replace(b'license="MIT"', b'license="All Rights Reserved"')
            textures[path] = data
    for path, data in sorted(textures.items(), key=lambda pair: pair[0].lower()):
        stamp = (2026, 12, 10, 6, 50, 20) if path.startswith(ART) else (
            (2026, 12, 13, 3, 38, 38) if path.startswith('assets/motiquies_menus/lang/') else STAMPS[path])
        contents[path] = (data, stamp)
    target = work / name
    with zipfile.ZipFile(target, 'x') as archive:
        for path, (data, stamp) in contents.items():
            info = zipfile.ZipInfo(path, stamp)
            info.create_system = 0
            info.external_attr = 2176188416
            info.compress_type = zipfile.ZIP_DEFLATED
            # Match the original Python ZipFile.write() chunk boundaries for large classes.
            with archive.open(info, 'w') as stream:
                for offset in range(0, len(data), 8192):
                    stream.write(data[offset:offset + 8192])
    check(digest(target) == SPEC['sha256'], 'wrong historical menu archive')
    notices = root / 'client/notices/menus'
    notices.mkdir(parents=True)
    shutil.copyfile(MODULE / 'LICENSE', notices / 'LICENSE')
    shutil.copyfile(resources / 'META-INF/licenses/lucide-theme-icons.txt', notices / 'lucide-theme-icons.txt')
    return target
