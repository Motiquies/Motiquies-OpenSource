"""Build independent 3.5.1 downloads from locked release inputs. Does not publish, sign or access the network."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import shutil
import tempfile
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED,ZIP_STORED
from compile_release import VERSION, MENU, BOOT, FOOD, RETRY, LOCK, CFG, checked, digest, external, require

NAME = "Motiquies"
SIZES = "patch/rc4b-sizes.json"
NORMAL = f"Motiquies-{VERSION}-CurseForge.zip"
PORTABLE = f"Motiquies-{VERSION}-PCL2-portable.zip"
REQUIRED = {key for key in [MENU,FOOD,RETRY,BOOT]}


def change(text, old, new):
    require(text.count(old)==1, "Expected one match for " + old[:55])
    return text.replace(old,new)


def installer(payload, size, sha):
    """Strengthen the original interrupted-install handler. Preserve reparse-point and launcher checks."""
    text=payload.decode("utf-8-sig").replace("\r\n","\n")
    text=change(text,LOCK["standard350"],sha)
    text=change(text,"SIZE=int('736207464')",f"SIZE=int('{size}')")
    text=change(text,"VERSION='Motiquies 3.5.0'",f"VERSION='{NAME}'")
    text=text.replace("3.5.0",VERSION)
    text=change(text,'Recover the RC4B first install.', 'Recover an interrupted Motiquies installation.')
    text=change(text,"    if done.is_file()and not pack.exists():return 'installed'", """    owner=local(root,root/'patch/motiquies-first-install-351')
    if done.is_file()and not pack.exists():return 'installed'
    if done.is_file()and pack.exists():
        raise RuntimeError('原安装已完成。新版请解压到新的空目录，旧游戏原样保留。')
    owned=owner.is_file() and owner.stat().st_size==64 and owner.read_bytes()==PACK.encode('ascii')
    if pack.exists() and instance.exists() and not owned:
        raise RuntimeError('同名 Motiquies 已存在。请另解压到空目录，原游戏不会被移走。')""")
    text=change(text,"    mods=local(root,instance/'mods')", """    if instance.exists() and pack.exists() and (instance.name!=VERSION or not owned):
        raise RuntimeError('检测到已有或自定义实例，请在 PCL2 中核对。原游戏未改动。')
    mods=local(root,instance/'mods')""")
    text=change(text,"    if played:", """    if not played and instance.exists():
        evidence=('options.txt','servers.dat','xaero','XaeroWaypoints','XaeroWorldMap',
            'local','journeymap','backups','config/jei/world','logs','replay_recordings',
            '.motiquies-update/healthy','.motiquies-update/hold','.motiquies-update/events.log',
            '.motiquies-update/controls-351.tsv')
        if any(local(root,instance/name).exists() for name in evidence):
            raise RuntimeError('已有个人设置或历史资料，停止自动修复。请从启动器选择原游戏。')
    if played:""")
    text=change(text,"        started.touch();return 'first'", """        if not owned:
            with owner.open('xb') as marker:marker.write(PACK.encode('ascii'))
        started.touch();return 'first'""")
    text=text.replace("check(not first and instance.name==VERSION,",
                      "check(owned and not first and instance.name==VERSION,")
    # No damage to a second, unrelated instance if an old launcher has renamed the target.
    text=change(text,"    if not pack.exists():get(pack,SOURCES,SIZE,PACK)",
                """    if not pack.exists():
        check(owned and instance.name==VERSION, '未找到本次安装凭据，原目录已保留。')
        get(pack,SOURCES,SIZE,PACK)""")
    compile(text,"install_recovery.py","exec")
    return text.encode("utf-8")


def manual(blob):
    s=blob.decode("utf8").replace("\r\n","\n").replace("3.5.0",VERSION)
    s=s.replace("语音菜单默认 F9","语音菜单默认 V")
    s=s.replace(f'选择「Motiquies {VERSION}」实例','选择「Motiquies」实例')
    s=s.replace(f'已有同名实例时，可给新实例取名「Motiquies {VERSION}」。',
                '实例默认名为 Motiquies。已有同名时请选择未用过的新名字，别覆盖原游戏。')
    note="""游戏实际版本看主菜单左下角。自动更新不会改动启动器实例名和文件夹名。
