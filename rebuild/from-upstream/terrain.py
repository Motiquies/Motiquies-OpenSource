"""Local namespace conversion using only JSON read from verified inputs."""
import json

DATA = 'overrides/kubejs/data/'
PREFIX = DATA + 'mechanomania_frontier/'
FALLBACKS = {'dimension_type/overworld.json', 'worldgen/noise_settings/overworld.json'}


def encode(obj):
    """Serialize JSON with two-space indentation and a trailing newline as UTF-8 bytes."""
    return (json.dumps(obj, indent=2, ensure_ascii=False) + '\n').encode()


def terrain_names(files):
    """Return client file keys belonging to the mechanomania_frontier namespace."""
    return {key for key in files if key.startswith(PREFIX)}


def make_frontier(archive, names):
    """Yield converted terrain JSON mapping frontier resources into the local namespace."""
    mapping = {}
    locations = {}
    for key in names:
        suffix = key[len(PREFIX):]
        if suffix.startswith(('worldgen/density_function/', 'worldgen/noise/')):
            _, registry, domain, tail = suffix.split('/', 3)
            locations[key] = DATA + f'{domain}/worldgen/{registry}/{tail}'
            mapping[domain + ':' + tail[:-5]] = 'mechanomania_frontier:' + domain + '/' + tail[:-5]
        else:
            locations[key] = DATA + 'minecraft/' + suffix.replace('frontier.json', 'overworld.json').replace(
                'tectonic.json', 'overworld.json')

    def visit(node):
        """Recursively rewrite namespace references and unwrap lava-tunnel cache_2d nodes."""
        # Sorted iteration and fixed mappings keep generated archives deterministic.
        if isinstance(node, str):
            return mapping.get(node, node)
        if isinstance(node, list):
            return [visit(x) for x in node]
        if isinstance(node, dict):
            if key.endswith('/density_function/tectonic/lava_tunnel/ridges.json') and node.get('type') == 'minecraft:cache_2d':
                return visit(node['argument'])
            return {key: visit(value) for key, value in node.items()}
        return node

    for key, source in sorted(locations.items()):
        if source not in archive.NameToInfo:
            continue
        value = visit(json.loads(archive.read(source)))
        if key.endswith('/dimension/frontier.json'):
            value['type'] = 'mechanomania_frontier:frontier'
            value['generator']['settings'] = 'mechanomania_frontier:tectonic'
        yield key, encode(value)


def overworld():
    """Return a standard overworld dimension JSON used as a terrain fallback."""
    return encode(dict(type='minecraft:overworld', generator=dict(
        type='minecraft:noise', biome_source=dict(type='minecraft:multi_noise', preset='minecraft:overworld'),
        settings='minecraft:overworld')))
