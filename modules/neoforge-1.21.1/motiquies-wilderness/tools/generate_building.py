"""Generate recipes and models for 26.3 building blocks using original or runtime textures."""

from collections import defaultdict
from itertools import product
import json
from pathlib import Path
import random
import struct
import zlib


MOD = 'motiquies_wilderness'
ROOT = Path(__file__).resolve().parents[1] / 'src/generated/building'
ASSETS = f'assets/{MOD}'
DATA = f'data/{MOD}'
COLORS = dict(zip(('white', 'orange', 'magenta', 'light_blue', 'yellow', 'lime', 'pink', 'gray',
                   'light_gray', 'cyan', 'purple', 'blue', 'brown', 'green', 'red', 'black'),
                  ('白色', '橙色', '品红色', '淡蓝色', '黄色', '黄绿色', '粉红色', '灰色',
                   '淡灰色', '青色', '紫色', '蓝色', '棕色', '绿色', '红色', '黑色'), strict=True))
HORIZONTALS = {'north': 270, 'east': 0, 'south': 90, 'west': 180}
LEAVES = ('red', 'orange', 'yellow')
LOGS = ('poplar_log', 'poplar_wood', 'stripped_poplar_log', 'stripped_poplar_wood')
EN = {}
ZH = {}
TAGS = defaultdict(set)


def write(path, data):
    """Write pretty-printed UTF-8 JSON with a trailing newline under the generated root."""
    output = ROOT / path
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def own(name):
    """Prefix a resource path with the addon namespace."""
    return f'{MOD}:{name}'


def tex(name):
    """Return the namespaced block texture reference for a block name."""
    return own(f'block/{name}')


def tag(registry, name, *values):
    """Collect addon block/item IDs for a tag that is flushed by main."""
    TAGS[(registry, name)].update(map(own, values))


def model(name, parent, **textures):
    """Write a block model JSON with the given parent and texture variables."""
    write(f'{ASSETS}/models/block/{name}.json', {'parent': parent, 'textures': textures})


def look(name, rot_x=0, rot_y=0, uvlock=False):
    """Return a blockstate variant entry pointing at the named block model."""
    val = {'model': tex(name)}
    if rot_x:
        val['x'] = rot_x % 360
    if rot_y % 360:
        val['y'] = rot_y % 360
    if uvlock:
        val['uvlock'] = True
    return val


def states(name, variants):
    """Write a blockstate JSON from the given variant mapping."""
    write(f'{ASSETS}/blockstates/{name}.json', {'variants': variants})


def labels(name, zh, item=False):
    """Record the English title-case and Chinese labels for a block or item."""
    key = f'{"item" if item else "block"}.{MOD}.{name}'
    EN[key] = name.replace('_', ' ').title()
    ZH[key] = zh


def item_model(name, block_model=None, texture=None):
    """Write an item model generated from a sprite texture or a parent block model."""
    data = {'parent': 'minecraft:item/generated', 'textures': {'layer0': texture}} if texture else {
        'parent': tex(block_model or name)}
    write(f'{ASSETS}/models/item/{name}.json', data)


def ingredient(item):
    """Return a tag ingredient for '#' references or a plain item ingredient otherwise."""
    return {'tag': item[1:]} if item.startswith('#') else {'item': item}


def recipe(name, kind, item, count, **fields):
    """Write a recipe whose result is the namespaced addon item."""
    key = f'{DATA}/recipe/{name}.json'
    write(key, {'type': f'minecraft:{kind}', **fields, 'result': {'id': own(item), 'count': count}})


def unlock(name, trigger):
    """Write the recipe-unlock advancement for a recipe."""
    write(f'{DATA}/advancement/recipes/{name}.json', {
        'parent': 'minecraft:recipes/root',
        'criteria': {'has_ingredient': {'trigger': 'minecraft:inventory_changed',
                                        'conditions': {'items': [dict(items=trigger)]}},
                     'has_recipe': {'trigger': 'minecraft:recipe_unlocked',
                                    'conditions': {'recipe': own(name)}}},
        'requirements': [['has_ingredient', 'has_recipe']],
        'rewards': {'recipes': [own(name)]},
    })


