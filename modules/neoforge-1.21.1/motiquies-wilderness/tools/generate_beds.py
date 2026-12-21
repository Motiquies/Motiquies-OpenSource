"""Generate a two-block straw bed using current Minecraft's hay textures."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1] / 'src/generated/beds'
MOD = 'motiquies_wilderness'
ASSETS = ROOT / f'assets/{MOD}'
DATA = ROOT / f'data/{MOD}'


def save(path, document):
    """Write pretty-printed UTF-8 JSON with a trailing newline."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def mat(z_start, z_end, height=5):
    """Return the block element for one half of the straw bed, using hay textures."""
    faces = {side: {'texture': '#side'} for side in ('north', 'south', 'west', 'east')}
    faces.update(up={'texture': '#top'}, down={'texture': '#top'})
    return {'from': [0, 0, z_start], 'to': [16, height, z_end], 'faces': faces}


def main():
    """Generate straw bed models, blockstates, recipe, loot, bed tag, and translations."""
    variants = {}
    # Both halves share the same geometry but map each facing direction to its rotation.
    for part in ('head', 'foot'):
        for face, angle in (('north', 0), ('east', 90), ('south', 180), ('west', 270)):
            variants[f'facing={face},part={part}'] = {'model': f'{MOD}:block/straw_bed_{part}', 'y': angle}
        save(ASSETS / f'models/block/straw_bed_{part}.json', {
            'parent': 'minecraft:block/block',
            'textures': {'particle': 'minecraft:block/hay_block_side', 'top': 'minecraft:block/hay_block_top',
                         'side': 'minecraft:block/hay_block_side'},
            'elements': [mat(0, 16)],
        })
    save(ASSETS / 'blockstates/straw_bed.json', {'variants': variants})
    save(ASSETS / 'models/item/straw_bed.json', {'parent': f'{MOD}:block/straw_bed_head'})
    save(DATA / 'recipe/straw_bed.json', {
        'type': 'minecraft:crafting_shaped', 'category': 'misc', 'pattern': ['HHH'],
        'key': {'H': {'item': 'minecraft:hay_block'}}, 'result': {'id': f'{MOD}:straw_bed', 'count': 4},
    })
    # Only an unused head part drops the item, mirroring vanilla bed behavior.
    save(DATA / 'loot_table/blocks/straw_bed.json', {
        'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{
            'type': 'minecraft:item', 'name': f'{MOD}:straw_bed', 'conditions': [
                {'condition': 'minecraft:block_state_property', 'block': f'{MOD}:straw_bed',
                 'properties': {'part': 'head', 'used': 'false'}},
                {'condition': 'minecraft:survives_explosion'},
            ],
        }]}],
    })
    save(ROOT / 'data/minecraft/tags/block/beds.json', {'replace': False, 'values': [f'{MOD}:straw_bed']})
    save(ASSETS / 'lang/en_us.json', {
        f'block.{MOD}.straw_bed': 'Straw Bed', f'stat.{MOD}.sleep_in_straw_bed': 'Times Slept in a Straw Bed',
        f'block.{MOD}.straw_bed.invalid_dimension': 'The straw bed falls apart in this dimension.',
    })
    save(ASSETS / 'lang/zh_cn.json', {
        f'block.{MOD}.straw_bed': '稻草床', f'stat.{MOD}.sleep_in_straw_bed': '使用稻草床睡觉的次数',
        f'block.{MOD}.straw_bed.invalid_dimension': '稻草床在这个维度散开了。',
    })


if __name__ == '__main__':
    main()
