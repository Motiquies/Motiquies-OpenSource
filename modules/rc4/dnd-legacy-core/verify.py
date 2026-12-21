"""Check a built candidate and optional isolated gameplay evidence, without touching the game."""
import json, sys, zipfile
from pathlib import Path
from hashlib import sha256

def check(jar, evidence=None):
    """Verify a built addon JAR and, when given, the isolated JEI evidence files."""
    prefix='motiquies_dnd:'
    with zipfile.ZipFile(jar) as z:
        assert z.testzip() is None
        names=set(z.namelist())
        assert len(names)==len(z.namelist())
        # Only addon assets/data, metadata, classes, and LICENSE may be packaged (no fixtures/probes).
        assert all(k.startswith(('assets/motiquies_dnd/','data/','META-INF/','moe/motiquies/legacy/')) or k=='LICENSE' for k in names)
        assert not any('fixture' in k.lower() or 'probe' in k.lower() for k in names)
        data={k:json.loads(z.read(k)) for k in names if k.endswith('.json')}
        sprites=[z.read(k) for k in names if k.endswith('.png')]
        # Exactly 24 distinct 16x16 PNG sprites must be present, with valid PNG signatures/IHDR sizes.
        assert len(sprites)==len(set(sprites))==24
        assert all(b.startswith(b'\x89PNG\r\n\x1a\n') and b[16:24]==b'\0\0\0\x10'*2 for b in sprites)
        for key,model in data.items():
            if '/models/' not in key:continue
            for value in model.get('textures',{}).values():
                if value.startswith(prefix):
                    assert f'assets/motiquies_dnd/textures/{value[len(prefix):]}.png' in names
    base='assets/motiquies_dnd/'
    recipes={prefix+k.split('/recipe/')[1][:-5]:v for k,v in data.items() if k.startswith('data/motiquies_dnd/recipe/')}
    assert len(recipes)==29
    cn=data[base+'lang/zh_cn.json']
    en=data[base+'lang/en_us.json']
    assert cn.keys()==en.keys() and len(cn)==26
    ids={prefix+k.split('.')[-1] for k in cn}
    for k in cn:
        name=k.split('.')[-1]
        assert base+'models/item/'+name+'.json' in names
        if k.startswith('block.'):
            assert 'data/motiquies_dnd/loot_table/blocks/'+name+'.json' in names
            for state in data[base+'blockstates/'+name+'.json']['variants'].values():
                assert base+'models/'+state['model'].split(':')[1]+'.json' in names
    for key,value in recipes.items():
        if value['type']=='create:sequenced_assembly':
            # Sequenced assemblies must complete exactly 8 or 12 deploying steps per loop.
            assert len(value['sequence'])*value['loops']==(8 if key.endswith('inductive_mechanism') else 12)
            assert value['transitional_item']['id'] in ids
    if evidence:
        read=lambda name:(evidence/name).read_text('utf8').splitlines()
        # JEI evidence proves only the reviewed recipes/items appear and the drill filter is focused.
        assert set(read('client.txt'))==recipes.keys()
        assert set(read('filter0.txt'))==ids
        assert len(read('filter2.txt'))==97 and set(read('filter1.txt'))==ids|set(read('filter2.txt'))
        assert read('filter3.txt')==[prefix+'bronze_drill']
        assert recipes.keys() <= {row.split('\t')[1] for row in read('categories.tsv') if '\t' in row}
        for machine in ['bronze_drill','bronze_saw','kinetic_motor','accelerator_motor']:
            assert prefix+machine+'\tOUTPUT\tminecraft:crafting\t1' in read('focus.tsv')
    print(sha256(jar.read_bytes()).hexdigest(),len(ids),'items',len(recipes),'recipes', 'JEI verified' if evidence else 'package only')