def shaped(name, inputs, pattern, count, group, category='building'):
    """Write a shaped crafting recipe and its unlock advancement."""
    recipe(name, 'crafting_shaped', name, count, category=category, group=group,
           key={key: ingredient(value) for key, value in inputs.items()}, pattern=pattern)
    unlock(name, next(iter(inputs.values())))


def loot(name, slab=False, lower_door=False, drops=None):
    """Write block loot with optional double-slab count or lower-door-only drops."""
    block_id = own(name)
    entry = {'type': 'minecraft:item', 'name': drops or block_id}
    pool = {'rolls': 1, 'entries': [entry]}
    if slab:
        entry['functions'] = [
            {'function': 'minecraft:set_count', 'count': 2,
             'conditions': [{'condition': 'minecraft:block_state_property', 'block': block_id,
                             'properties': {'type': 'double'}}]},
            {'function': 'minecraft:explosion_decay'},
        ]
    else:
        pool['conditions'] = [{'condition': 'minecraft:survives_explosion'}]
    if lower_door:
        pool['conditions'].append({'condition': 'minecraft:block_state_property', 'block': block_id,
                                   'properties': {'half': 'lower'}})
    write(f'{DATA}/loot_table/blocks/{name}.json', {'type': 'minecraft:block', 'pools': [pool]})


def shapes(material, texture, ingredient_id, zh_base, cut=False, wool=False):
    """Generate stairs/slab models, blockstates, recipes, loot, labels, and tags for a material."""
    stairs = f'{material}_stairs'
    slab = f'{material}_slab'
    stair_variants = {}
    # Emit every facing/half/shape combination, rotating the matching vanilla-template model.
    for (facing, facing_rotation), half, shape in product(HORIZONTALS.items(), ('bottom', 'top'),
            ('straight', 'inner_left', 'inner_right', 'outer_left', 'outer_right')):
        variant = stairs if shape == 'straight' else f'{stairs}_{shape.split("_")[0]}'
        y = facing_rotation - (90 if shape.endswith('left') else 0)
        x = 180 if half == 'top' else 0
        if half == 'top' and shape != 'straight':
            y += 90
        stair_variants[f'facing={facing},half={half},shape={shape}'] = look(variant, x, y, uvlock=True)
    for suffix, parent in (('', 'stairs'), ('_inner', 'inner_stairs'), ('_outer', 'outer_stairs')):
        model(stairs + suffix, f'minecraft:block/{parent}', bottom=texture, top=texture, side=texture)
    states(stairs, stair_variants)
    item_model(stairs)

    model(slab, 'minecraft:block/slab', bottom=texture, top=texture, side=texture)
    model(slab + '_top', 'minecraft:block/slab_top', bottom=texture, top=texture, side=texture)
    states(slab, {'type=bottom': look(slab), 'type=top': look(slab + '_top'), 'type=double': {'model': texture}})
    item_model(slab)
    for name, pattern, count, is_slab, cn_shape in ((stairs, ('#  ', '## ', '###'), 4, False, '楼梯'),
                                                 (slab, ('###',), 6, True, '台阶')):
        recipe_group = f'{material.rsplit("_", 1)[-1]}_{"slabs" if is_slab else "stairs"}'
        shaped(name, {'#': ingredient_id}, pattern, count, recipe_group)
        loot(name, slab=is_slab)
        labels(name, zh_base + cn_shape)
        variant = 'slabs' if is_slab else 'stairs'
        tag('block', variant, name)
        tag('item', variant, name)
        if cut:
            # Concrete shapes add stonecutting recipes and concrete-specific tags.
            cut_name = f'{name}_stonecutting'
            recipe(cut_name, 'stonecutting', name, 2 if is_slab else 1, ingredient=ingredient(ingredient_id))
            unlock(cut_name, ingredient_id)
            for registry in ('block', 'item'):
                tag(registry, 'concrete_' + variant, name)
            tag('block', 'mineable/pickaxe', name)
        elif wool:
            # Wool shapes carry wool, vibration-damping, and custom wool_shapes tags.
            for registry in ('block', 'item'):
                tag(registry, 'wool_' + variant, name)
            tag('block', 'wool', name)
            tag('block', 'dampens_vibrations', name)
            tag('block', 'occludes_vibration_signals', name)
            tag('item', f'{MOD}:wool_shapes', name)
        else:
            for registry in ('block', 'item'):
                tag(registry, 'wooden_' + variant, name)
            tag('block', 'mineable/axe', name)


