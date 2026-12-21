"""Local reconstruction only. Yuushya Townscape resources retain their own terms."""
import io
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import zipfile
import zlib

from reproduce import ROOT, check, digest

MODULE = ROOT / 'modules/server-overlays/yuushya-patchouli-safe'
WINRAR = 'dc0291966214c8794c72e946f18c3e945c3c8a5217754fd033106a1252e43d69'
# Historical DOS date and three NTFS file times per changed language resource.
TIMES = {
    'zh_cn': ((2026, 8, 27, 20, 25, 8), 134323071090562280, 134323070663969703),
    'en_us': ((2026, 8, 27, 20, 28, 38), 134323073192782937, 134323072811997179),
}
LANG = 'assets/yuushya/lang/'


def translations(language, raw):
    """Apply historical chat-localization trimming and return the rewritten JSON plus declarations."""
    values = json.loads(raw)
    declarations = {k: v for k, v in values.items() if k.startswith('declaration.')}
    check(len(declarations) == 10, 'unexpected Townscape language input')
    # Preserve full notices separately. Recreate historical chat localization only.
    lines = []
    for line in raw.split(b'\r\n'):
        if b'"declaration.' in line:
            if language == 'zh_cn' or any(k in line for k in (b'declaration.warning', b'declaration.suggestion_title')):
                continue
            line = re.sub(rb'(": ").*(",)$', rb'\1\2', line)
        lines.append(line)
    result = b'\r\n'.join(lines)
    expected = {k: v for k, v in values.items() if k not in declarations}
    if language == 'en_us':
        expected.update({k: '' for k in declarations if k not in ('declaration.warning', 'declaration.suggestion_title')})
    check(json.loads(result) == expected, 'unrelated language changes')
    return result, declarations


def compressed(archive, info):
    """Read the raw compressed payload bytes of a stored ZIP member from the underlying file."""
    source = archive.fp
    source.seek(info.header_offset)
    header = source.read(30)
    check(header[:4] == b'PK\x03\x04' and info.compress_type == 8, 'unexpected input format')
    source.seek(sum(struct.unpack_from('<HH', header, 26)), 1)
    payload = source.read(info.compress_size)
    check(len(payload) == info.compress_size, 'truncated member')
    return payload


def encode(archive, streams):
    """Rewrite the archive with new language streams and historical ZIP headers and timestamps."""
    data = io.BytesIO()
    central = []
    for item in archive.infolist():
        name = item.filename.encode('ascii')
        offset = data.tell()
        stamp, flags, version, attr = item.date_time, 2048, 20, 0
        extra = item.extra
        local = extra
        if item.filename in streams:
            language = Path(item.filename).stem
            stamp, modified, created = TIMES[language]
            flags, version, attr = 0, 31, 32
            extra = struct.pack('<HHIHHQQQ', 10, 32, 0, 1, 24, modified, modified, created)
            local = b''
            raw, block = streams[item.filename]
            check(zlib.decompress(block, -15) == raw, 'language compression mismatch')
            crc, size = zlib.crc32(raw), len(raw)
        else:
            block = compressed(archive, item)
            crc, size = item.CRC, item.file_size
        y, m, day, hour, minute, second = stamp
        header = struct.pack('<5H3IH', 20, flags, 8, hour << 11 | minute << 5 | second // 2,
                             (y - 1980) << 9 | m << 5 | day, crc, len(block), size, len(name))
        data.write(b'PK\x03\x04' + header + struct.pack('<H', len(local)) + name + local + block)
        central.append(b'PK\x01\x02' + struct.pack('<H', version) + header +
                       struct.pack('<HHHHII', len(extra), 0, 0, 0, attr, offset) + name + extra)
    start = data.tell()
    for record in central:
        data.write(record)
    data.write(struct.pack('<I4H2IH', 0x06054b50, 0, 0, len(central), len(central),
                           data.tell() - start, start, 0))
    return data.getvalue()


def build(root, available, tool, files):
    """Repack the Townscape client JAR with WinRAR-compressed language files and return client overrides."""
    spec = json.loads((MODULE / 'producer.json').read_bytes())
    src = available.get(spec['outputSha256'])
    check(src and digest(src) == spec['outputSha256'], 'verified Townscape server artifact needed')
    tool = tool.resolve(strict=True)
    check(os.name == 'nt' and tool.name.lower() == 'winrar.exe' and digest(tool) == WINRAR,
          'use the pinned Windows WinRAR 7.22 executable')
    work = root / 'townscape-client'
    work.mkdir()
    notices = root / 'client/notices/yuushya-townscape'
    notices.mkdir(parents=True)
    for file in ('NOTICE.md', 'UPSTREAM.md', 'LICENSE.txt'):
        shutil.copyfile(MODULE / file, notices / file)
    shutil.copytree(MODULE / 'licenses', notices / 'licenses')
    (notices / 'CHANGES.txt').write_text(
        'Yuushya Townscape 2.3.0 (https://yuushya.com/townscape/)\n'
        'RC3 client localization changes to join messages. Full original notices in this directory.\n'
        'Resource adaptations retain CC BY-NC-SA 4.0. https://creativecommons.org/licenses/by-nc-sa/4.0/\n',
        encoding='utf8')
    with zipfile.ZipFile(src) as archive:
        for language in TIMES:
            fn = language + '.json'
            raw, original = translations(language, archive.read(LANG + fn))
            (work / fn).write_bytes(raw)
            (notices / fn).write_text(json.dumps(original, ensure_ascii=False, indent=2), encoding='utf8')
        subprocess.run([tool, 'a', '-cfg-', '-afzip', '-ep', '-ibck', '-inul', '-m3', '-mt12',
                        'localized.zip', 'zh_cn.json', 'en_us.json'], cwd=work, check=True,
                       timeout=90, creationflags=subprocess.CREATE_NO_WINDOW)
        with zipfile.ZipFile(work / 'localized.zip') as packed:
            streams = {}
            for language in TIMES:
                fn = language + '.json'
                streams[LANG + fn] = ((work / fn).read_bytes(), compressed(packed, packed.getinfo(fn)))
            output = encode(archive, streams)
    key = 'overrides/mods/' + spec['artifact']
    check(digest(output) == files[key][0], 'Townscape client archive differs')
    return {key: output, **messages()}


def messages():
    """Return historical KubeJS chat notice translations, using CRLF for zh_cn."""
    # Historic Motiquies chat adaptations. Keep the full attribution and notices
    # generated by build() with these resources. CC BY-NC-SA 4.0 applies.
    wording = {
        'zh_cn': ('如果您从电商平台、二手交易或私人转售等其他渠道付费购买了这些内容，可能遇到了欺诈。'
                  '这些资源原本可以免费获得，未经授权的销售损害了开发团队的权益。', '我们的建议'),
        'en_us': ('Official Yuushya resources are available free of charge. Unapproved paid resales may be scams '
                  'and harm the development team. Find official downloads at https://yuushya.com/townscape.',
                  'If you paid an unauthorized seller, request a refund and report the listing to Yuushya.'),
    }
    files = {}
    for lang, (warning, suggestion) in wording.items():
        text = json.dumps({'declaration.warning': warning + '\n\n',
                           'declaration.suggestion_title': suggestion + '\n'}, ensure_ascii=False, indent=2) + '\n'
        if lang == 'zh_cn':
            text = text.replace('\n', '\r\n')
        files['overrides/kubejs/' + LANG + lang + '.json'] = text.encode()
    return files
