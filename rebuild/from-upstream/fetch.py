"""Opt-in download of fixed public artifacts to a local cache. No redistribution."""
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote, urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request
from pathlib import Path
import argparse
import hashlib
import json
import re

SOURCES = json.loads(Path(__file__).with_name('inputs.json').read_bytes())
LOCK = SOURCES['modrinth'] | SOURCES['curseforge'] | SOURCES['ftb'] | SOURCES['veil']


def veil_url(entry):
    path = 'foundry/veil/veil-neoforge-1.21.1/4.1.3/veil-neoforge-1.21.1-4.1.3.jar'
    if entry['url'] != 'https://maven.blamejared.com/' + path:
        raise ValueError('unexpected Veil location')
    return entry['url']


def ftb_url(entry):
    mod, version = entry['artifact'], entry['version']
    if (mod not in ('ftb-library-neoforge', 'ftb-ultimine-neoforge')
            or not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version)):
        raise ValueError('unexpected FTB coordinates')
    return f'https://maven.ftb.dev/releases/dev/ftb/mods/{mod}/{version}/{mod}-{version}.jar'


def official_url(entry):
    fid, name = entry['fileID'], entry['file']
    ordinary = re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._-]*\.jar', name)
    village = fid == 7996778 and name == 'Epic Villages 1.3.0 (1.21+).jar'
    if (type(fid) is not int or fid <= 0 or not (ordinary or village)
            or not re.fullmatch(r'https://www\.curseforge\.com/minecraft/mc-mods/[a-z0-9-]+/files/' + str(fid),
                                entry['page'])):
        raise ValueError('unexpected CurseForge source')
    return f'https://mediafilez.forgecdn.net/files/{fid // 1000}/{fid % 1000}/' + quote(name, safe='')


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fetch(root, key):
    entry = LOCK[key]
    if not re.fullmatch('[0-9a-f]{64}', key):
        raise ValueError('unexpected digest')
    if key in SOURCES['curseforge']:
        url = official_url(entry)
    elif key in SOURCES['ftb']:
        url = ftb_url(entry)
    elif key in SOURCES['veil']:
        url = veil_url(entry)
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
        with build_opener(NoRedirect).open(request, timeout=55) as response:
            data = response.read(150 * 1024 * 1024)
    if hashlib.sha256(data).hexdigest() != key or hashlib.sha512(data).hexdigest() != entry['sha512']:
        raise ValueError('artifact verification failed')
    if not path.exists():
        with path.open('xb') as dst:
            dst.write(data)


def main(root):
    root.mkdir(parents=True, exist_ok=True)
    failed = 0
    with ThreadPoolExecutor(3) as workers:
        for key, task in [(k, workers.submit(fetch, root, k)) for k in LOCK]:
            if task.exception():
                failed += 1
                print('unavailable', key, type(task.exception()).__name__, flush=True)
    print('verified', len(LOCK) - failed, 'unavailable', failed)
    return int(bool(failed))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    raise SystemExit(main(parser.parse_args().cache))
