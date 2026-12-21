"""Export historical defaults using FancyMenu itself, outside the runtime pack."""
from hashlib import file_digest
import os
from pathlib import Path
import subprocess
import tempfile

FANCY = 'e7c425718ca40a39128b690ae22ea069d30e8136aca9c33238589cb17114a63a'
INPUTS = {
    'client-1.21.1-20240808.144430-srg.jar': 'a649bd3ce77f122d0f83ae1b37b4b303e662470f928b9bee5fbc76580805ffd4',
    'brigadier-1.3.10.jar': 'c8ee4136e474ac7723ca2b432ec8d1a2bc88ef7d1ec57c314ba9e33cdc83dd75',
    'gson-2.10.1.jar': '4241c14a7727c34feea6507ec801318a3d4a90f070e4525681079fb94ee4c593',
    'log4j-api-2.22.1.jar': '5d7beae7ff15d8516d6517121d7f12a79a6ac180df64b5fcec55d5be21056e53',
}
THEMES = ('cherry_blossom', 'cozy_campfire', 'dark', 'dark_high_contrast', 'light',
          'light_high_contrast', 'pumpkin_soup', 'purple_void', 'spooky_season')
PREFIX = 'overrides/config/fancymenu/ui_themes/'


def verified(path, expected):
    """Verify a dependency file digest and return its resolved path string."""
    with path.open('rb') as source:
        if file_digest(source, 'sha256').hexdigest() != expected:
            raise ValueError('unexpected theme dependency: ' + path.name)
    return str(path.resolve())


def export(jar, sdk, java_home, root, files):
    """Run the pinned FancyMenu theme exporter headlessly and return verified theme JSON files."""
    if not jar:
        return {}
    if not sdk or not java_home:
        raise ValueError('--theme-source requires --sdk and --java-home')
    libs = [verified(jar, FANCY)] + [verified(sdk / k, v) for k, v in INPUTS.items()]
    cp = os.pathsep.join(libs)
    tools = java_home.resolve() / 'bin'
    helper = Path(__file__).resolve().with_name('ExportThemes.java')
    names = {key: key.title().replace('_', '') for key in THEMES}
    result = {}
    with tempfile.TemporaryDirectory(dir=root) as temp:
        work = Path(temp).resolve()
        subprocess.run([tools / 'javac', '-proc:none', '-cp', cp, '-d', work, helper],
                       cwd=work, check=True, timeout=90)
        subprocess.run([tools / 'java', '-Djava.awt.headless=true', '-cp', cp + os.pathsep + str(work),
                        'ExportThemes', work, *names.values()], cwd=work, check=True, timeout=90)
        for key, name in names.items():
            target = PREFIX + key + '.json'
            path = work / (name + '.json')
            verified(path, files[target][0])
            result[target] = path.read_bytes()
    return result
