"""Generate the two public RC3 gameplay overrides and client profile defaults."""
import json
from pathlib import Path


def cobalt():
    """Return the cobalt dust stonecutting recipe guarded by a non-empty tag condition."""
    # A missing tag must leave the compatibility recipe inactive.
    tag = 'c:ingots/cobalt'
    guard = [{'type': 'neoforge:not', 'value': {'type': 'neoforge:tag_empty', 'tag': tag}}]
    body = dict(type='minecraft:stonecutting', ingredient=dict(tag=tag),
                result=dict(count=1, id='ultramarine:cobalt_dust'))
    # Original insertion had a lone LF before the guard.
    return ('{\n  "neoforge:conditions": ' + json.dumps(guard, separators=(',', ':')) +
            ',\r\n' + json.dumps(body, indent=2)[2:].replace('\n', '\r\n'))


def vitality():
    """Return the shaped recipe for the Blade of Vitality."""
    materials = dict(E='l2complements:eternium_ingot', M='l2hostility:miracle_ingot',
                     C='bhc:soul_heart_crystal', B='bhc:blue_heart_canister')
    keys = ',\n'.join('    ' + json.dumps(k) + ': ' + json.dumps(dict(item=v))
                       for k, v in materials.items())
    result = dict(id='bhc:blade_of_vitality', count=1)
    return ('{\n  "type": "minecraft:crafting_shaped",\n  "category": "equipment",\n'
            '  "pattern": [" E ", "MCM", " B "],\n  "key": {\n' + keys +
            '\n  },\n  "result": ' + json.dumps(result) + '\n}\n')


def generated():
    """Return all generated config, recipe, and release-text overrides keyed by pack-relative path."""
    tt = ('enabled block-entity-acceleration block-breaking-acceleration potion-effect-acceleration '
          'fluid-acceleration pickup-acceleration eating-acceleration portal-acceleration '
          'sleeping-acceleration server-watchdog time-acceleration bow-acceleration '
          'crossbow-acceleration random-tickspeed-acceleration mob-timer-acceleration '
          'tnt-acceleration vanilla-lagback automatic-updater')
    profile = 'pack:file/polaris动作优化1.4.zip'
    mix = {'kind:sword': profile, 'kind:empty_hand': profile, 'kind:axe': 'pack:punchy:punchy'}
    prefs = {
        'tt20/config.json': json.dumps({k: k not in {'block-entity-acceleration', 'tnt-acceleration'}
                                       for k in tt.split()}, indent=2),
        'punchy/mix_profiles/mix_profile.json': json.dumps(
            dict(animationPackSelections=mix, animationPackTypeSelections={}, mixSpecificForceOverride={}),
            indent=2, ensure_ascii=False),
        'fancymenu/custom_gui_screens.txt': 'type = custom_gui_screens\n\noverridden_screens {\n}\n\n',
        'fancymenu/legacy_checklist.txt': "##[legacy]\n\nB:custom_guis_ported = 'true';",
        'fancymenu/layout_editor/widgets/element_layer_control.lewidget':
            'type = layout_editor_widget_settings\n\nsettings {\n  offset_x = -212.0\n  offset_y = 0.0\n'
            '  inner_width = 200.0\n  inner_height = 300.0\n  snapping_side = top-right\n'
            '  expanded = true\n  visible = true\n}\n\n',
        'libjf_translate_v1.json5': '{\n    // Valid: [Google, LibreTranslate, Noop]\n'
                                  '    translationService: "Google",\n    libreTranslateHost: null\n}',
        'zstdnet-client.toml': '#zstd compression level for client->server stream\r\n'
                               '# Default: 3\r\n# Range: 1 ~ 22\r\nlevel = 3\r\n',
    }
    files = {'overrides/config/' + k: v.encode() for k, v in prefs.items()}
    files['overrides/resourcepacks/HyperPunchy-v2.5+.zip.rpo'] = (
        b'{\n    CamShake: false,\n    PVPMode: false\n}')
    files['overrides/kubejs/data/ultramarine/recipe/cobalt_dust_compat.json'] = cobalt().encode()
    files['overrides/kubejs/data/motiquies/recipe/blade_of_vitality.json'] = vitality().encode()
    notes = Path(__file__).with_name('release-text')
    for name, source in [('上游版本', 'sources'), ('署名与来源', 'credits'), ('安装及动作资源包说明', 'install')]:
        text = (notes / (source + '.txt')).read_text(encoding='utf-8')
        files[name + '.txt'] = text.encode('utf-8-sig' if source == 'credits' else 'utf-8')
    return files