def dyed_shapes():
    """Generate all 16 colored wool/concrete shapes and dye recipes for wool stairs/slabs."""
    for en, zh in COLORS.items():
        for kind, material in (('wool', '羊毛'), ('concrete', '混凝土')):
            name = f'{en}_{kind}'
            shapes(name, f'minecraft:block/{name}', f'minecraft:{name}', zh + material,
                   cut=kind == 'concrete', wool=kind == 'wool')
        for shape, source in (('slab', 'slabs'), ('stairs', 'stairs')):
            name = f'{en}_wool_{shape}'
            key = name + '_from_dye'
            matching_shape = f'#minecraft:wool_{source}'
            recipe(key, 'crafting_shapeless', name, 1, category='building', group=f'dyed_wool_{source}',
                   ingredients=[ingredient(matching_shape), ingredient(f'minecraft:{en}_dye')])
            unlock(key, matching_shape)


def cushions():
    """Generate the shared cushion item model and one dyed cushion recipe per color."""
    faces = ('down', 'up', 'north', 'south', 'west', 'east')
    write(f'{ASSETS}/models/item/cushion_base.json', {
        'parent': 'minecraft:block/block',
        'display': {'ground': {'rotation': [0, 0, 0], 'translation': [0, 0, 0], 'scale': [1, 1, 1]},
                    'gui': {'rotation': [32, 225, 0], 'translation': [0, 1, 0], 'scale': [.9, .9, .9]}},
        'elements': [
            {'from': [1, 0, 1], 'to': [15, 1, 15], 'faces': {face: {'texture': '#trim'} for face in faces}},
            {'from': [2, 1, 2], 'to': [14, 2, 14], 'faces': {face: {'texture': '#fabric'} for face in faces}},
        ],
    })
    for color, zh in COLORS.items():
        name = f'{color}_cushion'
        wool = f'minecraft:block/{color}_wool'
        write(f'{ASSETS}/models/item/{name}.json', {'parent': own('item/cushion_base'),
              'textures': {'fabric': wool, 'trim': wool, 'particle': wool}})
        labels(name, zh + '坐垫', item=True)
        shaped(name, {'#': own(f'{color}_wool_slab')}, ('###',), 1, 'cushions', 'misc')


def boats():
    """Generate poplar boat and chest-boat recipes, item models, labels, and tags."""
    planks = own('poplar_planks')
    shaped('poplar_boat', {'#': planks}, ('# #', '###'), 1, 'boat', 'misc')
    recipe('poplar_chest_boat', 'crafting_shapeless', 'poplar_chest_boat', 1, category='misc', group='chest_boat',
           ingredients=[ingredient(own('poplar_boat')), ingredient('minecraft:chest')])
    unlock('poplar_chest_boat', own('poplar_boat'))
    labels('poplar_boat', '杨木船', item=True)
    labels('poplar_chest_boat', '杨木运输船', item=True)
    for name in ('poplar_boat', 'poplar_chest_boat'):
        item_model(name, texture=own(f'item/{name}'))
    tag('item', 'boats', 'poplar_boat')
    tag('item', 'chest_boats', 'poplar_chest_boat')