def gameplay(folder):
    """Verify saved isolated gameplay logs for machine ticks, persistence, inventories, and stress."""
    initial=(folder/'initial.tsv').read_text('utf8').splitlines()
    restart=(folder/'restart.tsv').read_text('utf8').splitlines()
    # Both initial and restart logs must show active machines and their persisted state.
    for lines in [initial,restart]:
        for machine in ['bronze_drill','bronze_saw','kinetic_motor','accelerator_motor']:
            item='motiquies_dnd:'+machine
            for tick in (25,104):
                actors=int(machine.startswith('bronze_'))
                before=f'assembled {tick} {machine} active=true rpm=16.0 actors={actors} blocks=1 angle='
                assert any(s.startswith(before) and float(s[len(before):])!=0 for s in lines)
            for tick in (72,152):
                assert f'restored {tick} {machine} block={item} valid=true count=[{item}*1]' in lines
        assert lines.count('restored value 2=-19')==lines.count('restored value 3=139')==2
        assert lines.count('stored 5 rpm=-23.0 value=-23')==lines.count('stored 6 rpm=157.0 value=157')==2
        assert 'idle 8 input=minecraft:oak_planks*64 filter=minecraft:oak_slab*1 bottom=false' in lines
    # The restart log differs from the initial log by consuming its input and resumed drops.
    assert 'idle 190 input=minecraft:oak_planks*64 filter=minecraft:oak_slab*1 bottom=false' in initial
    assert 'idle 190 input=minecraft:air*0 filter=minecraft:oak_slab*1 bottom=false' in restart
    assert sum(int(s.split('*')[-1]) for s in restart if s.startswith('resumed drop minecraft:oak_slab*'))==128
    assert 'board 0 max=32 value=-23' in initial and 'board 1 max=256 value=157' in initial
    def compare(lines):
        """Assert the shared machine-network and inventory-transfer trace expectations."""
        assert 'recipeCount=29' in lines
        for text in ['5 0 rpm=8.0 capacity=1.5','5 1 rpm=16.0 capacity=0.0',
                     '20 0 rpm=32.0 capacity=1.5','20 1 rpm=256.0 capacity=0.0',
                     '550 0 rpm=-32.0 capacity=1.5','550 1 rpm=-256.0 capacity=0.0',
                     'insert 8 remainder=0','insert 9 remainder=63']:
            assert text in lines, text
        for i in (2,3):
            assert any(s.startswith(f'20 {i} ') and 'tool=0.0 stress=12.0 over=true' in s for s in lines)
        for i in (4,6):
            assert any(s.startswith(f'20 {i} ') and 'stress=12.0 over=false target=Block{minecraft:air}' in s for s in lines)
        assert sum(int(s.split('*')[-1]) for s in lines if s.startswith('drop ') and 'minecraft:oak_slab*' in s)==130
    compare(initial)
    assert 'tin=37 deep=25' in initial
    for name in ('inductive_mechanism','integrated_circuit','integrated_mechanism'):
        assert f'finished motiquies_dnd:{name} -> motiquies_dnd:{name}*1' in initial
    for name in ('kinetic_motor','accelerator_motor','bronze_drill','bronze_saw'):
        item='motiquies_dnd:'+name
        assert f'craft {item} choices=[{item}] output={item}*1' in initial
    for mixer in ('standard','gold'):
        for name,count in [('raw_tin',1),('bronze_ingot',2),('chromatic_compound',2),('mithril_ingot',1)]:
            row=f'mix {mixer} {name} -> motiquies_dnd:{name}*{count} tank=0 input=minecraft:air*0'
            assert row in initial,row
    print('Gameplay evidence verified')

if __name__=='__main__':
    # Verification relies on assert statements, so refuse to run under python -O.
    if not __debug__: raise SystemExit('Assertions required')
    check(*map(Path,sys.argv[1:]))
    if len(sys.argv)==3:
        folder=Path(sys.argv[2])
        gameplay(folder)
        # Optional Android evidence must also pass package checks and report a clean stage exit.
        if (folder/'android').exists():
            check(Path(sys.argv[1]),folder/'android')
            assert (folder/'android'/'stage').read_text('utf8')=='exited'