按 C 缩放，右 Ctrl 趴下，X 切换机械动力背包，V 打开语音菜单。按键通话模式下按住 F1 说话。
再次启动仍有失败提示时，请先保存错误画面及更新记录。检查网络、空间和拦截记录，在失败页选择「重新尝试自动更新」。
已经另装新版时，到新游戏的「选项」打开「Motiquies 数据迁移」。检查存档、路标、按键和收藏，再清理重复下载。保留一份可恢复的备份。
The launcher name stays the same. Check the pack version in the main menu. Keep the original game until your data has been verified.
Default keys are C for zoom, Right Ctrl for prone, X for the backpack, V for the voice menu and F1 for push-to-talk."""
    s=re.sub(r"^(?:RC2 |RC3 |Install RC3 ).*$","",s,flags=re.M)
    s=s.replace("启动器会联网下载梦想与欲望（约 1.19 MiB）","启动器会从作者渠道下载梦想与欲望和森罗玩偶")
    return (re.sub(r"\n{3,}","\n\n",s.strip())+"\n\n"+note+"\n").replace("\n","\r\n").encode("utf8")


def put(z,name,data,method=ZIP_DEFLATED):
    info=ZipInfo(name,(2000,1,1,0,0,0))
    info.create_system=0
    z.writestr(info,data,compress_type=method,compresslevel=6 if method==ZIP_DEFLATED else None)


def stamp(p):
    sha=digest(p)
    p.with_suffix(".sha256").write_bytes((sha+"  "+p.name+"\n").encode("ascii"))
    print(sha,p.name,p.stat().st_size,flush=True)
    return sha


def standard(src, built, out):
    ready={q.name for q in built.glob("*.jar")}
    require(ready==REQUIRED,"Build must contain exactly the production JARs")
    for name in REQUIRED:checked(built/name,LOCK["bootstrap" if name==BOOT else "recovery" if name==RETRY else name])
    with ZipFile(src) as z,ZipFile(out,"x",allowZip64=True)as dest:
        require(len(set(z.namelist()))==len(z.infolist()),"Duplicate ZIP member")
        manifest=json.loads(z.read("manifest.json"))
        require([(f["projectID"], f["fileID"],f["required"])for f in manifest["files"]]==
                [(a,b,True)for a,b,_,_ in LOCK["external"].values()],"Missing original upstream references")
        require(manifest["version"]=="3.5.0","Wrong base")
        manifest.update(name=NAME,version=VERSION)
        for n in z.namelist():
            if n=="manifest.json":
                data=(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
            elif n=="overrides/.motiquies-update/current":
                data=(VERSION+"\n").encode("ascii")
            elif n=="overrides/"+CFG:
                data=change(z.read(n).decode("utf8"),"Motiquies 3.5.0",NAME+" "+VERSION).encode()
            elif n=="overrides/configureddefaults/options.txt":
                s=z.read(n).decode("utf8")
                for k,a,b in [("key.voice_chat","f9","v"),("hotKey.fxntstorage.toggle_backpack","v","x")]:
                    s=change(s,"key_"+k+":key.keyboard."+a,"key_"+k+":key.keyboard."+b)
                require("key_key.push_to_talk:key.keyboard.f1" in s,"Unexpected voice binding")
                data=(s.rstrip()+"\nkey_key.tacz.crawl.desc:key.keyboard.right.control\n").encode()
            elif n=="overrides/config/voicechat/voicechat-client.properties":
                data=change(z.read(n).decode("utf8"),"microphone_activation_type=VOICE","microphone_activation_type=PTT").encode()
            elif n=="安装及动作资源包说明.txt":
                data=manual(z.read(n))
            elif n in ("overrides/mods/"+MENU,"overrides/mods/"+BOOT):
                data=(built/Path(n).name).read_bytes()
            else:
                data=z.read(n)
            put(dest,n,data,ZIP_STORED if n.endswith((".jar",".zip",".png",".ogg")) else ZIP_DEFLATED)
        for key in (FOOD,RETRY):
            put(dest,"overrides/mods/"+key,(built/key).read_bytes(),ZIP_STORED)
    return stamp(out)


def portable(src, pack, sha, out):
    with ZipFile(pack)as z:
        sizes={i.filename[len("overrides/mods/"):]:i.file_size for i in z.infolist()
               if i.filename.startswith("overrides/mods/")and i.filename.endswith(".jar")}
        for key,(_,_,size,_)in LOCK["external"].items():
            require(key not in sizes,"Never embed "+key)
            sizes[key]=size
        require(len(sizes)==313,"Unexpected mod count")
    with ZipFile(src)as z, ZipFile(out,"x",allowZip64=True)as dest:
        for n in z.namelist():
            if n=="modpack.zip":
                info=ZipInfo(n,(2000,1,1,0,0,0))
                info.create_system=0
                with pack.open("rb")as source,dest.open(info,"w")as stream:
                    shutil.copyfileobj(source,stream,1024*1024)
                continue
            data=z.read(n)
            if n==SIZES:data=json.dumps(sizes,sort_keys=True,ensure_ascii=False).encode()
            if n=="patch/install_recovery.py":data=installer(data,pack.stat().st_size,sha)
            if n=="使用说明.txt":data=manual(data)
            put(dest,n,data,ZIP_STORED)
    return stamp(out)


def package(standard350, portable350, built, dest):
    dest=external(dest)
    checked(standard350,LOCK["standard350"])
    checked(portable350,LOCK["portable350"])
    with tempfile.TemporaryDirectory(dir=dest.parent,prefix="pack351-") as td:
        tmp=Path(td)/"delivery"
        tmp.mkdir()
        pack=tmp/NORMAL
        sha=standard(standard350,built,pack)
        portable(portable350,pack,sha,tmp/PORTABLE)
        tmp.rename(dest)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for key in ("standard350","portable350","built","dest"):cli.add_argument(key,type=Path)
    package(**vars(cli.parse_args()))