def signs():
    """Generate poplar sign/hanging-sign blocks, items, tags, and their original sprites."""
    shaped('poplar_sign', {'#': own('poplar_planks'), 'S': 'minecraft:stick'}, ('###', '###', ' S '), 3, 'sign', 'misc')
    shaped('poplar_hanging_sign', {'#': own('stripped_poplar_log'), 'C': 'minecraft:chain'},
           ('C C', '###', '###'), 6, 'hanging_sign', 'misc')
    for hanging in (False, True):
        suffix = 'hanging_sign' if hanging else 'sign'
        item = f'poplar_{suffix}'
        wall = f'poplar_wall_{suffix}'
        item_model(item, texture=own(f'item/{item}'))
        labels(item, '悬挂式杨木告示牌' if hanging else '杨木告示牌')
        tag('item', 'hanging_signs' if hanging else 'signs', item)
        tag('block', 'ceiling_hanging_signs' if hanging else 'standing_signs', item)
        tag('block', 'wall_hanging_signs' if hanging else 'wall_signs', wall)
        tag('block', 'mineable/axe', item, wall)
        for name in (item, wall):
            write(f'{ASSETS}/models/block/{name}.json', {'textures': {'particle': tex('poplar_planks')}})
            states(name, {'': look(name)})
            loot(name, drops=own(item))

    wood = (164, 150, 134)
    png('poplar_sign', lambda rng, x, y: tone(wood, -20 if x in (1, 14) or y in (4, 11) else rng.randrange(-7, 8),
        255 if (1 <= x <= 14 and 4 <= y <= 11) or (x in (7, 8) and 11 < y <= 15) else 0), folder='item')
    png('poplar_hanging_sign', lambda rng, x, y: tone(wood, -24 if x in (1, 14) or y in (5, 13) else rng.randrange(-7, 8),
        255 if (1 <= x <= 14 and 5 <= y <= 13) or (x in (4, 11) and 0 < y <= 4) else 0), folder='item')


def axis_block(name, side, end):
    """Generate a pillar block with vertical/horizontal models and all three axis states."""
    model(name, 'minecraft:block/cube_column', side=side, end=end)
    model(name + '_horizontal', 'minecraft:block/cube_column_horizontal', side=side, end=end)
    states(name, {'axis=x': look(name + '_horizontal', 90, 90),
                  'axis=y': look(name), 'axis=z': look(name + '_horizontal', 90)})
    item_model(name)


def fence():
    """Generate poplar fence block/item models and a multipart blockstate."""
    name = 'poplar_fence'
    wood = tex('poplar_planks')
    for suffix in ('post', 'side', 'inventory'):
        model(f'{name}_{suffix}', f'minecraft:block/fence_{suffix}', texture=wood)
    parts = [{'apply': look(name + '_post')}]
    for i, direction in enumerate(('north', 'east', 'south', 'west')):
        parts.append({'when': {direction: 'true'}, 'apply': look(name + '_side', rot_y=i * 90, uvlock=True)})
    write(f'{ASSETS}/blockstates/{name}.json', {'multipart': parts})
    item_model(name, name + '_inventory')


def gate():
    """Generate poplar fence-gate models, item model, and wall/open variants."""
    name = 'poplar_fence_gate'
    variants = {}
    for wall, open_gate in product((False, True), repeat=2):
        suffix = ('_wall' if wall else '') + ('_open' if open_gate else '')
        model(name + suffix, f'minecraft:block/template_fence_gate{suffix}', texture=tex('poplar_planks'))
        for facing, rotation in HORIZONTALS.items():
            key = f'facing={facing},in_wall={str(wall).lower()},open={str(open_gate).lower()}'
            variants[key] = look(name + suffix, rot_y=rotation - 90, uvlock=True)
    states(name, variants)
    item_model(name)


