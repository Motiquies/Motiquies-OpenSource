"""Only the reviewed, unchanged bootstrap also included by the transition menu."""
import hashlib, zipfile, io, json
from build_bridge import outside,sys
if not __debug__ or len(sys.argv)!=2: raise SystemExit("recovery_kit.py external-qa-root")
base=outside(sys.argv[1])
name='motiquies-updater.jar'
jar=(base/'build'/name).read_bytes()
h=hashlib.sha256(jar).hexdigest()
assert h=='aa46e8ff685ef8f53f9cb33f9a1ab7a109d85fc1f69089149931ea44408c65d5'
assert h==json.loads((base/'build/build.json').read_bytes())[name]
with zipfile.ZipFile(base/'build/motiquies-menus-0.2.11.jar') as menu:
    assert menu.read('motiquies-bootstrap/updater.jar')==jar
readme=f"""Motiquies 3.5.0  ·  更新器修复包 r1 / Updater repair kit
适用于已经能正常进入 3.5.0、需要修复原版更新器的玩家。
普通升级不需要这个包。这里没有整合包、迁移工具或玩家资料。
若旧客户端反复回退或无法打开，请保留旧实例，另装完整包。在新游戏主界面选择「选项」→「Motiquies 数据迁移」，检查旧目录并按预览导入。
请勿删除 .motiquies-update 或清空个人数据。不要用此包强行跳过回退保护。

1. 核对官网下载页的 ZIP 校验文件，进入游戏确认主菜单显示 3.5.0。完全退出游戏后备份实例。
2. 在启动器中打开该实例的游戏目录。先将 mods 下原来的 motiquies-updater.jar 备份到 mods 以外。文件名不同、更新未完成或使用自定义更新器时请先咨询维护组。
3. 解压到临时目录，只把本包的 motiquies-updater.jar 复制到 mods 并替换同名文件。不要整包丢进 mods。
4. 重新启动同一实例。若异常，退出后还原之前的 JAR，保留 .motiquies-update/events.log 供排查，分享前请先遮盖私人信息。

For a working 3.5.0 instance only. This is not the full pack. Do not use it to override a rollback.
Exit the game and back up the instance. Save the stock JAR outside mods. Replace only the same-named JAR, never your settings or .motiquies-update. Restore the original if startup fails.
If you installed a fresh instance, use Options > Motiquies data migration to inspect and import your old folder.
SHA-256 (JAR)  {h}
"""
out=base/'rescue'
out.mkdir(exist_ok=True)
p=out/'Motiquies-Updater-350-r1.zip'
z=io.BytesIO()
with zipfile.ZipFile(z,'w') as f:
    for path,data in [(name,jar),('README.txt',readme.replace('\n','\r\n').encode('utf-8-sig'))]:
        f.writestr(zipfile.ZipInfo(path,(2026,12,30,0,0,0)),data)
data=z.getvalue()
assert not p.exists() or p.read_bytes()==data
p.write_bytes(data)
with zipfile.ZipFile(p) as f:
    assert f.namelist()==[name,'README.txt'] and not f.testzip() and f.read(name)==jar
digest=hashlib.sha256(data).hexdigest()
p.with_suffix('.zip.sha256').write_bytes(f'{digest}  {p.name}\n'.encode('ascii'))
print(len(data),digest)
