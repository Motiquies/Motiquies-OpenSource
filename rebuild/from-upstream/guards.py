"""Recreate five shared RC3 archives and an optional local-only legacy carrier."""
from pathlib import Path, PurePosixPath
import io
import json
import os
import shutil
import struct
import subprocess
import sys
import zipfile
import zlib

MODULES = ('cctweaked-startup-shutdown-guard', 'create-carriage-orientation-guard',
           'create-chute-unload-guard', 'heightmap-384-to-544-compat', 'waypoint-fire-equivalence')
MANIFEST = 'META-INF/MANIFEST.MF'
CARRIER = 'deferred-content-protection'
CLIENT_SHA = '1473c9489ac50fda3c435049a76a70d61a10b8610db27f5ba9d8756b686cd3bd'
TEXTURES = 'assets/minecraft/textures/'
RESOURCE_INPUTS = {
    TEXTURES + 'entity/horse/armor/horse_armor_netherite.png': ('entity/equipment/horse_body/netherite.png', 'argb'),
    TEXTURES + 'item/netherite_horse_armor.png': ('item/netherite_horse_armor.png', 'indexed'),
}


def require_client(path, digest):
    """Fail unless the supplied client JAR matches the pinned Java 1.21.11 digest."""
    if digest(path) != CLIENT_SHA:
        raise ValueError('Expected the unmodified Java Edition 1.21.11 client JAR')


def local_entries(provenance):
    """Map excluded asset resource paths to their expected digests and validate the expected set."""
    files = provenance['excludedAssets']
    keys = {v['path'].removeprefix('src/main/resources/'): v['sha256'] for v in files}
    if len(files) != len(RESOURCE_INPUTS) or keys.keys() != RESOURCE_INPUTS.keys():
        raise ValueError('Unexpected local-only resources')
    return keys


def local_resources(jar, provenance, java, classes, digest):
    """Generate the carrier's local-only PNGs from the verified client JAR using LocalPng."""
    require_client(jar, digest)
    results = {}
    with zipfile.ZipFile(jar) as archive:
        for target_name, expected in local_entries(provenance).items():
            member, layout_name = RESOURCE_INPUTS[target_name]
            raw = archive.read(TEXTURES + member)
            data = subprocess.check_output([java, '-Djava.awt.headless=true', '-cp', classes,
                                            'LocalPng', layout_name], input=raw)
            if digest(data) != expected:
                raise ValueError('Local resource digest mismatch')
            results[target_name] = data
    return results


def target(spec, provenance, client, server):
    """Verify that a guard's production artifact name and digest agree across metadata, client, and server."""
    name = provenance['productionArtifact']
    checksum = provenance['productionSha256']
    if (PurePosixPath(name).name != name or any(c in name for c in '\\:\0')
            or not name.endswith('.jar') or spec['artifact'] != name[:-4] + '-public.jar'
            or client.get('overrides/mods/' + name, [None])[0] != checksum or server.get(name) != checksum):
        raise ValueError('Guard target is not identical on both sides')
    return name, checksum


def layout(spec):
    """Validate guard entry names and return the ordered member list with implicit directory entries."""
    files = [MANIFEST] + sorted(spec['classes']) + sorted(spec['resources'], key=lambda s: ('/' in s, s))
    result = {}
    for name in files + spec['packageNotices']:
        path = PurePosixPath(name)
        if (not path.parts or path.is_absolute() or '..' in path.parts or path.as_posix() != name
                or any(c in name for c in '\\:\0')):
            raise ValueError('Unexpected guard entry')
    if len(set(files + spec['packageNotices'])) != len(files) + len(spec['packageNotices']):
        raise ValueError('Duplicate guard entry')
    for name in files:
        for folder in reversed(PurePosixPath(name).parents):
            if folder.parts:
                result[str(folder) + '/'] = None
        result[name] = None
    return list(result)


def audit_entries(entries, spec):
    """Ensure a public guard archive contains exactly the expected entries plus packaged notices."""
    expected = [name for name in layout(spec) if not name.endswith('/')] + spec['packageNotices']
    if sorted(entries) != sorted(expected):
        raise ValueError('Unexpected contents or missing notices in public guard')


def normalized(name, data):
    """Normalize text line endings for deterministic guard archives, with a CRLF model override."""
    if name == 'assets/minecraft/models/item/netherite_horse_armor.json':
        return data.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
    return data.replace(b'\r\n', b'\n') if name.endswith(('.json', '.toml')) else data


def deflate(java, classes, contents):
    """Deflate member contents with the JDK helper and verify each raw stream round-trips."""
    # Python distributions using zlib-ng produce different compressed byte sequences.
    request = struct.pack('>I', len(contents)) + b''.join(struct.pack('>I', len(data)) + data for data in contents)
    output = io.BytesIO(subprocess.check_output([java, '-cp', classes, 'GuardDeflate'], input=request))
    for data in contents:
        length, = struct.unpack('>I', output.read(4))
        block = output.read(length)
        if len(block) != length or zlib.decompress(block, -15) != data:
            raise ValueError('Invalid JDK compression output')
        yield block
    if output.read(1):
        raise ValueError('Unexpected trailing compression output')


