"""Generate original biome-themed camp templates and 1.21.1 worldgen data."""

import gzip
import json
from pathlib import Path
from struct import pack
from zlib import compress, crc32


ROOT = Path(__file__).resolve().parents[1] / 'src/generated/camps'
MOD = 'motiquies_wilderness'
DATA = ROOT / f'data/{MOD}'
BIOMES = (
    ('meadow', 'oak', 'white', 'cobblestone'),
    ('cherry_grove', 'cherry', 'pink', 'stone'),
    ('forest', 'oak', 'green', 'cobblestone'),
    ('birch_forest', 'birch', 'white', 'cobblestone'),
    ('old_growth_birch_forest', 'birch', 'yellow', 'mossy_cobblestone'),
    ('flower_forest', 'oak', 'magenta', 'mossy_cobblestone'),
    ('windswept_forest', 'spruce', 'gray', 'stone'),
    ('dappled_forest', f'{MOD}:poplar', 'orange', 'cobblestone'),
    ('taiga', 'spruce', 'brown', 'mossy_cobblestone'),
    ('snowy_taiga', 'spruce', 'light_blue', 'stone'),
    ('old_growth_spruce_taiga', 'spruce', 'brown', 'cobblestone'),
    ('old_growth_pine_taiga', 'spruce', 'green', 'mossy_cobblestone'),
    ('sparse_jungle', 'jungle', 'lime', 'mossy_cobblestone'),
    ('bamboo_jungle', 'bamboo', 'lime', 'mossy_cobblestone'),
    ('swamp', 'oak', 'dark_green', 'mud_bricks'),
    ('savanna', 'acacia', 'yellow', 'sandstone'),
    ('wooded_badlands', 'dark_oak', 'red', 'red_sandstone'),
    ('pale_garden', 'pale_oak', 'light_gray', 'stone'),
)
CAMP_MAPS = ('bamboo_jungle', 'cherry_grove', 'birch_forest', 'dappled_forest', 'flower_forest',
             'pale_garden', 'swamp', 'windswept_forest')
OTHER_MAPS = {
    'ancient_city': ['minecraft:ancient_city'], 'trial_chambers': ['minecraft:trial_chambers'],
    'mineshaft': ['minecraft:mineshaft', 'minecraft:mineshaft_mesa'], 'desert_pyramid': ['minecraft:desert_pyramid'],
    'jungle_pyramid': ['minecraft:jungle_pyramid'], 'ocean_ruin_warm': ['minecraft:ocean_ruin_warm'],
    'mansion': ['minecraft:mansion'],
}
MAP_KINDS = {
    'abandoned_camp': ('Abandoned Camp Map', '废弃营地地图'),
    'ancient_city': ('Buried Ancient City Map', '远古城市地图'),
    'trial_chambers': ('Buried Trial Chambers Map', '试炼密室地图'),
    'mineshaft': ('Buried Mineshaft Map', '废弃矿井地图'),
    'desert_pyramid': ('Desert Pyramid Map', '沙漠神殿地图'),
    'jungle_pyramid': ('Jungle Pyramid Map', '丛林神庙地图'),
    'ocean_ruin_warm': ('Warm Ocean Ruins Map', '暖水海底废墟地图'),
    'mansion': ('Woodland Mansion Map', '林地府邸地图'),
    'monument': ('Ocean Monument Map', '海底神殿地图'),
    'swamp_hut': ('Swamp Hut Map', '沼泽小屋地图'),
    'village_desert': ('Desert Village Map', '沙漠村庄地图'),
    'village_plains': ('Plains Village Map', '平原村庄地图'),
    'village_savanna': ('Savanna Village Map', '热带草原村庄地图'),
    'village_snowy': ('Snowy Village Map', '雪原村庄地图'),
    'village_taiga': ('Taiga Village Map', '针叶林村庄地图'),
    'buried_treasure': ('Buried Treasure Map', '藏宝图'),
}
MARKS = (
    ('.#.', '###', '#.#'), ('###', '#.#', '.#.'), ('###', '.#.', '###'), ('#.#', '###', '#.#'),
    ('.#.', '###', '###'), ('..#', '.##', '###'), ('###', '...', '###'), ('#.#', '###', '###'),
    ('.#.', '#.#', '.#.'), ('##.', '###', '.##'), ('###', '##.', '#..'), ('###', '###', '#.#'),
    ('.#.', '###', '.#.'), ('#.#', '.#.', '#.#'), ('..#', '###', '#..'), ('#.#', '.#.', '###'),
)
INK = ((135, 55, 24), (69, 60, 108), (27, 105, 97), (54, 56, 51),
       (145, 76, 30), (41, 95, 54), (32, 98, 128), (95, 57, 29),
       (41, 114, 98), (75, 91, 47), (150, 93, 36), (40, 92, 53),
       (137, 71, 43), (52, 92, 118), (61, 81, 53), (152, 45, 40))


