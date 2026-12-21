"""Reconstruct only inert historical menu settings. Never load the old browser."""
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import zipfile

DRIPPY = 'f1fcb6cf3cbc7a6055fed0912bf284a7c455a0830de42460943fc5e130072759'
RINKU = '7612229393ee6a8efd26a4e29a04ce52d33cee81e664e8c98254002c0f994b94'
FORMAT = json.loads(Path(__file__).with_name('archived-menu.json').read_bytes())
BASE = 'overrides/config/'


def identifier(data, pos):
    """Read an ASCII option identifier from a CONSTANT_Utf8 entry."""
    if not 0 <= pos <= len(data) - 3 or data[pos] != 1:
        raise ValueError('invalid settings reference')
    size = int.from_bytes(data[pos + 1:pos + 3], 'big')
    value = data[pos + 3:pos + 3 + size]
    if size != len(value) or not re.fullmatch(rb'[a-z0-9_-]{1,128}', value):
        raise ValueError('invalid settings key')
    return value.decode('ascii')


def options(jar, mod):
    """Reconstruct a menu mod's options.txt by reading option identifiers from its compiled Options class."""
    with zipfile.ZipFile(jar) as archive:
        data = archive.read(f'de/keksuccino/{mod}/Options.class')
    groups = []
    for section, rows in FORMAT[mod]:
        lines = [f'##[{identifier(data, section)}]', '']
        for kind, ref, value in rows:
            lines.append(f"{kind}:{identifier(data, ref)} = '{value}';")
        groups.append('\n'.join(lines))
    return '\n\n\n'.join(groups).encode()


def properties(jar):
    """Reconstruct rinku.properties from the nested Rinku JAR's compiled settings class."""
    with zipfile.ZipFile(jar) as outer:
        inner = outer.read('META-INF/jarjar/de.keksuccino.rinku-neoforge-3.0.1-1.21.1-mod.jar')
    with zipfile.ZipFile(io.BytesIO(inner)) as archive:
        data = archive.read('de/keksuccino/rinku/RinkuSettings.class')
    # Preserve the historical properties-file timestamp header and CRLF line endings.
    lines = ['#Thu Aug 20 14:02:06 CST 2026']
    for ref, value in FORMAT['rinku']:
        lines.append(identifier(data, ref) + '=' + value)
    return ('\r\n'.join(lines) + '\r\n').encode()


def export(fancy, available, files):
    """Return optional historical FancyMenu, Drippy, and Rinku settings derived from verified inputs."""
    from menu_themes import verified, FANCY
    outputs = {}
    if fancy:
        verified(fancy, FANCY)
        outputs[BASE + 'fancymenu/options.txt'] = options(fancy, 'fancymenu')
    if DRIPPY in available:
        jar = verified(available[DRIPPY], DRIPPY)
        outputs[BASE + 'drippyloadingscreen/options.txt'] = options(jar, 'drippyloadingscreen')
        if fancy:
            screens = [n if n.startswith(('de.', 'net.')) else 'net.minecraft.client.gui.screens.' + n
                       for n in FORMAT['screens']]
            text = 'type = customizablemenus\n\n' + ''.join(n + ' {\n}\n\n' for n in screens)
            outputs[BASE + 'fancymenu/customizablemenus.txt'] = text.encode()
    if RINKU in available:
        # The archived browser must remain uninstalled for these settings to stay inert.
        if any(name.startswith('overrides/mods/') and 'rinku' in name.lower() for name in files):
            raise ValueError('the archived browser settings must stay inactive')
        outputs[BASE + 'rinku/rinku.properties'] = properties(verified(available[RINKU], RINKU))
    # Every reconstructed file must match the pinned client lock before emission.
    for name, data in outputs.items():
        if sha256(data).hexdigest() != files[name][0]:
            raise ValueError('incorrect historical settings: ' + name)
    return outputs
