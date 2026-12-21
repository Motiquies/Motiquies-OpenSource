"""Build the add-on using local SDK inputs. Never bundle the upstream mods."""
import hashlib, json, os, subprocess, sys, tempfile, zipfile
from pathlib import Path
from itertools import product
from sprites import draw

here=Path(__file__).resolve().parent
ns='motiquies_dnd'
files={}
def emit(path,obj):
    """Serialize one generated JSON entry into the in-memory file map."""
    assert path not in files, path
    files[path]=(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()

def rid(s):
    """Prefix an unnamespaced ID with the addon namespace."""
    return s if ':' in s else ns+':'+s
def ingredient(s):
    """Return a tag ingredient for '#' references or an item ingredient otherwise."""
    return {'tag':s[1:]} if s.startswith('#') else {'item':rid(s)}
def result(s,n=1):
    """Return a recipe result object with the namespaced item ID."""
    return dict(id=rid(s),count=n)
def recipe(path,kind,**fields):
    """Write a recipe JSON under the addon recipe directory."""
    emit(f'data/{ns}/recipe/{path}.json',dict(type=kind,**fields))
def shaped(item,rows,**keys):
    """Write a shaped crafting recipe for an item."""
    recipe(item,'minecraft:crafting_shaped',pattern=rows,key={k:ingredient(v) for k,v in keys.items()},result=result(item))
def process(out,kind,items,count=1,**extra):
    """Write a Create processing recipe from the given item/tag or fluid ingredients."""
    recipe(out,'create:'+kind,ingredients=[ingredient(i) if isinstance(i,str) else i for i in items],results=[result(out,count)],**extra)
def assembly(out,base,parts,loops):
    """Write a Create sequenced-assembly recipe with deploying steps and an incomplete transition item."""
    mid='incomplete_'+out
    steps=[dict(type='create:deploying',ingredients=[ingredient(mid),ingredient(i)],results=[result(mid)]) for i in parts]
    recipe(out,'create:sequenced_assembly',ingredient=ingredient(base),transitional_item=result(mid),
           sequence=steps,loops=loops,results=[result(out)])
def recipes():
    """Generate all tin, bronze, mithril, lapis, and machine recipes."""
    # A second route for already generated chunks, with no terrain retro-generation.
    process('raw_tin','mixing',['create:crushed_raw_zinc','minecraft:clay_ball','minecraft:gravel'],heat_requirement='heated')
    for i in ['tin_ore','deepslate_tin_ore','raw_tin','create:crushed_raw_tin']:
        for furnace,t in [('smelting',200),('blasting',100)]:
            recipe(furnace+'/'+i.split(':')[-1],'minecraft:'+furnace,ingredient=ingredient(i),result=result('tin_ingot'),experience=0.7,cookingtime=t)
    recipe('tin_nugget','minecraft:crafting_shapeless',ingredients=[ingredient('tin_ingot')],result=result('tin_nugget',9))
    shaped('tin_ingot',['TTT']*3,T='tin_nugget')
    shaped('lapis_alloy',['TL','LT'],T='tin_nugget',L='minecraft:lapis_lazuli')
    process('bronze_ingot','mixing',['minecraft:copper_ingot']*3+['tin_ingot','create:zinc_ingot'],2,heat_requirement='superheated')
    recipe('spectral_ruby','minecraft:crafting_shapeless',ingredients=[ingredient('minecraft:amethyst_shard')]+[ingredient('minecraft:glowstone_dust')]*8,result=result('spectral_ruby'))
    process('polished_spectral_ruby','sandpaper_polishing',['spectral_ruby'])
    process('chromatic_compound','mixing',['create:powdered_obsidian']*4+['create:polished_rose_quartz','polished_spectral_ruby'],2,heat_requirement='superheated')
    process('mithril_ingot','mixing',['#c:ingots/steel','bronze_ingot','chromatic_compound']+['create:experience_nugget']*4+
            [dict(type='neoforge:tag',tag='c:glowberry_milkshakes',amount=500)],heat_requirement='superheated')
    for metal in ['lapis','bronze','mithril']:
        process(metal+'_sheet','pressing',[metal+('_alloy' if metal=='lapis' else '_ingot')])
    process('bronze_casing','item_application',['#c:stripped_logs','bronze_ingot'])
    process('mithril_casing','item_application',['#c:storage_blocks/steel','mithril_sheet'])
    for tool,material in [('drill','bronze_ingot'),('saw','bronze_sheet')]:
        shaped('bronze_'+tool,[' B ','BSB',' C '],B=material,S='#c:ingots/steel',C='bronze_casing')
    assembly('inductive_mechanism','createdeco:zinc_sheet',['create:cogwheel']*2+['create:zinc_nugget','minecraft:slime_ball'],2)
    assembly('integrated_circuit','lapis_sheet',['minecraft:redstone','minecraft:quartz','create:brass_nugget'],4)
    assembly('integrated_mechanism','create:brass_sheet',['integrated_circuit','create:cogwheel','create:electron_tube'],4)
    shaped('kinetic_motor',['SCM'],S='create:shaft',C='create:andesite_casing',M='inductive_mechanism')
    shaped('accelerator_motor',['SCM'],S='create:shaft',C='create:brass_casing',M='integrated_mechanism')

blocks={'kinetic_motor':'运动马达','accelerator_motor':'加速马达','bronze_drill':'青铜钻头','bronze_saw':'青铜动力锯',
        'bronze_casing':'青铜机壳','mithril_casing':'秘银机壳','tin_ore':'锡矿石','deepslate_tin_ore':'深层锡矿石'}
items={'raw_tin':'粗锡','tin_ingot':'锡锭','tin_nugget':'锡粒',
       'bronze_ingot':'强青铜锭','bronze_sheet':'强青铜板',
       'mithril_ingot':'工业秘银锭','mithril_sheet':'工业秘银板',
       'lapis_alloy':'青金合金','lapis_sheet':'青金合金板',
       'spectral_ruby':'光灵红宝石','polished_spectral_ruby':'磨制光灵红宝石',
       'chromatic_compound':'异彩化合物','inductive_mechanism':'感应构件',
       'integrated_mechanism':'集成构件','integrated_circuit':'集成电路'}
for name in ('inductive_mechanism','integrated_mechanism','integrated_circuit'):
    items['incomplete_'+name]='未完成的'+items[name]

def resources():
    """Generate item/block sprites, models, blockstates, loot, lang files, tags, and tin worldgen."""
    a=f'assets/{ns}/'
    lang={}
    # Items use generated sprites and plain item/generated models.
    for k,cn in items.items():
        lang['item.'+ns+'.'+k]=cn
        files[a+'textures/item/'+k+'.png']=draw(k)
        emit(a+'models/item/'+k+'.json',dict(parent='minecraft:item/generated',textures={'layer0':ns+':item/'+k}))
    for k,cn in blocks.items():
        lang['block.'+ns+'.'+k]=cn
        variants={}
        if k.endswith(('ore','casing')):
            # Ores and casings are full cube blocks with their own block texture.
            texture=ns+':block/'+k
            files[a+'textures/block/'+k+'.png']=draw(k)
            emit(a+'models/block/'+k+'.json',dict(parent='minecraft:block/cube_all',textures={'all':texture}))
            emit(a+'models/item/'+k+'.json',dict(parent=ns+':block/'+k))
            variants['']=dict(model=ns+':block/'+k)
        else:
            # Motors, drills, and saws reuse Create's block models/textures and provide facing variants.
            saw=k=='bronze_saw'
            drill=k=='bronze_drill'
            base='create:block/'+('mechanical_saw' if saw else 'mechanical_drill' if drill else 'creative_motor')+'/'
            if not drill and not saw:files[a+'textures/block/'+k+'.png']=draw(k)
            tex={'gearbox':ns+':block/bronze_casing','particle':ns+':block/bronze_casing'} if drill or saw else {
                 '5':'create:block/'+('brass_casing' if k=='accelerator_motor' else 'andesite_casing'),
                 '6':ns+':block/'+k}
            emit(a+'models/item/'+k+'.json',dict(parent=base+'item',textures=tex))
            for f,rot in dict(north=180,south=0,east=270,west=90,up=0,down=0).items():
                vert=f in ('up','down')
                for axis,flip in (product([False,True],repeat=2) if saw and vert else [(False,False)]):
                    key='facing='+f
                    if saw and vert:key+=f',axis_along_first={axis},flipped={flip}'.lower()
                    shape=('vertical' if vert else 'horizontal') if saw else ('block_vertical' if vert and not drill else 'block')
                    model=k+'_'+shape
                    path=a+'models/block/'+model+'.json'
                    if path not in files:emit(path,dict(parent=base+shape,textures=tex))
                    x=180 if f=='down' else 90 if drill and not vert else 0
                    y=(270*axis+180*flip)%360 if vert else (rot+180*drill)%360
                    variants[key]=dict(model=ns+':block/'+model,x=x,y=y)
        emit(a+'blockstates/'+k+'.json',dict(variants=variants))
        drop=dict(type='minecraft:item',name=rid(k))
        # Ore loot uses silk touch or fortune-scaled raw tin drops.
        if k.endswith('ore'):
            drop=dict(type='minecraft:alternatives',children=[dict(drop,conditions=[{'condition':'minecraft:match_tool','predicate':{'predicates':{'minecraft:enchantments':[{'enchantments':'minecraft:silk_touch','levels':{'min':1}}]}}}]),
                dict(type='minecraft:item',name=rid('raw_tin'),functions=[dict(function='minecraft:apply_bonus',enchantment='minecraft:fortune',formula='minecraft:ore_drops')])])
        emit(f'data/{ns}/loot_table/blocks/{k}.json',dict(type='minecraft:block',pools=[dict(rolls=1,entries=[drop],conditions=[dict(condition='minecraft:survives_explosion')])]))
    emit(a+'lang/zh_cn.json',lang)
    emit(a+'lang/en_us.json',{k:k.split('.')[-1].replace('_',' ').title() for k in lang})
    for tag,entries in [('mineable/pickaxe',blocks),('needs_stone_tool',['tin_ore','deepslate_tin_ore'])]:
        emit('data/minecraft/tags/block/'+tag+'.json',dict(replace=False,values=list(map(rid,entries))))
    # Only new terrain in overworld biomes. Existing chunks get the mixing route.
    targets=[dict(target=dict(predicate_type='minecraft:tag_match',tag='minecraft:'+tag+'_ore_replaceables'),state=dict(Name=rid(prefix+'tin_ore'))) for tag,prefix in [('stone',''),('deepslate','deepslate_')]]
    emit(f'data/{ns}/worldgen/configured_feature/tin.json',dict(type='minecraft:ore',config=dict(size=6,discard_chance_on_air_exposure=0,targets=targets)))
    emit(f'data/{ns}/worldgen/placed_feature/tin.json',dict(feature=rid('tin'),placement=[
        dict(type='minecraft:count',count=4),dict(type='minecraft:in_square'),
        dict(type='minecraft:height_range',height=dict(type='minecraft:uniform',min_inclusive=dict(absolute=-32),max_inclusive=dict(absolute=64))),dict(type='minecraft:biome')]))
    emit(f'data/{ns}/neoforge/biome_modifier/tin.json',dict(type='neoforge:add_features',biomes='#minecraft:is_overworld',features=rid('tin'),step='underground_ores'))

def build(javac,sdk,flywheel,output):
    """Verify pinned tool inputs, generate all resources, compile two Java classes, and write the JAR."""
    client=sdk/'neoforge-21.1.248-client.jar'
    # Only the reviewed Create, NeoForge client, and Flywheel binaries may be compiled against.
    for p,digest in [(sdk/'create-1.21.1-6.0.10.jar','ef87fe5709f1ba1f5b8bb20a2925b5afb4669e178fd6d8bf10c167759eefe37a'),
                     (client,'01ba27020f208050884661ff393be3c392e02853d91825f9d5f1bb694282e83b'),
                     (flywheel,'31dda15c205eb596d3b3449ef03f6af7363a6cd35b3da4bfe916b304f9e5337e')]:
        if hashlib.sha256(p.read_bytes()).hexdigest()!=digest:raise ValueError(p)
    files.clear()
    resources()
    recipes()
    # Normalize metadata and license line endings to LF before packaging.
    files['META-INF/neoforge.mods.toml']=(here/'neoforge.mods.toml').read_bytes().replace(b'\r\n',b'\n')
    files['LICENSE']=(here/'LICENSE').read_bytes().replace(b'\r\n',b'\n')
    with tempfile.TemporaryDirectory() as folder:
        cp=os.pathsep.join(map(str,[client,sdk/'*',flywheel]))
        # Omit debug info (-g:none) and annotation processing for compact deterministic classes.
        subprocess.run([javac,'-proc:none','--release','21','-g:none','-encoding','UTF-8','-cp',cp,'-d',folder,here/'Legacy.java',here/'LegacyClient.java'],check=True)
        for f in Path(folder).rglob('*.class'):files[f.relative_to(folder).as_posix()]=f.read_bytes()
    with zipfile.ZipFile(output,'w') as z:
        # Sorted entries and default 1980 ZipInfo timestamps keep the JAR reproducible.
        for k,v in sorted(files.items()): z.writestr(zipfile.ZipInfo(k),v)
    print(hashlib.sha256(output.read_bytes()).hexdigest(),output)

if __name__=='__main__': build(*map(Path,sys.argv[1:]))
