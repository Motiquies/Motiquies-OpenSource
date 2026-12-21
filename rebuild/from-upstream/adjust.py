"""Transform local upstream inputs. No upstream data is stored in these rules."""
import copy
import io
import json
import zipfile


def adjust_data(group, path, data):
    """Apply group-specific legacy JSON rewrites to one archive member, leaving unmatched files unchanged."""
    if group == 'biomespy' or not path.endswith('.json'):
        return data
    if not path.startswith({
        'railways': 'data/railways/loot_table/',
        'tlm': 'assets/touhou_little_maid/patchouli_books/memorizable_gensokyo/en_us/entries/',
        'compressed': 'data/create_compressed/recipe/',
        'deco': 'data/createdeco/recipe/placard.json',
        'currency': 'data/createadditionallogistics/data_maps/item/currency.json',
        'ancient': 'data/minecraft/loot_table/chests/illager_mansion/'
    }[group]):
        return data
    if group == 'compressed' and not path.endswith(('/mixing/dough_block.json', '/sandpaper_polishing/polished_rose_quartz_block.json')):
        return data
    if group == 'ancient' and not path.endswith(('/library_chest.json', '/secret_room.json')):
        return data
    if group == 'tlm' and not path.endswith(('/spawn_maid.json', '/multiblocks_altar.json')):
        return data
    # Legacy Railways tracks only need edits for mod-owned or already conditional entries.
    if group == 'railways':
        owner = next((mid for mid in ('blue_skies', 'create_dd', 'natures_spirit')
                      if '/blocks/track_' + mid + '_' in path), None)
        if not owner and b'neoforge:mod_loaded' not in data:
            return data
    obj = json.loads(data)
    # Legacy loaders used different condition/ingredient shapes than NeoForge 1.21.1.
    if group == 'ancient':
        for pool in obj['pools']:
            for entry in pool['entries']:
                if any(f.get('options') == 'nova_structures:illagers_bane' for f in entry.get('functions', [])):
                    del entry['functions']
    elif group == 'compressed':
        for entry in obj['ingredients']:
            if 'fluid' in entry:
                entry.pop('nbt', None)
                values = dict(entry)
                entry.clear()
                entry.update({'type': 'neoforge:single', **values})
        obj['results'] = [{('id' if k == 'item' else k): v for k, v in r.items()} for r in obj['results']]
    elif group == 'currency':
        condition = obj.pop('neoforge:conditions')
        obj['values'] = {k: {'neoforge:conditions': condition, 'neoforge:value': v}
                         for k, v in obj['values'].items()}
    elif group == 'deco':
        for ingredient in obj['ingredients']:
            if 'id' in ingredient:
                ingredient['item'] = ingredient.pop('id')
    elif group == 'railways':
        conditions = obj.pop('conditions', None)
        if owner:
            conditions = [{'type': 'neoforge:mod_loaded', 'modid': owner}]
        if not conditions:
            return data
        # Biome's O Plenty was superseded by Oh The Biomes We've Gone.
        if conditions[0].get('modid') == 'byg':
            conditions = [{'type': 'neoforge:or', 'values': [
                {'type': 'neoforge:mod_loaded', 'modid': mid} for mid in ('byg', 'biomeswevegone')]}]
        obj['neoforge:conditions'] = [
            {('type' if k == 'condition' else k): v for k, v in condition.items()}
            for condition in conditions]
    elif group == 'tlm':
        obj['pages'] = [p for p in obj['pages'] if p.get('recipe_id') != 'touhou_little_maid:altar_recipe/spawn_box']
    text = json.dumps(obj, ensure_ascii=False, indent=2)
    # Compressed recipes historically omitted the trailing newline.
    return (text + ('' if group == 'compressed' else '\n')).encode()


def transform(group, source):
    """Rewrite every member of source through adjust_data and return the new archive bytes."""
    buf = io.BytesIO()
    with zipfile.ZipFile(source) as src, zipfile.ZipFile(buf, 'w') as out:
        for info in src.infolist():
            meta = copy.copy(info)
            if group == 'biomespy':
                # Strip left-to-right marks accidentally present in historical entry names.
                meta.filename = meta.filename.replace('\u200e', '')
            out.writestr(meta, adjust_data(group, meta.filename, src.read(info)))
    return buf.getvalue()