def door():
    """Generate poplar door top/bottom models and facing/half/hinge/open variants."""
    name = 'poplar_door'
    variants = {}
    for half, hinge, opened in product(('lower', 'upper'), ('left', 'right'), (False, True)):
        model_half = 'bottom' if half == 'lower' else 'top'
        suffix = f'_{model_half}_{hinge}' + ('_open' if opened else '')
        model(name + suffix, f'minecraft:block/door{suffix}', bottom=tex(name + '_bottom'), top=tex(name + '_top'))
        for facing, rotation in HORIZONTALS.items():
            spin = rotation + ((90 if hinge == 'left' else -90) if opened else 0)
            key = f'facing={facing},half={half},hinge={hinge},open={str(opened).lower()}'
            variants[key] = look(name + suffix, rot_y=spin)
    states(name, variants)
    item_model(name, texture=tex(name + '_bottom'))


def trapdoor():
    """Generate poplar trapdoor models and facing/half/open blockstate variants."""
    name = 'poplar_trapdoor'
    variants = {}
    for suffix in ('top', 'bottom', 'open'):
        model(f'{name}_{suffix}', f'minecraft:block/template_orientable_trapdoor_{suffix}', texture=tex(name))
    for (facing, rotation), half, opened in product(HORIZONTALS.items(), ('top', 'bottom'), (False, True)):
        key = f'facing={facing},half={half},open={str(opened).lower()}'
        flipped = opened and half == 'top'
        variants[key] = look(f'{name}_{"open" if opened else half}', 180 if flipped else 0,
                             rotation + 90 + (180 if flipped else 0))
    states(name, variants)
    item_model(name, name + '_bottom')


def button():
    """Generate poplar button models and facing/face/powered variants."""
    name = 'poplar_button'
    for suffix in ('', '_pressed', '_inventory'):
        model(name + suffix, f'minecraft:block/button{suffix}', texture=tex('poplar_planks'))
    variants = {}
    for (facing, rotation), face, powered in product(HORIZONTALS.items(), ('floor', 'wall', 'ceiling'), (False, True)):
        variant = f'{name}_pressed' if powered else name
        x = {'floor': 0, 'wall': 90, 'ceiling': 180}[face]
        y = rotation + (270 if face == 'ceiling' else 90)
        key = f'face={face},facing={facing},powered={str(powered).lower()}'
        variants[key] = look(variant, x, y, uvlock=face == 'wall')
    states(name, variants)
    item_model(name, name + '_inventory')


def plate():
    """Generate poplar pressure-plate up/down models and powered states."""
    name = 'poplar_pressure_plate'
    for pa in ('up', 'down'):
        model(f'{name}_{pa}', f'minecraft:block/pressure_plate_{pa}', texture=tex('poplar_planks'))
    states(name, {'powered=false': look(name + '_up'), 'powered=true': look(name + '_down')})
    item_model(name, name + '_up')


