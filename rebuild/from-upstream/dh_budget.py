"""Optional desktop test. Preserve all non-budget settings and undo only our edits."""
import argparse
import os
from pathlib import Path
import re
import tempfile
import tomllib

BEFORE = (4, '1.0', 5)
AFTER = (1, '0.5', 4)
KEYS = ('numberOfThreads', 'threadRunTimeRatio', 'threadPriority')


def values(raw):
    """Read the three Distant Horizons multithreading budget values from raw TOML bytes."""
    section = tomllib.loads(raw.decode('utf-8-sig'))['common']['multiThreading']
    return tuple(section[k] for k in KEYS)


def transform(raw, old, new):
    """Rewrite only the three budget keys in [common.multiThreading], validating the old and new values."""
    if values(raw) != old:
        raise ValueError('Unexpected values. Preserving the existing settings.')
    start = raw.index(b'[common.multiThreading]')
    stop = raw.find(b'\n', start)
    rest = raw[stop:]
    next_section = re.search(rb'(?m)^[ \t]*\[', rest)
    size = next_section.start() if next_section else len(rest)
    body = rest[:size]
    for key, val in zip(KEYS, new):
        pattern = rb'(?m)^([ \t]*' + key.encode() + rb'[ \t]*=[ \t]*)("[0-9.]+"|[0-9]+)(?=[ \t]*(?:#|[\r\n]|$))'
        literal = ('"' + val + '"' if isinstance(val, str) else str(val)).encode()
        body, hits = re.subn(pattern, lambda m: m[1] + literal, body)
        if hits != 1:
            raise ValueError('Unexpected TOML format')
    result = raw[:stop] + body + rest[size:]
    if values(result) != new:
        raise ValueError('Verification failed')
    return result


def apply(path, undo=False):
    """Modify a desktop DistantHorizons.toml in place with backup and concurrency protection."""
    if path.name != 'DistantHorizons.toml' or path.is_symlink() or not path.is_file():
        raise ValueError('Select an existing regular DistantHorizons.toml file')
    raw = path.read_bytes()
    backup = path.with_name(path.name + '.pre-budget.bak')
    if backup.is_symlink():
        raise ValueError('Invalid backup')
    if undo:
        result = backup.read_bytes()
        if raw != transform(result, BEFORE, AFTER):
            raise ValueError('Settings changed after installation. Refusing to overwrite them.')
    else:
        result = transform(raw, BEFORE, AFTER)
        if not backup.exists():
            with backup.open('xb') as stream:
                stream.write(raw)
        if backup.read_bytes() != raw:
            raise ValueError('Existing backup does not match. Preserving both files.')
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(result)
    try:
        if path.read_bytes() != raw:
            raise ValueError('Concurrent edit detected')
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)
    print(values(path.read_bytes()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Close Minecraft first. Desktop DH configuration only.')
    parser.add_argument('file', type=Path)
    parser.add_argument('--undo', action='store_true')
    args = parser.parse_args()
    apply(args.file, args.undo)
