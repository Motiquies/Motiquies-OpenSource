"""Convert pinned, locally supplied upstream configuration templates. No player profile access."""
import hashlib
import json
import tomllib
import zipfile

BASE = 'overrides/config/'
CC = BASE + 'computercraft-server.toml'
CONTROLS = BASE + 'createtweakedcontrollers-client.toml'
RADAR = BASE + 'xaero/minimap/profiles/entity_radar_categories/default.cfg.json'
JEI_CONFIG = BASE + 'jei/jei-client.ini'
JEI_DEBUG = BASE + 'jei/jei-debug.ini'
JEI = '31890ccbaf93cf90e2816b8f7cfb5a1340fe20bd8a1680a84e0050f7e07769bd'
TEMPLATES = {CC, CONTROLS, RADAR, JEI_CONFIG, JEI_DEBUG}


def reformat(name, data):
    """Return a historical config template with only its original formatting or ordering differences."""
    if name == CONTROLS:
        old = b'config_button_main_menu_row = 2'
        if data.count(old) != 1:
            raise ValueError('unexpected controller setting')
        return data.replace(old, b'config_button_main_menu_row = 0')
    lines = data.splitlines(keepends=True)
    if name == RADAR:
        lines[24], lines[25] = lines[25], lines[24]
        output = b''.join(lines)
        if json.loads(data) != json.loads(output):
            raise ValueError('changed radar values')
        return output
    if name != CC:
        raise ValueError('unexpected configuration')
    # Only the iteration order changed. Keep HTTP rules in exactly their original order.
    order = [(22, 25), (10, 18), (0, 4), (18, 22), (4, 10), (25, 38), (44, 51), (38, 44),
             (51, 58), (162, 164), (170, 178), (164, 166), (178, 182), (186, 197), (166, 170),
             (182, 186), (197, 200), (206, 210), (200, 202), (210, 213), (202, 206), (213, 218),
             (229, 240), (218, 229), (240, 250), (161, 162), (58, 60), (66, 76), (60, 66),
             (87, 95), (100, 104), (98, 100), (95, 98), (76, 87), (104, 161)]
    if sorted(i for start, end in order for i in range(start, end)) != list(range(len(lines))):
        raise ValueError('unexpected CC template length')
    output = b''.join(line for start, end in order for line in lines[start:end])
    if tomllib.loads(data.decode()) != tomllib.loads(output.decode()):
        raise ValueError('CC values changed')
    return output


def jei(name, data, language):
    """Rebuild a historical JEI client/debug INI using the pinned language map for option descriptions."""
    lines = data.decode().splitlines()
    prefixes = [v.split('：', 1)[0] + '：' for v in lines[1:5]]

    def option(path, value='true', choices='true, false'):
        """Render localized JEI option lines matching the legacy template layout."""
        key = 'jei.config.' + path
        parts = (language[key], language[key + '.description'], '[' + choices + ']', value)
        return [a + b for a, b in zip(prefixes, parts, strict=True)] + [
            '\t' + path.split('.')[-1] + ' = ' + value]

    def layout(section):
        """Render the layout and navigation option blocks for one JEI panel section."""
        prefix = 'client.' + section
        return option(prefix + '.layoutMode', 'RECTANGULAR', 'RECTANGULAR, MAXIMIZE_AVAILABLE_SPACE') + [
            ''] + option(prefix + '.navigationMode', 'PAGED', 'PAGED, SCROLLING, SMOOTH_SCROLLING')

    if name == JEI_CONFIG:
        lines[72] = '\tshowCreativeTabNamesEnabled = true'
        lines[90] = '\tenableRecipesGuiIngredientsSummary = true'
        lines[276] = lines[314] = '\tnavigationVisibility = ENABLED'
        lines[322:] = layout('bookmarkList') + ['', '']
        lines[283:283] = [''] + layout('ingredientList')
        lines[47:47] = option('client.bookmarks.bookmarkOutputAsRecipe') + ['']
        lines[12:12] = [''] + option('client.appearance.toastReflowEnabled')
    elif name == JEI_DEBUG:
        del lines[25:37]
        lines[1:6] = option('debug.debug.debugIngredientsEnabled', 'false')
    else:
        raise ValueError('unexpected JEI template')
    return ('\r\n'.join(lines) + '\r\n').encode()


def convert(templates, available, files):
    """Convert all available templates, verify each digest, and return them keyed by pack path."""
    language = None
    result = {}
    for name, data in templates.items():
        if name in (JEI_DEBUG, JEI_CONFIG):
            if JEI not in available:
                continue
            if language is None:
                with available[JEI].open('rb') as jar:
                    if hashlib.file_digest(jar, 'sha256').hexdigest() != JEI:
                        raise ValueError('unexpected JEI dependency')
                    jar.seek(0)
                    with zipfile.ZipFile(jar) as archive:
                        language = json.loads(archive.read('assets/jei/lang/zh_cn.json'))
            restored = jei(name, data, language)
        else:
            restored = reformat(name, data)
        if hashlib.sha256(restored).hexdigest() != files[name][0]:
            raise ValueError('incorrect historical setting: ' + name)
        result[name] = restored
    return result