def timber():
    """Generate poplar logs/planks and wooden fence, gate, door, trapdoor, button, and plate."""
    for name in LOGS:
        side = 'stripped_poplar_log' if name.startswith('stripped') else 'poplar_log'
        end = side if name.endswith('_wood') else side + '_top'
        axis_block(name, tex(side), tex(end))
        loot(name)
        labels(name, ('去皮' if name.startswith('stripped') else '') + ('杨木' if name.endswith('_wood') else '杨木原木'))
    for registry in ('block', 'item'):
        tag(registry, f'{MOD}:poplar_logs', *LOGS)
        tag(registry, 'logs_that_burn', *LOGS)
    tag('block', 'mineable/axe', *LOGS, 'poplar_planks')
    for registry in ('block', 'item'):
        tag(registry, 'planks', 'poplar_planks')
    name = 'poplar_planks'
    model(name, 'minecraft:block/cube_all', all=tex(name))
    states(name, {'': look(name)})
    item_model(name)
    labels(name, '杨木木板')
    loot(name)
    logs = '#' + own('poplar_logs')
    recipe(name, 'crafting_shapeless', name, 4, category='building', group='planks', ingredients=[ingredient(logs)])
    unlock(name, logs)
    shaped('poplar_wood', {'#': own('poplar_log')}, ('##', '##'), 3, 'bark')
    shaped('stripped_poplar_wood', {'#': own('stripped_poplar_log')}, ('##', '##'), 3, 'bark')
    shapes('poplar', tex(name), own(name), '杨木')

    for suffix, label, volume, pattern, generator, category, tag_name in (
        ('fence', '栅栏', 3, ('#S#', '#S#'), fence, 'building', 'wooden_fences'),
        ('fence_gate', '栅栏门', 1, ('S#S', 'S#S'), gate, 'redstone', 'fence_gates'),
        ('door', '门', 3, ('##', '##', '##'), door, 'redstone', 'wooden_doors'),
        ('trapdoor', '活板门', 2, ('###', '###'), trapdoor, 'redstone', 'wooden_trapdoors'),
        ('button', '按钮', 1, ('#',), button, 'redstone', 'wooden_buttons'),
        ('pressure_plate', '压力板', 1, ('##',), plate, 'redstone', 'wooden_pressure_plates'),
    ):
        block = f'poplar_{suffix}'
        inputs = {'#': own(name)}
        if 'S' in ''.join(pattern):
            inputs['S'] = 'minecraft:stick'
        shaped(block, inputs, pattern, volume, tag_name, category)
        for registry in ('block', 'item'):
            tag(registry, tag_name, block)
        tag('block', 'mineable/axe', block)
        generator()
        loot(block, lower_door=suffix == 'door')
        labels(block, '杨木' + label)


def state_provider(name, **properties):
    """Build a Minecraft simple_state_provider entry for a block state."""
    state = {'Name': name}
    if properties:
        state['Properties'] = properties
    return {'type': 'minecraft:simple_state_provider', 'state': state}


def poplar_tree(color, height):
    """Generate one poplar leaf/tree variant with cutout model, loot table, and configured feature."""
    name = f'{color}_poplar'
    leaves = f'{name}_leaves'
    tag('block', 'leaves', leaves)
    tag('item', 'leaves', leaves)
    tag('block', 'mineable/hoe', leaves)
    # Add cutout_mipped rendering for the leaf model before publishing variants and loot.
    model(leaves, 'minecraft:block/cube_all', all=tex(leaves))
    write(f'{ASSETS}/models/block/{leaves}.json', {'parent': 'minecraft:block/cube_all',
          'render_type': 'minecraft:cutout_mipped', 'textures': {'all': tex(leaves)}})
    states(leaves, {'': look(leaves)})
    item_model(leaves)
    labels(leaves, COLORS[color] + '杨树树叶')
    # Shears or silk touch drop leaves directly; otherwise a fortune-scaled chance drops a sapling.
    leaf_tools = {'condition': 'minecraft:match_tool', 'predicate': {'items': 'minecraft:shears'}}
    silk = {'condition': 'minecraft:match_tool', 'predicate': {'predicates': {
            'minecraft:enchantments': [{'enchantments': 'minecraft:silk_touch', 'levels': {'min': 1}}]}}}
    write(f'{DATA}/loot_table/blocks/{leaves}.json', {'type': 'minecraft:block', 'pools': [{'rolls': 1,
        'entries': [{'type': 'minecraft:alternatives', 'children': [
            {'type': 'minecraft:item', 'name': own(leaves), 'conditions': [
                {'condition': 'minecraft:any_of', 'terms': [leaf_tools, silk]}]},
            {'type': 'minecraft:item', 'name': own('poplar_sapling'), 'conditions': [
                {'condition': 'minecraft:survives_explosion'},
                {'condition': 'minecraft:table_bonus', 'enchantment': 'minecraft:fortune',
                 'chances': [0.05, 0.0625, 0.083333336, 0.1]}]},
        ]}]}]})
    # Configure the straight-trunk poplar feature with a blob-shaped leaf canopy.
    write(f'{DATA}/worldgen/configured_feature/{name}.json', {'type': own('poplar_tree'), 'config': {
        'decorators': [], 'dirt_provider': state_provider('minecraft:dirt'), 'force_dirt': False, 'ignore_vines': True,
        'trunk_provider': state_provider(own('poplar_log'), axis='y'),
        'trunk_placer': {'type': 'minecraft:straight_trunk_placer', 'base_height': height,
                         'height_rand_a': 2, 'height_rand_b': 1},
        'foliage_provider': state_provider(own(leaves), distance='7', persistent='false', waterlogged='false'),
        'foliage_placer': {'type': 'minecraft:blob_foliage_placer', 'height': 4, 'offset': 0, 'radius': 2},
        'minimum_size': {'type': 'minecraft:two_layers_feature_size', 'limit': 1, 'lower_size': 0, 'upper_size': 1},
    }})


