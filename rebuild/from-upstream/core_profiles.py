"""Generate both historical C6C mixin selections from the pinned upstream archive."""
import copy
import json
import zipfile
from reproduce import check, digest

ORIGINAL = 'ba68dedf1c92b841d608f2f1ae37f1030c42cc06802f253dc0c7a94c860e0541'
SERVER = 'c6c-1.2.7.0-motiquies-server-candidate.jar'
CLIENT = 'c6c-1.2.7.0-motiquies-menu-candidate.3.jar'
REVIVAL = {'hardcore_revival.CommonHooksMixin', 'hardcore_revival.HardcoreRevivalMixin'}
MENU = {'BrandingControlMixin', 'UI.TitleScreenMixin', 'UI.LogoRendererMixin'}
CONFIG = 'c6c.mixins.json'
LANG = {'assets/minecraft/lang/' + k + '.json' for k in ('en_us', 'zh_cn')}
OMIT = LANG | {'assets/minecraft/textures/gui/title/' + k + '.png'
               for k in ('edition', 'minecraft', 'background/panorama_overlay')}


def select(config, disabled):
    """Remove named mixins from every C6C mixin group and fail unless exactly the expected ones were present."""
    result = dict(config)
    found = []
    for group in ('mixins', 'client', 'server'):
        if group in config:
            found.extend(item for item in config[group] if item in disabled)
            result[group] = [item for item in config[group] if item not in disabled]
    check(sorted(found) == sorted(disabled), 'unexpected C6C mixin selection')
    return result


def build(root, files, sources, available):
    """Yield verified server and client C6C JARs derived from the original archive, if available."""
    if ORIGINAL not in available:
        return
    src = available[ORIGINAL]
    check(digest(src) == ORIGINAL, 'wrong C6C input')
    with zipfile.ZipFile(src) as original:
        keys = set(original.namelist())
        check(len(keys) == len(original.namelist()) and OMIT <= keys, 'wrong C6C layout')
        # Reject signed inputs so signatures cannot become stale after rewriting mixin configs.
        check(not any(k.upper().endswith(('.RSA', '.SF', '.DSA', '.EC')) for k in keys), 'signed input')
        check(all(set(json.loads(original.read(k))) == {'menu.online'} for k in LANG), 'other menu translations')
        shared = select(json.loads(original.read(CONFIG)), REVIVAL)
        for name, config, skip, expected in [
            (SERVER, shared, set(), sources['server'][SERVER]),
            (CLIENT, select(shared, MENU), OMIT, files['overrides/mods/' + CLIENT][0]),
        ]:
            target = root / name
            with zipfile.ZipFile(target, 'x') as archive:
                archive.comment = original.comment
                for member in original.infolist():
                    if member.filename in skip:
                        continue
                    raw = ((json.dumps(config, indent=2) + '\n').encode()
                           if member.filename == CONFIG else original.read(member))
                    archive.writestr(copy.copy(member), raw)
            check(digest(target) == expected, 'C6C archive differs: ' + name)
            yield target
