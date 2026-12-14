"""Mechanomania-owned input stays local. Only publish the operations."""
import json
import re
from zipfile import ZipFile
from terrain import encode, DATA


def extras(archive, files, available):
    connected = next(sha for name, (sha, _) in files.items()
                     if name.startswith('overrides/mods/') and 'create_connected-1.3.3' in name)
    for name, (_, recipe) in files.items():
        if recipe or not name.startswith('overrides/kubejs/'):
            continue
        if name.startswith(DATA + 'create_connected/loot_table/blocks/dye_depot_') and connected in available:
            with ZipFile(available[connected]) as src:
                obj = json.loads(src.read(name[len('overrides/kubejs/'):]))
                obj['neoforge:conditions'] = [{'type': 'neoforge:mod_loaded', 'modid': 'dye_depot'}]
                yield name, encode(obj)

        elif name in archive.NameToInfo:
            if name.startswith((DATA + 'minecraft/worldgen/biome/', DATA + 'c6c/worldgen/biome/')):
                data = archive.read(name).decode().replace('\r\n', '\n')
                data, removed = re.subn(r'(?m)^,\n', '', data)
                data = re.sub(r',(?=\s*\])', '', data)
                yield name, (data.rstrip() + ('' if removed else '\n')).encode()
            elif name.startswith((DATA + 'create_compressed/recipe/', DATA + 'createdieselgenerators/recipe/')):
                obj = json.loads(archive.read(name))
                yield name, encode({'neoforge:conditions': [{'type': 'neoforge:false'}], **obj})
            elif name.startswith(DATA + 'touhou_little_maid/curios/'):
                text = archive.read(name).decode().replace('\r\n', '\n')
                yield name, re.sub(r'(?m)^ +"scroll",\n', '', text).rstrip().encode()
            elif name == 'overrides/kubejs/config/client.json':
                obj = json.loads(archive.read(name))
                obj['window_title'] = 'Motiquies 3.4.0-RC3'
                yield name, encode(obj)
            elif name == DATA + 'tectonic/worldgen/density_function/lava_tunnel/ridges.json':
                def unwrap(node):
                    if not isinstance(node, dict):
                        return node
                    if node.get('type') == 'minecraft:cache_2d':
                        return unwrap(node['argument'])
                    return {k: unwrap(v) for k, v in node.items()}
                yield name, encode(unwrap(json.loads(archive.read(name)))).rstrip().replace(b'\n', b'\r\n')
            elif name in ('overrides/kubejs/assets/tooltips/lang/zh_cn.json',
                          'overrides/kubejs/client_scripts/tooltips.js',
                          'overrides/kubejs/server_scripts/common.js',
                          'overrides/kubejs/server_scripts/createages.js'):
                lines = archive.read(name).decode().splitlines()
                if name.endswith('zh_cn.json'):
                    del lines[20]
                elif name.endswith('tooltips.js'):
                    del lines[126:138]
                elif name.endswith('common.js'):
                    lines.insert(38, '  event.remove({ id: "createdieselgenerators:crushing/wood_chip_barrels" });')
                else:
                    lines[80:80] = [f"    'fluidlogistics:{k}'," for k in
                                    ('water_containing_copper_casing', 'faucet', 'fluid_pump')]
                    lines[60:60] = [f'    "fluidlogistics:{k}",' for k in
                                    ('smart_faucet', 'multi_fluid_tank', 'horizontal_multi_fluid_tank', 'multi_fluid_access_port')]
                # Match the historical editor's line endings only around touched ranges.
                lf = set()
                if name.endswith('common.js'):
                    lf.update(range(36, 40))
                if name.endswith('createages.js'):
                    lf.update(range(56, 65))
                    lf.update(range(80, 88))
                text = ''.join(line + ('\n' if i in lf else '\r\n') for i, line in enumerate(lines))
                yield name, (text if name.endswith('.js') else text.rstrip()).encode()