def poplar_growth():
    """Generate poplar sapling resources, three tree features, and the mixed selector."""
    name = 'poplar_sapling'
    for registry in ('block', 'item'):
        tag(registry, 'saplings', name)
    model(name, 'minecraft:block/cross', cross=tex(name))
    write(f'{ASSETS}/models/block/{name}.json', {'parent': 'minecraft:block/cross', 'render_type': 'minecraft:cutout',
          'textures': {'cross': tex(name)}})
    states(name, {'': look(name)})
    item_model(name, texture=tex(name))
    loot(name)
    labels(name, '杨树树苗')
    for color, h in zip(LEAVES, (6, 7, 8), strict=True):
        poplar_tree(color, h)
    # The mixed selector uses orange poplar half the time and yellow poplar otherwise.
    write(f'{DATA}/worldgen/configured_feature/mixed_poplar.json', {'type': 'minecraft:random_selector', 'config': {
        'features': [{'chance': 0.5, 'feature': {'feature': own('orange_poplar'), 'placement': []}}],
        'default': {'feature': own('yellow_poplar'), 'placement': []},
    }})


def png(name, paint, size=(16, 16), folder='block'):
    """Write a deterministic RGBA PNG whose pixels come from the paint callback."""
    rng = random.Random(name)
    width, height = size
    # Prefix each scanline with filter type 0 and paint row by row using the name-seeded RNG.
    raw = b''.join(b'\x00' + b''.join(bytes(paint(rng, x, y)) for x in range(width)) for y in range(height))

    def chunk(kind, data):
        """Wrap PNG chunk content with its length and CRC32 checksum."""
        return struct.pack('!I', len(data)) + kind + data + struct.pack('!I', zlib.crc32(kind + data))

    output = ROOT / ASSETS / f'textures/{folder}/{name}.png'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('!IIBBBBB', width, height, 8, 6, 0, 0, 0))
                       + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def tone(rgb, delta, alpha=255):
    """Shift an RGB color by delta with clamping and append the alpha value."""
    return *(max(0, min(255, channel + delta)) for channel in rgb), alpha


