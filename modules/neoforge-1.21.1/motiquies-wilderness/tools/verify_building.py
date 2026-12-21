"""Check all 26.3 colored shapes and the survival-visible resources in a built JAR."""

from pathlib import Path
import json
import sys
from zipfile import ZipFile


MOD = 'motiquies_wilderness'
COLORS = ('white', 'orange', 'magenta', 'light_blue', 'yellow', 'lime', 'pink', 'gray',
          'light_gray', 'cyan', 'purple', 'blue', 'brown', 'green', 'red', 'black')
JAR = Path(__file__).resolve().parents[1] / 'build/libs/motiquies_wilderness-0.1.0-isolated.jar'


def verify(path):
    """Assert the built JAR contains all colored shape resources, recipes, tags, and loot tables."""
    with ZipFile(path) as archive:
        assert archive.testzip() is None

        def read(path):
            """Load a JSON entry from the archive."""
            return json.loads(archive.read(path))

        def recipe(name):
            """Load one generated recipe JSON from the archive."""
            return read(f'data/{MOD}/recipe/{name}.json')

        vibration = set(read('data/minecraft/tags/block/dampens_vibrations.json')['values'])
        # Every color has wool and concrete stairs/slabs with the expected crafting result and shape count.
        for color in COLORS:
            for material in ('wool', 'concrete'):
                for shape, count in (('stairs', 4), ('slab', 6)):
                    input_id = f'minecraft:{color}_{material}'
                    name = f'{color}_{material}_{shape}'
                    item_id = f'{MOD}:{name}'
                    data = recipe(name)
                    assert data['result'] == {'id': item_id, 'count': count}
                    assert data['key']['#']['item'] == input_id
                    assert len(''.join(data['pattern']).replace(' ', '')) == (6 if shape == 'stairs' else 3)
                    # Only wool shapes dampen vibrations; concrete shapes use stonecutting.
                    assert (item_id in vibration) == (material == 'wool')
                    assert read(f'assets/{MOD}/blockstates/{name}.json')['variants']
                    assert read(f'assets/{MOD}/models/item/{name}.json')['parent'] == f'{MOD}:block/{name}'
                    assert read(f'data/{MOD}/loot_table/blocks/{name}.json')['pools']
                    if material == 'concrete':
                        cut = recipe(f'{name}_stonecutting')
                        assert cut['ingredient'] == {'item': input_id}
                        assert cut['result'] == {'id': item_id, 'count': 1 if shape == 'stairs' else 2}

        assert recipe('poplar_planks')['result'] == {'id': f'{MOD}:poplar_planks', 'count': 4}
        assert recipe('poplar_stairs')['result']['count'] == 4
        assert recipe('poplar_slab')['result']['count'] == 6
        assert f'assets/{MOD}/textures/block/poplar_planks.png' in archive.namelist()
        # Vanilla textures must be referenced, not bundled into the addon JAR.
        assert 'assets/minecraft/textures/block/red_wool.png' not in archive.namelist()


if __name__ == '__main__':
    verify(Path(sys.argv[1]) if len(sys.argv) > 1 else JAR)
    print('64 colored shapes, 96 shape recipes, vibration tags, loot, models and first poplar recipes verified')
