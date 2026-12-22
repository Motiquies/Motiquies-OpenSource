"""Opt-in download of fixed public artifacts and locked migration assets to a local cache."""
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote, urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request
from pathlib import Path
import argparse
import hashlib
import json
import re

SOURCES = json.loads(Path(__file__).with_name('inputs.json').read_bytes())
LOCK = SOURCES['modrinth'] | SOURCES['curseforge'] | SOURCES['ftb'] | SOURCES['veil'] | SOURCES['mineastr']
MIGRATION_ASSETS = json.loads(Path(__file__).with_name('migration-assets.json').read_bytes())['assets']
MINEASTR = 'https://github.com/Motiquies/MineAstr/releases/download/v0.8/mineastr-neoforge-1.21.1-0.8.jar'
MINEASTR_CDN = ('https://release-assets.githubusercontent.com/github-production-release-asset/'
                '1314608752/5244fec5-de3e-4366-9ea1-35d66259edc5')


class MineAstrRedirect(HTTPRedirectHandler):
    """Allow one GitHub redirect to this release asset. Never keep its signed query."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        """Allow only a single 302 from the pinned MineAstr URL to its release-asset CDN path."""
        # Reject other redirects and drop query fragments so signed URLs are never persisted.
        if (req.full_url != MINEASTR or req.get_method() != 'GET' or code != 302
                or newurl.partition('?')[0] != MINEASTR_CDN or '#' in newurl):
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def veil_url(entry):
    """Return the pinned BlameJared Maven URL for Veil 4.1.3 after checking coordinates."""
    path = 'foundry/veil/veil-neoforge-1.21.1/4.1.3/veil-neoforge-1.21.1-4.1.3.jar'
    if entry['url'] != 'https://maven.blamejared.com/' + path:
        raise ValueError('unexpected Veil location')
    return entry['url']


def ftb_url(entry):
    """Build the FTB Maven URL for a whitelisted FTB mod coordinate."""
    mod, version = entry['artifact'], entry['version']
    if (mod not in ('ftb-library-neoforge', 'ftb-ultimine-neoforge')
            or not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version)):
        raise ValueError('unexpected FTB coordinates')
    return f'https://maven.ftb.dev/releases/dev/ftb/mods/{mod}/{version}/{mod}-{version}.jar'


def official_url(entry):
    """Build the CurseForge CDN URL from validated file ID, filename, and page metadata."""
    fid, name = entry['fileID'], entry['file']
    ordinary = re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._-]*\.jar', name)
    village = fid == 7996778 and name == 'Epic Villages 1.3.0 (1.21+).jar'
    if (type(fid) is not int or fid <= 0 or not (ordinary or village)
            or not re.fullmatch(r'https://www\.curseforge\.com/minecraft/mc-mods/[a-z0-9-]+/files/' + str(fid),
                                entry['page'])):
        raise ValueError('unexpected CurseForge source')
    return f'https://mediafilez.forgecdn.net/files/{fid // 1000}/{fid % 1000}/' + quote(name, safe='')


class NoRedirect(HTTPRedirectHandler):
    """Redirect handler that refuses every redirect."""
    def redirect_request(self, *args):
        """Return None so urllib does not follow any redirect."""
        return None


def fetch(root, key):
    """Download one locked artifact if absent, verify its SHA-256 and SHA-512, and cache it."""
    entry = LOCK[key]
    if not re.fullmatch('[0-9a-f]{64}', key):
        raise ValueError('unexpected digest')
    if key in SOURCES['curseforge']:
        url = official_url(entry)
    elif key in SOURCES['ftb']:
        url = ftb_url(entry)
    elif key in SOURCES['veil']:
        url = veil_url(entry)
    elif key in SOURCES['mineastr']:
        url = entry['url']
        if url != MINEASTR:
            raise ValueError('unexpected MineAstr release')
    else:
        url = entry['url']
        parsed = urlsplit(url)
        if (parsed.scheme != 'https' or parsed.netloc != 'cdn.modrinth.com'
                or not parsed.path.startswith('/data/')):
            raise ValueError('unexpected source')
    path = root / (key + ('.jar' if urlsplit(url).path.lower().endswith('.jar') else '.zip'))
    if path.is_file():
        data = path.read_bytes()
    else:
        request = Request(url, headers={'User-Agent': 'YU322142/Motiquies-OpenSource/rc3-rebuild'})
        redirects = MineAstrRedirect if key in SOURCES['mineastr'] else NoRedirect
        with build_opener(redirects).open(request, timeout=55) as response:
            data = response.read(150 * 1024 * 1024)
    # The cache filename is the SHA-256; both digests must match before writing.
    if hashlib.sha256(data).hexdigest() != key or hashlib.sha512(data).hexdigest() != entry['sha512']:
        raise ValueError('artifact verification failed')
    if not path.exists():
        with path.open('xb') as dst:
            dst.write(data)


def fetch_migration_asset(root, key, entry):
    """Download one mirrored PNG from Motiquies/release-assets and verify size and SHA-256."""
    target = root / entry['asset']
    expected = entry['sha256']
    if target.is_file():
        data = target.read_bytes()
    else:
        request = Request(entry['url'], headers={'User-Agent': 'Motiquies/Motiquies-OpenSource/rc3-rebuild'})
        with build_opener().open(request, timeout=55) as response:
            data = response.read(8 * 1024 * 1024)
    if len(data) != entry['bytes'] or hashlib.sha256(data).hexdigest() != expected:
        raise ValueError('migration asset verification failed: ' + key)
    if not target.exists():
        with target.open('xb') as dst:
            dst.write(data)


def main(root):
    """Fetch every locked artifact and migration asset concurrently and report failures."""
    root.mkdir(parents=True, exist_ok=True)
    failed = 0
    total = len(LOCK) + len(MIGRATION_ASSETS)
    with ThreadPoolExecutor(3) as workers:
        tasks = [(k, workers.submit(fetch, root, k)) for k in LOCK]
        tasks += [(k, workers.submit(fetch_migration_asset, root, k, v)) for k, v in MIGRATION_ASSETS.items()]
        for key, task in tasks:
            if task.exception():
                failed += 1
                print('unavailable', key, type(task.exception()).__name__, flush=True)
    print('verified', total - failed, 'unavailable', failed)
    return int(bool(failed))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    raise SystemExit(main(parser.parse_args().cache))