def poplar_textures():
    """Draw all original poplar block, item, and entity textures as deterministic pixel art."""
    # Warm gray structural wood and silvery bark drawn from simple original pixel patterns.
    planks = (164, 150, 134)
    bark = (109, 101, 94)
    cream = (173, 153, 128)
    png('poplar_planks', lambda r, x, y: tone(planks,
        -21 if y % 4 == 3 else -16 if (x + (y // 4) * 5) % 16 == 0 else r.randrange(-8, 9)))
    png('poplar_log', lambda r, x, y: tone(bark, (23 if x % 4 == 1 else -10) + r.randrange(-13, 15)))
    png('stripped_poplar_log', lambda r, x, y: tone(cream, (9 if x % 3 == 1 else -3) + r.randrange(-8, 9)))
    for name, wood in (('poplar_log_top', planks), ('stripped_poplar_log_top', cream)):
        png(name, lambda r, x, y: tone(wood,
            7 - 19 * (max(abs(x - 7), abs(y - 8)) % 3 == 2) + r.randrange(-5, 6)))
    png('poplar_door_bottom', lambda r, x, y: tone(planks,
        -36 if x in (0, 3, 12, 15) or y in (0, 13, 15) else 55 if (x, y) in ((11, 3), (10, 3)) else r.randrange(-8, 7)))
    png('poplar_door_top', lambda r, x, y: tone(planks,
        -32 if x in (0, 15) or y in (0, 15) or abs(x - 7) + abs(y - 7) == 6 else r.randrange(-7, 8),
        0 if abs(x - 7) + abs(y - 7) < 6 else 255))
    png('poplar_trapdoor', lambda r, x, y: tone(planks,
        -30 if x in (0, 1, 14, 15) or y in (0, 1, 14, 15) else r.randrange(-14, 8),
        0 if 3 < abs(x - 7) + abs(y - 7) < 8 and 2 < x < 13 and 2 < y < 13 else 255))
    for color, rgb in zip(LEAVES, ((172, 60, 45), (209, 121, 47), (218, 178, 68)), strict=True):
        png(f'{color}_poplar_leaves', lambda r, x, y: tone(rgb, r.randrange(-30, 27),
            0 if r.random() < .17 else 255))
    png('poplar_sapling', lambda r, x, y: tone(
        bark if 7 <= x <= 8 and y > 8 else (175, 112, 61), r.randrange(-16, 15),
        255 if (7 <= x <= 8 and y >= 3) or (y < 11 and abs(x - 7) < 5 and r.random() < .7) else 0))

    def boat_icon(rng, x, y, chest=False):
        """Paint one pixel of the poplar boat or chest-boat item sprite."""
        if chest and 6 <= x <= 10 and 5 <= y <= 10:
            return tone((129, 91, 54), 28 if (x, y) == (8, 7) else rng.randrange(-6, 7))
        width = {8: 7, 9: 6, 10: 6, 11: 5, 12: 4}.get(y, 0)
        if width and 8 - width <= x < 8 + width:
            return tone(planks, -26 if y == 12 or abs(x - 7.5) >= width - 1 else rng.randrange(-8, 9))
        if (x, y) in ((2, 11), (3, 10), (4, 9), (5, 8), (11, 8), (12, 7), (13, 6)):
            return tone(bark, -12)
        return (0, 0, 0, 0)

    png('poplar_boat', boat_icon, folder='item')
    png('poplar_chest_boat', lambda r, x, y: boat_icon(r, x, y, chest=True), folder='item')
    png('poplar', lambda r, x, y: tone(planks, -24 if y % 6 == 5 else r.randrange(-7, 9)),
        (128, 64), 'entity/boat')
    png('poplar', lambda r, x, y: tone((136, 101, 66) if y >= 55 else planks,
        -22 if y % 6 == 5 else r.randrange(-7, 9)), (128, 64), 'entity/chest_boat')


def main():
    """Generate all building resources and flush collected tags and language files."""
    dyed_shapes()
    cushions()
    boats()
    signs()
    timber()
    poplar_growth()
    poplar_textures()
    # Tags without an explicit namespace target the vanilla minecraft namespace.
    for (registry, name), values in TAGS.items():
        namespace, path = name.split(':', 1) if ':' in name else ('minecraft', name)
        write(f'data/{namespace}/tags/{registry}/{path}.json', {'replace': False, 'values': sorted(values)})
    write(f'{ASSETS}/lang/en_us.json', EN)
    write(f'{ASSETS}/lang/zh_cn.json', ZH)


if __name__ == '__main__':
    main()
