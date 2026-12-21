"""Local-only archive transformations using pinned inputs. Preserve notices beside historical targets."""
import copy
import json
import shutil
import subprocess
import sys
import zipfile

from reproduce import ROOT, check, digest

WAND = ROOT / 'modules/wand-toms-null-guard'
WAND_LOCK = json.loads((WAND / 'dependencies.lock.json').read_bytes())
WAND_SHA = WAND_LOCK['originalJarSha256']
WAND_TARGET = 'constructionwand-kots-1.21.1-2.16.9-toms-null-guard.1.jar'
HANDLER = 'dev/polaris_light/constructionwand/containers/handlers/HandlerAdvWirelessTerminal.class'
MAID_SHA = 'cc80278a000b3c7abb91ac923bfebacc60afc7cc7e605d0a63e6eb75373c98a0'
MAID_TARGET = 'maid_restaurant-0.2.9+motiquies-metadata.1.jar'
META = 'META-INF/neoforge.mods.toml'


def maid_metadata(body):
    """Replace Gradle placeholders in the restaurant mod metadata with historical literals."""
    check(digest(body) == '9b7751f174418e9f8d7f94693ed757efffbbb3b0f35fb576663b044c855ca906',
          'unexpected original restaurant metadata')
    for old, new in ((b'${loader_version_range}', b'[1,)'),
                     (b'version="0.2.9"', b'version="0.2.9+motiquies.metadata.1"'),
                     (b'${neo_version}', b'21.1.217'),
                     (b'${minecraft_version_range}', b'[1.21.1]')):
        check(body.count(old) == 1, 'ambiguous restaurant metadata')
        body = body.replace(old, new)
    return body


def transform(original, expected, path, count, key, patch):
    """Copy a verified ZIP replacing one member with patched bytes, preserving entry metadata."""
    check(digest(original) == expected, 'unknown archive')
    with zipfile.ZipFile(original) as source:
        check(len(source.namelist()) == len(set(source.namelist())) == count
              and key in source.namelist(), 'missing or duplicate member')
        with zipfile.ZipFile(path, 'x') as output:
            for item in source.infolist():
                body = source.read(item)
                data = patch(body) if item.filename == key else body
                output.writestr(copy.copy(item), data, compresslevel=6)
    return path


def build_one(original, spec, root, files, server, patch):
    """Rebuild and verify one overlay target from an original archive and member patch."""
    key, filename, size, member = spec
    target = root / 'verified-overlays' / filename
    expected = files['overrides/mods/' + filename][0]
    check(server[filename] == expected and expected != key, 'inconsistent overlay targets')
    target.parent.mkdir(exist_ok=True)
    transform(original, key, target, size, member, patch)
    check(digest(target) == expected, 'incorrect rebuilt overlay')
    return target


def build(args, root, files, server, available):
    """Yield the optional maid metadata and Construction Wand overlays when inputs are present."""
    if MAID_SHA in available:
        spec = (MAID_SHA, MAID_TARGET, 289, META)
        yield build_one(available[MAID_SHA], spec, root, files, server, maid_metadata)
    sdk = args.wand_sdk or args.map_sdk
    if args.wand_sdk:
        check(WAND_SHA in available and args.java_home, '--wand-sdk needs original file 8317049 and --java-home')
    if not (WAND_SHA in available and args.java_home and sdk):
        return
    if not args.wand_sdk and not all((sdk / e['path']).is_file() for e in WAND_LOCK['classpath']):
        return
    check(not sys.flags.optimize, 'construction wand bytecode assertions must be enabled')
    original = available[WAND_SHA]
    check(digest(original) == WAND_SHA, 'unexpected wand original')
    work = root / 'wand-reference'
    subprocess.run([sys.executable, '-B', WAND / 'build.py', '--base', original,
                    '--output', work, '--sdk-root', sdk, '--java-home', args.java_home], check=True)
    with zipfile.ZipFile(work / WAND_TARGET) as tested:
        handler = tested.read(HANDLER)
        check(digest(handler) == '0cd6229eb91f5cda419b67ffd623dd09a098d0c65dbfd9e4a5b0e61572e2548f',
              'unexpected guarded handler')
        for side in ['client', 'server']:
            location = root / side / 'notices' / 'wand-toms-null-guard'
            location.mkdir(parents=True)
            for name in ('LICENSE', 'LICENSE-UPSTREAM-ConstructionWand.txt', 'NOTICE.md'):
                check(tested.read('META-INF/motiquies/' + name) == (WAND / name).read_bytes(),
                      'unexpected license or attribution')
                shutil.copyfile(WAND / name, location / name)
    spec = (WAND_SHA, WAND_TARGET, 182, HANDLER)
    yield build_one(original, spec, root, files, server, lambda _: handler)
