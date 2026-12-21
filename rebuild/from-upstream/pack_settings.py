"""Generate RC3 installation defaults and transform upstream configuration locally."""
import json

BASE = 'overrides/config/'


def client_defaults():
    """Return generated client mod configuration defaults keyed by pack-relative path."""
    values = {
        'barched': dict(camelHuskSpawnChance=10, zombifiedPiglinSpearSpawnChance=5,
                        piglinOverrideSpearSpawnChance=0, zombieOverrideSpearSpawnChance=0),
        'byepregen': dict(enablePlacedFeatureMixin=True, enableFastTickChunks=True,
                           enableArenaPalette=True, enableServerRuntimeArenaPalette=True,
                           enableClientArenaPalette=False, enableClientOptimizations=True,
                           enableGcFreeWorldgenSave=True, enableYALightEngine=False),
        'continuity': dict(connected_textures=True, emissive_textures=True,
                           custom_block_layers=True, use_manual_culling=True),
        'create_dynamic_blocking': dict(enabled=True, maxScanDistance=128.0, slowdownDistance=60.0,
                                        emergencyStopDistance=30.0, finalStopDistance=5.0, debugLogging=False),
        'cubes_without_borders': dict(fullscreenMode='OFF', preferredFullscreenMode='BORDERLESS',
                                      fullscreenType='minecraft:default', borderlessFullscreenType='windows:windowed',
                                      preferredMonitor='0,0,1920,1080'),
    }
    toggle = dict(enabled=True, hotkey=dict(keys=''))
    values['malilib'] = dict(
        Generic=dict(ignoredKeys=dict(keys=''), openGuiConfigs=dict(keys='A,C'), actionbarHudTicks=60,
                     inGameMessageTimeout=5.0, enableConfigSwitcher=toggle, renderTransparencyFix=toggle,
                     realmsCommonConfig=True),
        Debug=dict.fromkeys(('debugMessages', 'configElementDebug', 'inputCancellationDebugging',
                             'keybindDebugging', 'keybindDebuggingIngame', 'mouseScrollDebug',
                             'printTranslationKeys'), False))
    return {BASE + k + '.json': json.dumps(v, indent=2).encode() for k, v in values.items()}


def attribute(raw, low, high):
    """Fill an AttributeFix template's min/max values and keep the Java-style exponent format."""
    data = json.loads(raw)
    if data['modify_range']['value'] is not False or data['modify_range']['//default'] is not False:
        raise ValueError('Unexpected AttributeFix template')
    for name, value in [('min', low), ('max', high)]:
        data[name]['//default'] = data[name]['value'] = value
    # Match the Java serializer's exponent format for waypoint limits.
    return json.dumps(data, indent=2).replace(': 60000000.0', ': 6.0E7').encode()


def pack_settings(upstream):
    """Combine generated defaults with targeted edits read from the upstream archive."""
    result = client_defaults()
    prefix = BASE + 'attributefix/'
    template = upstream.read(prefix + 'apothic_attributes/armor_pierce.json')
    for name, limits in {
        'miapi/generic.elytra_glide_efficiency': (-1024.0, 100.0),
        'miapi/generic.elytra_turn_efficiency': (-1024.0, 100.0),
        'miapi/generic.player_item_use_speed': (-1.0, 0.0),
        'minecraft/waypoint_receive_range': (0.0, 60000000.0),
        'minecraft/waypoint_transmit_range': (0.0, 60000000.0),
    }.items():
        result[prefix + name + '.json'] = attribute(template, *limits)
    key = BASE + 'flywheel-client.toml'
    result[key] = upstream.read(key).replace(b'# Range: -1 ~ 32', b'# Range: -1 ~ 24')
    key = BASE + 'irons_spellbooks-server.toml'
    lines = upstream.read(key).splitlines(keepends=True)
    tyros, = (i for i, line in enumerate(lines) if line.strip().startswith(b'tyrosOminousEnabled ='))
    if not tyros or not lines[tyros - 1].strip().startswith(b'#[Experimental]'):
        raise ValueError('Unexpected spellbook setting')
    del lines[tyros - 1:tyros + 1]
    result[key] = b''.join(lines).replace(b'#[Deprecated] Whether or not casting', b'#Whether or not casting')
    key = BASE + 'modernfix-mixins.properties'
    lines = upstream.read(key).splitlines(keepends=True)
    note = next(line for line in lines if line.startswith(b'#  mixin.bugfix.chunk_deadlock='))
    for index, line in enumerate(lines):
        if line.startswith(b'#  mixin.perf.cache_strongholds='):
            lines[index] = note.replace(b'bugfix.chunk_deadlock', b'perf.cache_strongholds')
        if line.startswith(b'mixin.perf.dynamic_resources='):
            lines.insert(index, b'mixin.feature.branding=false\n')
            break
    result[key] = b''.join(lines)
    return result
