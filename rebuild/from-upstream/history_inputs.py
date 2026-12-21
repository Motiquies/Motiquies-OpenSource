"""Read an explicit allowlist from independently supplied upstream archives, never an installed pack."""
from collections import Counter
from contextlib import contextmanager
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
import hashlib
import json
import shutil
import zipfile

from history_settings import TEMPLATES

HERE = Path(__file__).resolve().parent
HISTORY = json.loads((HERE / 'history.lock.json').read_bytes())
SABLE = 'sable-neoforge-1.21.1-1.2.2.1.jar'
SABLE_PATH = 'overrides/mods/' + SABLE


def require(value, message):
    """Raise ValueError with message when value is falsy."""
    if not value:
        raise ValueError(message)


def read_members(archive, names, files):
    """Yield validated single-copy members from a history archive with pinned digests and allowed paths."""
    actual = Counter(archive.namelist())
    require(len(names) == len(set(names)), 'duplicate history rule')
    for key in names:
        path = PurePosixPath(key)
        require(path.as_posix() == key and not any(c in key for c in '\\:\0')
                and '..' not in path.parts and key.startswith('overrides/')
                and key in files and files[key][1] is None, 'unexpected history rule')
        require(actual[key] == 1 and not archive.getinfo(key).is_dir(), 'missing or duplicate history member')
        data = archive.read(key)
        require(hashlib.sha256(data).hexdigest() == files[key][0], 'unexpected history contents')
        yield key, data


def load(paths, files):
    """Load pinned history inputs and templates from supplied archives, rejecting unknown or conflicting ones."""
    entries = {}
    templates = {}
    seen = set()
    for path in paths:
        with path.open('rb') as src:
            key = hashlib.file_digest(src, 'sha256').hexdigest()
            require(key in HISTORY and key not in seen, 'unknown or duplicate historical archive')
            seen.add(key)
            src.seek(0)
            with zipfile.ZipFile(src) as archive:
                for name, data in read_members(archive, HISTORY[key]['members'], files):
                    require(entries.setdefault(name, data) == data, 'conflicting upstream inputs')
                rules = HISTORY[key].get('templates', {})
                require(set(rules) <= TEMPLATES and all(files[n][1] is None for n in rules),
                        'unexpected historical template')
                expected = {name: [sha, None] for name, sha in rules.items()}
                for name, data in read_members(archive, rules, expected):
                    require(templates.setdefault(name, data) == data, 'conflicting templates')
    require(entries.keys().isdisjoint(templates), 'ambiguous history input')
    return entries, templates


def sdk_inputs(components, modules):
    """Collect flat compiler SDK JAR names and digests from module locks, excluding mobile-lite's last three."""
    deps = {}
    for name in modules:
        spec = json.loads((components / name / 'dependencies.lock.json').read_bytes())
        # DH, Iris and menu classes are supplied separately for mobile-lite.
        rows = spec['classpath'][:-3] if name == 'mobile-lite' else spec['classpath']
        for item in rows:
            fn, sha = item['file'], item['sha256']
            require(fn.endswith('.jar') and not any(c in fn for c in '/\\:\0')
                    and deps.setdefault(fn, sha) == sha, 'inconsistent flat SDK')
    return deps


@contextmanager
def compiler_sdk(sdk, entries, components, modules):
    """A supplied Sable must match. A missing one can come from the verified aviation branch."""
    if not sdk or SABLE_PATH not in entries:
        yield sdk
        return
    require(sdk.is_dir(), 'flat SDK directory required')
    deps = sdk_inputs(components, modules)
    data = entries[SABLE_PATH]
    require(hashlib.sha256(data).hexdigest() == deps[SABLE], 'wrong Sable compiler input')
    if (sdk / SABLE).exists():
        require((sdk / SABLE).read_bytes() == data, 'Sable differs between SDK and aviation archive')
        yield sdk
        return
    with TemporaryDirectory(prefix='aviation-sdk-') as folder:
        target = Path(folder)
        for name, expected in deps.items():
            src = sdk / name
            if name == SABLE:
                (target / name).write_bytes(data)
            elif src.is_file():
                require(src.resolve().is_relative_to(sdk.resolve()), 'dependency outside flat SDK')
                shutil.copyfile(src, target / name)
            else:
                continue
            with (target / name).open('rb') as file:
                require(hashlib.file_digest(file, 'sha256').hexdigest() == expected,
                        'SDK digest mismatch: ' + name)
        yield target
