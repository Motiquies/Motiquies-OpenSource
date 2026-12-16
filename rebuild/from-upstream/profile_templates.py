"""Assemble pinned release settings with explanatory strings from locally supplied mod files."""
from hashlib import file_digest, sha256
import json
from pathlib import Path
import zipfile

KONKRETE = 'konkrete_neoforge_1.9.9_MC_1.21.jar'
CONFIG = 'overrides/config/'
SPEC = Path(__file__).with_name('profile-templates.json')


def read_fragment(piece, comments):
    if isinstance(piece, str):
        return piece
    index, start, size = piece
    if not (0 <= index < len(comments) and 0 <= start and 0 < size <= 4096):
        raise ValueError('unexpected comment reference')
    data = comments[index][start:start + size]
    text = data.decode('utf8')
    if len(data) != size or not text.isprintable():
        raise ValueError('invalid comment fragment')
    return text


def materialize(available, files):
    templates = json.loads(SPEC.read_bytes())
    outputs = {}
    for jar in sorted({v['jar'] for v in templates.values()} | {KONKRETE}):
        expected = files['overrides/mods/' + jar][0]
        if expected not in available:
            continue
        with available[expected].open('rb') as source:
            if file_digest(source, 'sha256').hexdigest() != expected:
                raise ValueError('incorrect dependency for ' + jar)
            source.seek(0)
            with zipfile.ZipFile(source) as archive:
                if jar == KONKRETE:
                    for lang in ('de_de', 'en_us', 'pl_pl', 'pt_br'):
                        path = 'konkrete/locals/' + lang + '.local'
                        lines = archive.read('assets/' + path).decode('utf8').splitlines()
                        outputs[CONFIG + path] = ('\n'.join(lines) + '\n').encode()
                for path, template in templates.items():
                    if jar != template['jar']:
                        continue
                    comments = [archive.read(key) for key in template['comments']]
                    lines = [line if isinstance(line, str) else
                             ''.join(read_fragment(piece, comments) for piece in line)
                             for line in template['lines']]
                    outputs[CONFIG + path] = ('\r\n' if template['crlf'] else '\n').join(lines).encode()
    for name, data in outputs.items():
        if sha256(data).hexdigest() != files[name][0]:
            raise ValueError('configuration digest mismatch: ' + name)
    return outputs