def pack(names, contents, compressed, stamps=None):
    """Small ZIP32 archives with Gradle's UTF-8 flags, permissions and DOS timestamps."""
    output = io.BytesIO()
    central = []
    if stamps is None:
        stamps = [(1980, 2, 1, 0, 0, 0)] * len(names)
    for name, data, block, stamp in zip(names, contents, compressed, stamps, strict=True):
        year, month, day, hour, minute, second = stamp
        clock = (hour << 11) | (minute << 5) | (second >> 1)
        date = ((year - 1980) << 9) | (month << 5) | day
        position = output.tell()
        path = name.encode('utf8')
        mode = (0o40755 << 16) | 16 if name.endswith('/') else 0o100644 << 16
        header = struct.pack('<5H3I2H', 20, 0x800, 8, clock, date, zlib.crc32(data),
                             len(block), len(data), len(path), 0)
        output.write(b'PK\x03\x04' + header + path + block)
        central.append(b'PK\x01\x02' + struct.pack('<H', 0x314) + header
                       + struct.pack('<HHHII', 0, 0, 0, mode, position) + path)
    offset = output.tell()
    for record in central:
        output.write(record)
    output.write(struct.pack('<I4H2IH', 0x06054b50, 0, 0, len(central), len(central),
                             output.tell() - offset, offset, 0))
    return output.getvalue()


def build_guards(args, root, sources, client, server, available, digest):
    """Build, normalize, and verify each shared guard archive, yielding final JAR paths."""
    if not args.java_home or not args.sdk or not args.guard_sdk.is_dir():
        raise ValueError('--guard-sdk requires a directory, --sdk and --java-home')
    work = root / 'guard-builds'
    work.mkdir()
    api = work / 'api'
    api.mkdir()
    # Reuse the verified CC:Tweaked download, irrespective of its name in the cache.
    cc = json.loads((sources / MODULES[0] / 'dependencies.lock.json').read_bytes())
    dep, = (v for v in cc['classpath'] if v['fileName'].startswith('cc-tweaked-'))
    if dep['sha256'] in available:
        name = dep['fileName']
        if PurePosixPath(name).name != name or any(c in name for c in '\\:\0') or server.get(name) != dep['sha256']:
            raise ValueError('Unexpected CC:Tweaked dependency')
        shutil.copyfile(available[dep['sha256']], api / name)
    suffix = '.exe' if os.name == 'nt' else ''
    javac, java = [args.java_home.resolve() / 'bin' / (k + suffix) for k in ('javac', 'java')]
    subprocess.run([javac, '--release', '21', '-proc:none', '-d', work,
                    Path(__file__).with_name('GuardDeflate.java')], check=True)
    modules = MODULES
    if args.carrier_client:
        subprocess.run([javac, '--release', '21', '-proc:none', '-d', work,
                        Path(__file__).with_name('LocalPng.java')], check=True)
        modules += (CARRIER,)
    for slug in modules:
        module = sources / slug
        spec = json.loads((module / 'module.json').read_bytes())
        provenance = json.loads((module / 'PROVENANCE.json').read_bytes())
        name, expected = target(spec, provenance, client, server)
        supplied = {}
        if slug == CARRIER:
            supplied = local_resources(args.carrier_client, provenance, java, work, digest)
        names = layout(dict(spec, resources=spec['resources'] + list(supplied)))
        stage = work / slug
        subprocess.run([sys.executable, '-B', module / 'build.py', '--sdk', args.sdk,
                        '--dependency-dir', args.guard_sdk, '--dependency-dir', api,
                        '--jdk', args.java_home, '--output', stage], check=True)
        with zipfile.ZipFile(stage / spec['artifact']) as public:
            audit_entries(public.namelist(), spec)
            # Retain the full public JAR and carry all attribution alongside both file trees.
            for notice in spec['packageNotices']:
                text = public.read(notice)
                if not text or text != (module / notice).read_bytes():
                    raise ValueError('Unexpected license content')
                for side in ('client', 'server'):
                    path = root / side / 'notices' / slug / notice
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(text)
            contents = []
            for member in names:
                if member.endswith('/'):
                    contents.append(b'')
                elif member in supplied:
                    contents.append(supplied[member])
                else:
                    contents.append(normalized(member, public.read(member)))
        data = pack(names, contents, deflate(java, work, contents))
        if digest(data) != expected:
            raise ValueError('Historical guard digest mismatch for ' + slug)
        result = stage / name
        result.write_bytes(data)
        yield result