def save(path, document):
    """Write pretty-printed UTF-8 JSON with a trailing newline."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def string(value):
    """Encode a big-endian NBT string with a 16-bit unsigned length prefix."""
    encoded = value.encode('utf-8')
    return pack('>H', len(encoded)) + encoded


def nbt_value(value):
    """Encode ints, strings, homogeneous lists, and compounds as (NBT tag, payload) pairs."""
    if isinstance(value, int):
        return 3, pack('>i', value)
    if isinstance(value, str):
        return 8, string(value)
    if isinstance(value, list):
        if not value:
            return 9, pack('>bi', 0, 0)
        entries = [nbt_value(entry) for entry in value]
        kind = entries[0][0]
        assert all(entry[0] == kind for entry in entries)
        return 9, pack('>bi', kind, len(entries)) + b''.join(entry[1] for entry in entries)
    if isinstance(value, dict):
        payload = bytearray()
        for key, child in value.items():
            child_type, child_data = nbt_value(child)
            payload.extend(bytes([child_type]) + string(key) + child_data)
        return 10, bytes(payload) + b'\0'
    raise TypeError(value)


def write_marker(path, pixels, color):
    """Render a 16x16 RGBA map-marker PNG with a 3x3 pixel glyph scaled into the center."""
    def chunk(name, data):
        """Wrap PNG chunk content with its length and CRC32 checksum."""
        return pack('>I', len(data)) + name + data + pack('>I', crc32(name + data))

    rows = bytearray()
    # Marked glyph pixels (5..10 on both axes) map 3x3 characters into 2x2 pixel blocks.
    for y in range(16):
        rows.append(0)
        for x in range(16):
            if 5 <= x <= 10 and 5 <= y <= 10:
                marked = pixels[(y - 5) // 2][(x - 5) // 2] == '#'
                rows.extend((*color, 255) if marked else (0, 0, 0, 0))
            else:
                rows.extend((0, 0, 0, 0))
    header = pack('>IIBBBBB', 16, 16, 8, 6, 0, 0, 0)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Level-9 deflate keeps generated PNG bytes deterministic.
    path.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', header)
                     + chunk(b'IDAT', compress(rows, 9)) + chunk(b'IEND', b''))


def camp_template(wood, fabric, stone, index):
    """Build one abandoned-camp structure NBT with biome-specific wood, fabric, and stone."""
    palette = []
    blocks = {}

    def at(pos, name, props=None, loot=None):
        """Place a block state in the palette and record it with optional chest loot NBT."""
        state = {'Name': name if ':' in name else f'minecraft:{name}'}
        if props:
            state['Properties'] = props
        if state not in palette:
            palette.append(state)
        data = {'pos': list(pos), 'state': palette.index(state)}
        if loot:
            data['nbt'] = {'id': f'minecraft:{name}', 'LootTable': f'{MOD}:chests/{loot}'}
        blocks[pos] = data

    # The template starts at y=0 two blocks below the surface. Its footings occupy both lower layers.
    for x in range(1, 6):
        for z in range(1, 5):
            at((x, 0, z), stone)
            at((x, 1, z), stone if x in (1, 5) else f'{wood}_planks')
    for x in range(1, 6):
        for z in (1, 4):
            at((x, 4, z), f'{fabric}_wool')
        for z in (2, 3):
            at((x, 5, z), f'{fabric}_wool')
    fence = 'bamboo_fence' if wood == 'bamboo' else f'{wood}_fence'
    for x, z in ((1, 1), (5, 1), (1, 4), (5, 4)):
        for y in (2, 3):
            at((x, y, z), fence)
    at((2, 2, 3), 'chest', {'type': 'single', 'facing': 'north', 'waterlogged': 'false'}, 'abandoned_camp')
    at((4, 2, 3), 'barrel', {'facing': 'up', 'open': 'false'}, 'abandoned_camp_supplies')
    at((2, 2, 0), 'campfire', {'facing': 'north', 'lit': 'false', 'signal_fire': 'false', 'waterlogged': 'false'})
    at((5, 2, 3), 'hay_block', {'axis': 'x' if index % 2 else 'y'})
    if index % 3 == 1:
        at((0, 1, 4), stone)
        at((0, 2, 4), 'lantern', {'hanging': 'false', 'waterlogged': 'false'})
    elif index % 3 == 2:
        at((6, 1, 4), stone)
        at((6, 2, 4), 'hay_block', {'axis': 'z'})
    # Sort blocks by vertical layer then x/z to produce deterministic NBT ordering.
    model = {'DataVersion': 3955, 'size': [7, 6, 5], 'palette': palette,
             'blocks': sorted(blocks.values(), key=lambda data: (data['pos'][1], data['pos'][0], data['pos'][2])),
             'entities': []}
    # Fixed gzip mtime makes the structure template bytes reproducible.
    return gzip.compress(b'\x0a\x00\x00' + nbt_value(model)[1], mtime=0)


def structure_data(biome):
    """Return the abandoned-camp structure JSON for a biome."""
    return {'type': f'{MOD}:abandoned_camp', 'biomes': f'#{MOD}:has_structure/abandoned_camp/{biome}',
            'step': 'surface_structures', 'start_pool': f'{MOD}:abandoned_camp/{biome}',
            'spawn_overrides': {}, 'terrain_adaptation': 'beard_thin'}


def resource(name):
    """Return a vanilla item resource entry."""
    return {'type': 'minecraft:item', 'name': f'minecraft:{name}'}


def exploration(target, marker, kind):
    """Build a map item whose loot function queues a custom explorer-map destination."""
    return {**resource('map'), 'functions': [
        {'function': f'{MOD}:queue_explorer_map', 'destination': f'{MOD}:map_target/{target}',
         'decoration': f'minecraft:{marker}', 'zoom': 2, 'search_radius': 12, 'item': f'{MOD}:{kind}_map'},
    ]}


def main():
    """Generate camp structure templates, worldgen/tag/loot files, marker sprites, and labels."""
    structures = []
    for index, (biome, wood, fabric, stone) in enumerate(BIOMES):
        name = f'abandoned_camp_{biome}'
        # The addon's dappled forest lives in the mod namespace; all other biomes are vanilla.
        biome_id = f'{MOD}:{biome}' if biome == 'dappled_forest' else f'minecraft:{biome}'
        save(DATA / f'tags/worldgen/biome/has_structure/abandoned_camp/{biome}.json',
             {'values': [{'id': biome_id, 'required': False}]})
        if biome in CAMP_MAPS:
            save(DATA / f'tags/worldgen/structure/map_target/camp_{biome}.json', {'values': [f'{MOD}:{name}']})
        save(DATA / f'worldgen/structure/{name}.json', structure_data(biome))
        save(DATA / f'worldgen/template_pool/abandoned_camp/{biome}.json', {
            'fallback': 'minecraft:empty', 'elements': [{'weight': 1, 'element': {
                'element_type': 'minecraft:single_pool_element', 'location': f'{MOD}:abandoned_camp/{biome}',
                'processors': 'minecraft:empty', 'projection': 'rigid',
            }}],
        })
        template = DATA / f'structure/abandoned_camp/{biome}.nbt'
        template.parent.mkdir(parents=True, exist_ok=True)
        template.write_bytes(camp_template(wood, 'green' if fabric == 'dark_green' else fabric, stone, index))
        structures.append({'structure': f'{MOD}:{name}', 'weight': 1})

    save(DATA / 'worldgen/structure_set/abandoned_camps.json', {
        'structures': structures, 'placement': {'type': 'minecraft:random_spread', 'salt': 1489328531,
                                                 'spacing': 38, 'separation': 13},
    })
    for target, values in OTHER_MAPS.items():
        save(DATA / f'tags/worldgen/structure/map_target/{target}.json', {'values': values})
    # Map marker decorations: most targets use a red X, with dedicated icons where available.
    markers = {'mansion': 'mansion', 'trial_chambers': 'trial_chambers', 'ancient_city': 'red_x',
               'ocean_ruin_warm': 'monument'}
    maps = [exploration(f'camp_{biome}', 'target_point', 'abandoned_camp') for biome in CAMP_MAPS]
    maps.extend(exploration(kind, markers.get(kind, 'red_x'), kind) for kind in OTHER_MAPS)
    supplies = [resource(name) for name in ('bread', 'stick', 'rotten_flesh', 'charcoal', 'apple', 'string')]
    save(DATA / 'loot_table/chests/abandoned_camp.json', {
        'type': 'minecraft:chest', 'pools': [
            {'rolls': 2, 'entries': supplies},
            {'rolls': 1, 'conditions': [{'condition': 'minecraft:random_chance', 'chance': 0.33}], 'entries': maps},
        ],
    })
    save(DATA / 'loot_table/chests/abandoned_camp_supplies.json', {
        'type': 'minecraft:chest', 'pools': [{'rolls': 3, 'entries': supplies}],
    })
    # Emit English and Chinese localization from the parallel label tuples.
    for lang, index in (('en_us', 0), ('zh_cn', 1)):
        labels = {
            f'item.{MOD}.{key}_map': words[index] for key, words in MAP_KINDS.items()
        }
        labels[f'item.{MOD}.explorer_map.searching'] = ('Finding destination…', '正在查找目的地…')[index]
        labels[f'item.{MOD}.explorer_map.no_destination'] = ('No destination found nearby', '附近未找到目的地')[index]
        save(ROOT / f'assets/{MOD}/lang/{lang}.json', labels)
    # Each map kind gets a marker model and a matching 3x3 glyph PNG in its ink color.
    for key, mark, ink in zip(MAP_KINDS, MARKS, INK, strict=True):
        save(ROOT / f'assets/{MOD}/models/item/{key}_map.json', {
            'parent': f'{MOD}:item/explorer_map', 'textures': {'layer1': f'{MOD}:item/map_marker/{key}'},
        })
        write_marker(ROOT / f'assets/{MOD}/textures/item/map_marker/{key}.png', mark, ink)
    save(ROOT / f'assets/{MOD}/models/item/explorer_map.json', {
        'parent': 'minecraft:item/generated', 'textures': {'layer0': 'minecraft:item/map'},
    })
    save(DATA / 'recipe/clone_explorer_map.json', {'type': f'{MOD}:clone_explorer_map', 'category': 'misc'})


if __name__ == '__main__':
    main()
