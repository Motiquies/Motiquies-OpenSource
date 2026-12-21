"""Build the forest data and original pixel textures for the 1.21.1 port."""

from itertools import combinations_with_replacement
import json
from pathlib import Path
from random import Random
import struct
import zlib


MOD = 'motiquies_wilderness'
ROOT = Path(__file__).resolve().parents[1] / 'src/generated/nature'
ASSETS = f'assets/{MOD}'
DATA = f'data/{MOD}'
VANILLA = 'data/minecraft'
FOREST = f'{MOD}:dappled_forest'


def write(path, document):
    """Write pretty-printed UTF-8 JSON with a trailing newline under the generated root."""
    output = ROOT / path
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(document, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def png(name, sample, folder='block'):
    """Write a deterministic 16x16 RGBA PNG using a name-seeded pixel sampler."""
    random = Random(name)
    lines = bytearray()
    # Prefix each scanline with filter type 0 before sampling its 16 RGBA pixels.
    for y in range(16):
        lines.append(0)
        for x in range(16):
            lines.extend(sample(x, y, random))

    def chunk(kind, contents):
        """Wrap PNG chunk content with its length and CRC32 checksum."""
        return (struct.pack('>I', len(contents)) + kind + contents
                + struct.pack('>I', zlib.crc32(kind + contents)))

    output = ROOT / ASSETS / 'textures' / folder / f'{name}.png'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 16, 16, 8, 6, 0, 0, 0))
                       + chunk(b'IDAT', zlib.compress(lines)) + chunk(b'IEND', b''))


