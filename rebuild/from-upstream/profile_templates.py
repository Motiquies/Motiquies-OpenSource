"""Assemble pinned release settings with explanatory strings from locally supplied mod files."""
from hashlib import file_digest, sha256
import io
import json
from pathlib import Path
import zipfile

KONKRETE = 'konkrete_neoforge_1.9.9_MC_1.21.jar'
CHLORIDE = 'chloride-NEOFORGE-mc1.21.1-v1.8.1.jar'
WATER = 'META-INF/jarjar/waterconfig-gamelib-1.0.0.2.jar'
WATER_DIGEST = '4b63f23628e22fb8dbdc4a174d6e75bf671ca702352f14b4cf65ea88c98c9980'
CONFIG = 'overrides/config/'
SPEC = Path(__file__).with_name('profile-templates.json')
VOICE_SPEC = SPEC.with_name('voice-templates.json')
# This historical dependency supplies config text only. Never install it in the pack.
VOICE = '901c4917960ce975cecc9a39c15d32c22beabc23ed3c36f0ce75df5a6cdd9366'


def read_fragment(piece, comments):
    """Return a literal template string or a validated printable fragment from compiled class comments."""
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


def water_defaults(nested):
    """Read seven configuration comments from the exact bundled WaterConfig dependency."""
    if sha256(nested).hexdigest() != WATER_DIGEST:
        raise ValueError('incorrect nested WaterConfig dependency')
    with zipfile.ZipFile(io.BytesIO(nested)) as dependency:
        source = dependency.read('me/srrapero720/waterconfig/WaterConfigConfig.class')
    spans = ((424, 81), (508, 66), (577, 86), (666, 70), (739, 92), (834, 61), (898, 93))
    lines = ['# ' + read_fragment((0, offset, size), [source]) for offset, size in spans]
    lines.extend(['# Accepted values are: [OFF, I_READ_THE_COMMENT_SOFT, I_READ_THE_COMMENT_HARD]',
                  'lockdownConfigFiles = "OFF"', ''])
    return '\n'.join(lines).encode()


def materialize(available, files):
    """Assemble configuration templates from available pinned mod JARs and verify every output digest."""
    templates = json.loads(SPEC.read_bytes())
    outputs = {}
    dependencies = {jar: files['overrides/mods/' + jar][0]
                    for jar in {v['jar'] for v in templates.values()} | {KONKRETE}}
    dependencies['voice-templates'] = VOICE
    for path, spec in json.loads(VOICE_SPEC.read_bytes()).items():
        templates[path] = dict(spec, jar='voice-templates')
    for jar, expected in sorted(dependencies.items()):
        if expected not in available:
            continue
        with available[expected].open('rb') as source:
            if file_digest(source, 'sha256').hexdigest() != expected:
                raise ValueError('incorrect dependency for ' + jar)
            source.seek(0)
            with zipfile.ZipFile(source) as archive:
                if jar == CHLORIDE:
                    outputs[CONFIG + 'waterconfig.toml'] = water_defaults(archive.read(WATER))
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
