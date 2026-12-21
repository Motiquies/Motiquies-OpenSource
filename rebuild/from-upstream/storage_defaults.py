"""Render RC3 storage defaults from the published MIT module, without a compiled mod."""
import hashlib
import json
from pathlib import Path
import re

MODULE = Path(__file__).resolve().parents[2] / 'modules/server-mods/tom-storage-performance'
SOURCE = MODULE / 'src/main/java/com/tom/storagemod/Config.java'
DECLARATION = re.compile(
    r'builder\.comment\(([^()]*(?:\([^()]*\)[^()]*)*)\)\s*\.\s*'
    r'(?:translation\("[\w.]+"\)\.\s*)?define(InRange|List)?\("(\w+)",\s*([^\n;]*)\);'
)


def generate(files, source=SOURCE):
    """Read only the fixed Config.java grammar. No Java execution or arbitrary expressions."""
    text = re.sub(r'/\*.*?\*/', '', source.read_text('utf8'), flags=re.S)
    groups = {'common': [], 'server': []}
    # Only three informational keys belong to the common TOML; all others are server-side.
    for comments, kind, key, args in DECLARATION.findall(text):
        target = 'common' if key in ('importantInfo', 'blockedMods', 'blockedBlocks') else 'server'
        lines = groups[target]
        lines.extend('#' + line for line in json.loads('[' + comments + ']'))
        if kind == 'InRange':
            value, lower, upper = args.split(', ')
            limit = '> ' + lower if upper == 'Integer.MAX_VALUE' else lower + ' ~ ' + upper
            lines.extend(('# Default: ' + value, '# Range: ' + limit))
        elif kind == 'List' and args == 'Collections.emptyList(), () -> "", s -> true':
            value = '[]'
        elif not kind and args in ('true', 'false'):
            value = args
        else:
            raise ValueError('unexpected storage setting ' + key)
        lines.append(key + ' = ' + value)
    result = {}
    for group, lines in groups.items():
        name = 'overrides/config/toms_storage-' + group + '.toml'
        data = ('\r\n'.join(lines) + '\r\n').encode()
        if hashlib.sha256(data).hexdigest() != files[name][0]:
            raise ValueError('storage profile digest mismatch: ' + name)
        result[name] = data
    return result