def shrub_pixel(x, y, random):
    """Paint red shrub pixels: branching stems below rounded berry clusters."""
    middle = x == 7 or x == 8
    stems = (middle or x == 8 - (15 - y) // 3 or x == 7 + (15 - y) // 3) and y >= 8
    clusters = ((4, 8, 2), (8, 6, 3), (11, 9, 2), (6, 11, 2), (10, 12, 2))
    if any((x - cx) ** 2 + (y - cy) ** 2 <= (r * r - random.randrange(3)) for cx, cy, r in clusters):
        return random.choice(((150, 37, 39, 255), (186, 50, 42, 255), (216, 72, 46, 255), (231, 102, 61, 255)))
    if stems:
        return (107, 53, 36, 255) if middle else (130, 65, 40, 255)
    return (0, 0, 0, 0)


def mushroom_pixel(x, y, random):
    """Paint shelf-mushroom pixels as concentric noisy color bands around the cap center."""
    ring = int(((x - 8) ** 2 + y * y * 0.42) ** 0.5)
    bands = ((208, 136, 72), (229, 159, 88), (174, 98, 65), (245, 182, 111))
    tone = bands[ring % len(bands)]
    noise = random.randrange(-9, 10)
    return tuple(channel + noise for channel in tone) + (255,)


def fungus_item_pixel(x, y, random):
    """Paint the mushroom item sprite with an elliptical cap and short stem."""
    if ((x - 7.5) / 6)**2 + ((y - 7) / 3.3)**2 <= 1:
        return mushroom_pixel(x, y, random)
    if 7 <= x <= 10 and 7 < y <= 12:
        return 169, 112, 79, 255
    return 0, 0, 0, 0


def leaf_pixel(x, y, random, color, phase):
    """Paint a pointed particle leaf silhouette with phase-dependent bend and stem."""
    # Small pointed leaf silhouettes corresponding to sprite phase and hue.
    bend = (phase - 1) * (y - 7) / 8
    middle = 7 + bend + (y - 7) * 0.23
    if y == 12 and round(middle) == x:
        return 122, 63, 26, 255
    if abs(x - middle) > max(0.25, 2.4 - abs(y - 7) * 0.56):
        return 0, 0, 0, 0
    if not 3 <= y <= 11:
        return 0, 0, 0, 0
    change = random.randrange(-16, 17) - (10 if x < middle else 0)
    return tuple(max(0, min(255, channel + change)) for channel in color) + (255,)


def particles():
    """Generate three leaf particle sprites per color and their particle definitions."""
    for name, color in {'red': (221, 58, 40), 'orange': (244, 132, 37), 'yellow': (236, 194, 54)}.items():
        textures = []
        for phase in range(3):
            sprite = f'{name}_poplar_leaf_{phase}'
            png(sprite, lambda x, y, random: leaf_pixel(x, y, random, color, phase), 'particle')
            textures.append(f'{MOD}:{sprite}')
        write(f'{ASSETS}/particles/{name}_poplar_leaves.json', {'textures': textures})


def plants():
    """Generate shrub and shelf-mushroom textures, models, loot, labels, sounds, and compost data."""
    shrub_tex = f'{MOD}:block/red_shrub'
    fungus_tex = f'{MOD}:block/shelf_mushroom'
    png('red_shrub', shrub_pixel)
    png('shelf_mushroom', mushroom_pixel)
    png('shelf_mushroom_item', fungus_item_pixel)
    write(f'{ASSETS}/models/block/red_shrub.json', {
        'parent': 'minecraft:block/cross', 'render_type': 'minecraft:cutout', 'textures': {'cross': shrub_tex},
    })
    write(f'{ASSETS}/blockstates/red_shrub.json', {'variants': {'': {'model': shrub_tex}}})
    for block, texture in (('red_shrub', shrub_tex), ('shelf_mushroom', f'{fungus_tex}_item')):
        write(f'{ASSETS}/models/item/{block}.json', {
            'parent': 'minecraft:item/generated', 'textures': {'layer0': texture},
        })

    variants = {}
    for large, shape in ((False, ((5, 4, 10), (11, 8, 16))), (True, ((2, 3, 6), (14, 10, 16)))):
        size = 'large' if large else 'small'
        name = f'shelf_mushroom_{size}'
        write(f'{ASSETS}/models/block/{name}.json', {
            'textures': {'cap': fungus_tex, 'particle': fungus_tex},
            'elements': [{'from': shape[0], 'to': shape[1], 'faces': {
                direction: {'texture': '#cap'} for direction in ('up', 'down', 'north', 'south', 'east', 'west')
            }}],
        })
        for facing, rotation in (('north', 0), ('east', 90), ('south', 180), ('west', 270)):
            variant = {'model': f'{MOD}:block/{name}'}
            if rotation:
                variant['y'] = rotation
            variants[f'facing={facing},large={str(large).lower()}'] = variant
    write(f'{ASSETS}/blockstates/shelf_mushroom.json', {'variants': variants})

    for block in ('red_shrub', 'shelf_mushroom'):
        entry = {'type': 'minecraft:item', 'name': f'{MOD}:{block}'}
        if block == 'shelf_mushroom':
            entry['functions'] = [{'function': 'minecraft:set_count', 'count': 2, 'conditions': [{
                'condition': 'minecraft:block_state_property', 'block': f'{MOD}:{block}', 'properties': {'large': 'true'},
            }]}, {'function': 'minecraft:explosion_decay'}]
        write(f'{DATA}/loot_table/blocks/{block}.json', {
            'type': 'minecraft:block', 'pools': [{'rolls': 1, 'conditions': [
                {'condition': 'minecraft:survives_explosion'}], 'entries': [entry]}],
        })

    labels = {
        'en_us': ('Dappled Forest', 'Red Shrub', 'Shelf Mushroom', 'Something bounces on a Shelf Mushroom'),
        'zh_cn': ('斑斓森林', '红灌木', '架形蘑菇', '架形蘑菇：弹跳'),
    }
    for language, values in labels.items():
        keys = (f'biome.{MOD}.dappled_forest', f'block.{MOD}.red_shrub', f'block.{MOD}.shelf_mushroom',
                f'subtitles.{MOD}.shelf_mushroom.bounce')
        write(f'{ASSETS}/lang/{language}.json', dict(zip(keys, values, strict=True)))

    write(f'{ASSETS}/sounds.json', {'block.shelf_mushroom.bounce': {
        'subtitle': f'subtitles.{MOD}.shelf_mushroom.bounce',
        'sounds': [{'name': 'minecraft:block.slime_block.fall', 'type': 'event'}],
    }})

    write('data/neoforge/data_maps/item/compostables.json', {'values': {
        f'{MOD}:red_shrub': {'chance': 0.30},
        f'{MOD}:shelf_mushroom': {'chance': 0.65},
    }})


def stews():
    """Generate custom mushroom-stew and rabbit-stew recipes plus recipe-unlock advancements."""
    write(f'{DATA}/recipe/suspicious_stew.json', {'type': f'{MOD}:two_mushroom_suspicious_stew', 'category': 'misc'})
    mushrooms = ('minecraft:brown_mushroom', 'minecraft:red_mushroom', f'{MOD}:shelf_mushroom')
    for index, pair in enumerate(combinations_with_replacement(mushrooms, 2)):
        # Skip brown+red because vanilla already defines that pair.
        if pair == mushrooms[:2]:
            continue  # Vanilla already defines this pair.
        name = f'mushroom_stew_{index + 1}'
        write(f'{DATA}/recipe/{name}.json', {
            'type': 'minecraft:crafting_shapeless', 'category': 'misc', 'group': 'mushroom_stew',
            'ingredients': [{'item': item} for item in (*pair, 'minecraft:bowl')],
            'result': {'id': 'minecraft:mushroom_stew', 'count': 1},
        })
        write(f'{DATA}/advancement/recipes/{name}.json', {
            'parent': 'minecraft:recipes/root',
            'criteria': {
                'has_mushroom': {'trigger': 'minecraft:inventory_changed', 'conditions': {'items': [{'items': pair[0]}]}},
                'has_recipe': {'trigger': 'minecraft:recipe_unlocked', 'conditions': {'recipe': f'{MOD}:{name}'}},
            },
            'requirements': [['has_mushroom', 'has_recipe']], 'rewards': {'recipes': [f'{MOD}:{name}']},
        })

    rabbit = 'rabbit_stew_from_shelf_mushroom'
    write(f'{DATA}/recipe/{rabbit}.json', {
        'type': 'minecraft:crafting_shapeless', 'category': 'misc', 'group': 'rabbit_stew',
        'ingredients': [{'item': item} for item in ('minecraft:baked_potato', 'minecraft:cooked_rabbit',
                                                    'minecraft:bowl', 'minecraft:carrot', f'{MOD}:shelf_mushroom')],
        'result': {'id': 'minecraft:rabbit_stew', 'count': 1},
    })
    write(f'{DATA}/advancement/recipes/{rabbit}.json', {
        'parent': 'minecraft:recipes/root',
        'criteria': {
            'has_mushroom': {'trigger': 'minecraft:inventory_changed', 'conditions': {
                'items': [{'items': f'{MOD}:shelf_mushroom'}],
            }},
            'has_recipe': {'trigger': 'minecraft:recipe_unlocked', 'conditions': {'recipe': f'{MOD}:{rabbit}'}},
        },
        'requirements': [['has_mushroom', 'has_recipe']], 'rewards': {'recipes': [f'{MOD}:{rabbit}']},
    })


def placement(name, feature, count, height='OCEAN_FLOOR_WG', *, dry=True):
    """Write a placed_feature with count, in-square, heightmap, optional dry filter, and biome gates."""
    modifiers = [{'type': 'minecraft:count', 'count': count}, {'type': 'minecraft:in_square'},
                 {'type': 'minecraft:heightmap', 'heightmap': height}]
    if dry:
        modifiers.append({'type': 'minecraft:surface_water_depth_filter', 'max_water_depth': 0})
    modifiers.append({'type': 'minecraft:biome'})
    write(f'{DATA}/worldgen/placed_feature/{name}.json', {'feature': f'{MOD}:{feature}', 'placement': modifiers})


def configured(name, kind, config):
    """Write a configured_feature JSON document."""
    write(f'{DATA}/worldgen/configured_feature/{name}.json', {'type': kind, 'config': config})


def world_features():
    """Generate poplar feature selectors, forest-floor details, and red-shrub patches."""
    for color in ('red', 'orange', 'yellow'):
        name = f'{color}_poplar'
        write(f'{DATA}/worldgen/placed_feature/{name}.json', {'feature': f'{MOD}:{name}', 'placement': []})
    # 1.21.1's sequential selector represents weights using fractions of the remaining probability.
    remaining = 677
    choices = []
    for choice, weight in ((f'{MOD}:red_poplar', 200), (f'{MOD}:orange_poplar', 240),
                           (f'{MOD}:yellow_poplar', 90), ('minecraft:spruce_checked', 27)):
        choices.append({'feature': choice, 'chance': weight / remaining})
        remaining -= weight
    configured('poplar_stand', 'minecraft:random_selector', {'features': choices, 'default': f'{MOD}:fallen_poplar'})
    configured('fallen_poplar', f'{MOD}:fallen_poplar', {})
    write(f'{DATA}/worldgen/placed_feature/fallen_poplar.json', {'feature': f'{MOD}:fallen_poplar', 'placement': []})
    configured('forest_floor_details', f'{MOD}:forest_floor_details', {})
    configured('red_shrub_patch', 'minecraft:random_patch', {
        'tries': 8, 'xz_spread': 7, 'y_spread': 3,
        'feature': {'feature': {'type': 'minecraft:simple_block', 'config': {
            'to_place': {'type': 'minecraft:simple_state_provider', 'state': {'Name': f'{MOD}:red_shrub'}}}},
            'placement': [{'type': 'minecraft:block_predicate_filter', 'predicate': {
                'type': 'minecraft:matching_blocks', 'blocks': 'minecraft:air'}}]},
    })
    placement('poplar_stand', 'poplar_stand', 6, height='OCEAN_FLOOR')
    placement('forest_floor_details', 'forest_floor_details', 14)
    placement('red_shrub_patch', 'red_shrub_patch', 1, height='WORLD_SURFACE_WG', dry=False)


def spawns(entries):
    """Convert (entity, weight, min, max) tuples into Minecraft spawner entries."""
    return [{'type': f'minecraft:{entity}', 'weight': weight, 'minCount': minimum, 'maxCount': maximum}
            for entity, weight, minimum, maximum in entries]


def biome():
    """Write the dappled forest biome JSON and its vanilla/common biome tags."""
    ore_features = (
        'ore_dirt ore_gravel ore_granite_upper ore_granite_lower ore_diorite_upper ore_diorite_lower '
        'ore_andesite_upper ore_andesite_lower ore_tuff ore_coal_upper ore_coal_lower ore_iron_upper '
        'ore_iron_middle ore_iron_small ore_gold ore_gold_lower ore_redstone ore_redstone_lower ore_diamond '
        'ore_diamond_medium ore_diamond_large ore_diamond_buried ore_lapis ore_lapis_buried ore_copper '
        'underwater_magma disk_sand disk_clay disk_gravel'
    )
    vanilla_stages = (
        '', 'lake_lava_underground lake_lava_surface', 'amethyst_geode', 'monster_room monster_room_deep',
        '', '', ore_features, '', 'spring_water spring_lava',
        'glow_lichen patch_grass_forest brown_mushroom_taiga', 'freeze_top_layer',
    )
    features = [[f'minecraft:{feature}' for feature in stage.split()] for stage in vanilla_stages]
    # Stage 9 is the vegetation/decoration stage; add the addon's custom biome features there.
    features[9] += [f'{MOD}:{name}' for name in ('poplar_stand', 'forest_floor_details', 'red_shrub_patch')]
    write(f'{DATA}/worldgen/biome/dappled_forest.json', {
        'has_precipitation': True, 'temperature': 0.60, 'downfall': 0.60,
        'effects': {
            'sky_color': 0x7CA3FF, 'fog_color': 0xCCD8E2, 'water_color': 0x375154, 'water_fog_color': 0x375154,
            'foliage_color': 0xE68E30, 'grass_color': 0xDF6827,
            'mood_sound': {'sound': 'minecraft:ambient.cave', 'tick_delay': 6000, 'block_search_extent': 8, 'offset': 2.0},
        },
        'carvers': {'air': ['minecraft:cave', 'minecraft:cave_extra_underground', 'minecraft:canyon']},
        'features': features,
        'spawn_costs': {},
        'spawners': {
            'ambient': spawns((('bat', 10, 8, 8),)),
            'creature': spawns((('sheep', 12, 4, 4), ('pig', 10, 4, 4), ('chicken', 10, 4, 4),
                                ('cow', 8, 4, 4), ('rabbit', 4, 2, 4), ('fox', 4, 2, 4))),
            'monster': spawns((('spider', 100, 4, 4), ('zombie', 95, 4, 4), ('zombie_villager', 5, 1, 1),
                               ('skeleton', 100, 4, 4), ('creeper', 100, 4, 4), ('slime', 100, 4, 4),
                               ('enderman', 10, 1, 4), ('witch', 5, 1, 1))),
            'underground_water_creature': spawns((('glow_squid', 10, 4, 6),)),
        },
    })
    # Register the biome in vanilla and common biome tag namespaces without replacing existing values.
    for tag in ('is_forest', 'is_overworld', 'spawns_snow_foxes', 'spawns_white_rabbits',
                'spawns_cold_variant_farm_animals'):
        write(f'{VANILLA}/tags/worldgen/biome/{tag}.json', {'replace': False, 'values': [FOREST]})
    for tag in ('is_forest', 'is_overworld', 'is_cold/overworld', 'is_dense_vegetation/overworld'):
        write(f'data/c/tags/worldgen/biome/{tag}.json', {'replace': False, 'values': [FOREST]})


if __name__ == '__main__':
    plants()
    particles()
    stews()
    world_features()
    biome()
