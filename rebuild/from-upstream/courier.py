"""Optional-dependency condition for a caller's original 2.3.0 downloaded from file 8127223."""
import copy
import json
import zipfile

from reproduce import check, digest

ORIGINAL = '76e728a765ee04a53e566eda6b302a05ff855965dcf0230cc33f3dd2c1836e8b'
FILE = 'cmpackagecouriers-neoforge-2.3.0.jar'
MEMBER = 'data/cmpackagecouriers/recipe/deploying/jar_plane.json'
BEFORE = 'a7f8baddb70e4e5fdac9887e1b537b02ad2e3fb9741604afc82994175c8d1619'


def conditional(body):
    """Prepend a mod_loaded condition for create_factory_logistics to a recipe body."""
    check(isinstance(body, dict) and 'neoforge:conditions' not in body, 'unexpected recipe condition')
    dependency = {'type': 'neoforge:mod_loaded', 'modid': 'create_factory_logistics'}
    return {'neoforge:conditions': [dependency], **body}


def rebuild(original, root, files, server):
    """Repackage the pinned courier mod with the guarded jar-plane recipe and return the new JAR."""
    expected = files['overrides/mods/' + FILE][0]
    check(expected == server[FILE] and expected != ORIGINAL, 'inconsistent courier targets')
    check(digest(original) == ORIGINAL, 'unexpected original courier mod')
    stage = root / 'courier-build'
    stage.mkdir()
    target = stage / FILE
    with zipfile.ZipFile(original) as src:
        check(len(src.namelist()) == len(set(src.namelist())) == 139 and MEMBER in src.namelist(),
              'invalid courier mod archive')
        with zipfile.ZipFile(target, 'x') as dst:
            for entry in src.infolist():
                body = src.read(entry)
                if entry.filename == MEMBER:
                    check(digest(body) == BEFORE, 'unknown original recipe')
                    body = (json.dumps(conditional(json.loads(body)), ensure_ascii=False, indent=2) + '\n').encode()
                dst.writestr(copy.copy(entry), body, compresslevel=6)
    check(digest(target) == expected, 'wrong conditional courier JAR')
    return target
