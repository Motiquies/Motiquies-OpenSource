from test_bridge import *

def test(name):
    r=fresh(name)
    d=r/'.motiquies-update'
    def unchanged(v='3.4.3',current=oldmenu):
        assert digest(r/MENU)==current and read(r,'current')==v and not (d/'pending').exists()
    def active(v=BRIDGE):
        assert read(r,'pending')==v and not (d/'hold').exists()
    if name=='disabled':
        write(r,'config/motiquies-auto-update.txt','off')
        stage(r,'boot','nonet')
        unchanged()
    elif name=='old-engine-522':
        stage(r,'boot','mirror')
        unchanged()
        stage(r,'boot')
        active()
    elif name=='hold':
        write(r,'.motiquies-update/hold','')
        stage(r,'boot','nonet')
        unchanged()
        assert (d/'hold').is_file()
    elif name=='bad-signature':
        stage(r,'boot','invalid')
        unchanged()
    elif name=='disabled-mod':
        write(r,MENU+'.disabled','user disabled')
        stage(r,'boot')
        unchanged()
    else:
        if name=='preferences':
            p=r/CONFIG
            write(r,CONFIG,p.read_bytes().replace(b'true',b'false',1).replace(b'{',b'{\n  "unknown_setting": "custom",',1))
            wanted=p.read_bytes().replace(b'3.4.3',b'3.5.0')
        if name=='custom-title':
            p=r/CONFIG
            wanted=p.read_bytes().replace(b'Motiquies 3.4.3',b'personal custom')
            write(r,CONFIG,wanted)
        if name=='custom-updater':
            with zipfile.ZipFile(r/UP,'a') as z:z.writestr('personal-note.txt','mine')
            original=digest(r/UP)
        stage(r,'boot')
        active()
        if name in ['rollback-bridge','bad-core']:
            if name=='bad-core':
                result=stage(r,BRIDGE,'badcore')
                assert 'core=false' in result and 'RECEIPT' in result
            stage(r,'boot','nonet')
            assert (d/'hold').exists() and digest(r/UP)==legacy
            unchanged()
        elif name=='custom-updater':
            assert 'CUSTOM' in stage(r,BRIDGE)
            assert digest(r/UP)==original
        elif name=='paused':
            write(r,'config/motiquies-auto-update.txt','off')
            assert 'PAUSED' in stage(r,BRIDGE,'nonet')
            stage(r,'boot','nonet')
            assert digest(r/UP)==legacy and read(r,'current')==BRIDGE
            write(r,'config/motiquies-auto-update.txt',private['config/motiquies-auto-update.txt'])
            assert 'READY' in stage(r,BRIDGE)
            stage(r,'boot','nonet')
            active(FINAL)
        elif name=='missing-worker':
            assert 'core=true' in stage(r,BRIDGE,'ok','end')
            stage(r,'boot','nonet')
            assert read(r,'current')==BRIDGE and digest(r/UP)==legacy
            assert 'READY' in stage(r,BRIDGE)
            stage(r,'boot','nonet')
            active(FINAL)
        elif name in ('timeout','invalid','badengine','badrange','corrupt'):
            expected={'invalid':'SIGNATURE','timeout':'TIMEOUT','badengine':'ENGINE_DIGEST','badrange':'CONTENT','corrupt':'DIGEST'}[name]
            assert expected in stage(r,BRIDGE,name) and expected in read(r,'failure.txt')
            assert not (d/'forward-3.5.0'/'complete.index').exists()
            compare(r,'3.4.3')
            assert 'READY' in stage(r,BRIDGE,'ok')
            stage(r,'boot','nonet')
            active(FINAL)
            compare(r,BRIDGE)
        else:
            assert 'READY' in stage(r,BRIDGE)
            if name=='cached-damage':
                f=d/'forward-3.5.0'/digest(feeds/doll)
                assert f.exists()
                f.write_bytes(b'broken')
                stage(r,'boot','stopdoll')
                assert 'TIMEOUT' in read(r,'failure.txt')
                unchanged(BRIDGE,digest(dist/P(MENU).name))
                stage(r,'boot','mirror')
            elif name=='cached-plan':
                write(d,'forward-3.5.0/complete.index','not an index')
                stage(r,'boot','invalid')
                unchanged(BRIDGE,digest(dist/P(MENU).name))
                assert 'SIGNATURE' in read(r,'failure.txt')
                stage(r,'boot')
            elif name=='local-conflict':
                jar=r/'mods/maid_restaurant-0.2.9+motiquies-metadata.1.jar'
                assert jar.is_file()
                jar.unlink() # test fixture link only
                write(r,'mods/'+jar.name,'was edited by the user')
                stage(r,'boot','nonet')
                unchanged(BRIDGE,digest(dist/P(MENU).name))
                assert 'LOCAL_CONFLICT' in read(r,'failure.txt') and jar.read_bytes()==b'was edited by the user'
                assert 'LOCAL_CONFLICT' in stage(r,BRIDGE,'nonet')
            elif name=='hold-before-install':
                write(d,'hold','')
                stage(r,'boot','nonet')
                unchanged(BRIDGE,digest(dist/P(MENU).name))
                assert 'HOLD' in stage(r,BRIDGE,'nonet')
            elif name=='rollback-final':
                stage(r,'boot','nonet');active(FINAL)
                stage(r,'boot','nonet')
                assert (d/'hold').exists() and 'ROLLBACK' in read(r,'failure.txt')
                unchanged(BRIDGE,digest(dist/P(MENU).name))
                compare(r,'3.4.3')
                assert 'HOLD' in stage(r,BRIDGE,'nonet')
            elif name in ['preferences','custom-title']:
                stage(r,'boot','nonet')
                active(FINAL)
                assert p.read_bytes()==wanted
            else:raise ValueError(name)
    for path,data in private.items():
        if not (name=='disabled' and path=='config/motiquies-auto-update.txt'):assert (r/path).read_bytes()==data
    print('PASS',name,flush=True)
    return name,r.name

if __name__=='__main__':
    tests=['disabled','hold','bad-signature','disabled-mod','old-engine-522','bad-core','rollback-bridge',
           'custom-updater','paused','missing-worker','timeout','invalid','badengine','badrange','corrupt',
           'cached-damage','cached-plan','local-conflict','hold-before-install','rollback-final','preferences','custom-title']
    if sys.argv[1:]:tests=sys.argv[1:]
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        results=dict(pool.map(test,tests))
    write(out,'failures-tested.json',json.dumps(results,indent=2))
