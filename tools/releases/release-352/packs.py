"""Produce the two complete archives without changing the mod delivery model."""
import hashlib
import json
import shutil
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED

from inputs import (ADDON, BASE, NEXT, CFG, CHUNK, CURRENT, LOCK, NAME, PREFIX,
                    digest, members, normal, once, portable, require)

DOC = "安装及动作资源包说明.txt"
PCL_DOC = "使用说明.txt"
SIZES = "patch/rc4b-sizes.json"
INSTALL = "patch/install_recovery.py"
NESTED = "modpack.zip"
UPSTREAM = LOCK["external"]


def validate_manifest(z, expected):
    manifest = json.loads(z.read("manifest.json"))
    require(manifest["version"] == expected and manifest["overrides"] == "overrides", "Wrong version")
    if expected in (BASE, NEXT):
        require(manifest["name"] == NAME, "Launcher name should not contain a version")
    require(manifest["minecraft"] == {
        "version": "1.21.1", "modLoaders": [{"id": "neoforge-21.1.248", "primary": True}]
    }, "Loader drift")
    require(manifest["files"] == [
        {"projectID": pid, "fileID": fid, "required": True} for pid, fid, _, _ in UPSTREAM.values()
    ], "Missing author download references")
    for member in z.namelist():
        require(not (Path(member).name.lower().startswith(("kaleidoscopedoll-", "dndesires-"))
                     and member.lower().endswith(".jar")), f"Never bundle {member}")
    require(z.read(PREFIX + CURRENT) == (expected + "\n").encode(), "Wrong update receipt")
    require(json.loads(z.read(PREFIX + CFG))["window_title"] == NAME + " " + expected, "Wrong title")
    return manifest


def stamp(path):
    h = digest(path)
    path.with_suffix(".sha256").write_bytes((h + "  " + path.name + "\n").encode("ascii"))
    print(path.name, path.stat().st_size, h, flush=True)
    return h


def put(out, name, data, method=ZIP_DEFLATED):
    entry = ZipInfo(name, (2000, 1, 1, 0, 0, 0))
    entry.create_system = 0
    if isinstance(data, Path):
        require(method == ZIP_STORED, "Only store nested ZIPs")
        with data.open("rb") as source, out.open(entry, "w") as stream:
            shutil.copyfileobj(source, stream, CHUNK)
    else:
        out.writestr(entry, data, compress_type=method, compresslevel=6 if method == ZIP_DEFLATED else None)


def manual(data, notes):
    text = data.decode("utf-8-sig").replace(BASE, NEXT).replace("；", "。")
    text = text.replace("Motiquies 3.5.2 正式版", "Motiquies 3.5.2 · 标准包")
    title, intro = text.replace("\r", "").split("\n", 1)
    is_portable = "PCL2" in title
    if is_portable:
        route = ("Windows 64 位可直接使用本便携包。请先全部解压，再启动。"
                 "已使用其他启动器或使用安卓手机时，请改用标准 ZIP。\n"
                 "Windows 64-bit only. Extract everything before starting PCL2. "
                 "For Android or another launcher, use the standard ZIP.")
    else:
        route = ("已有兼容的启动器时，直接导入标准 ZIP，不用解压。"
                 "Windows 用户若想连同启动器一起安装，可改选 PCL2 便携版。\n"
                 "Import this ZIP directly in a compatible launcher. Leave it compressed. "
                 "PCL2 Portable includes a Windows launcher.")
    # The two official 3.5.1 manuals carry a common historical appendix. Avoid outdated
    # Android preset limits, and keep mobile setup out of the Windows-only package.
    selector = ("低配安卓可在", "Android only. In Options", "游戏实际版本看", "再次启动仍有失败提示",
                "已经另装新版时", "The launcher name stays", "按 C 缩放", "Default keys are C",
                "现有玩家请保留旧实例", "保留旧实例和个人资料")
    if is_portable:
        selector += ("安卓用户可从", "Android users can preview")
    remaining = []
    for line in intro.strip().splitlines():
        if line.startswith(selector):
            continue
        if "已内置 Simple Voice Chat" in line:
            line = ("联机语音使用内置的 Simple Voice Chat。首次进服时按提示选择麦克风和语音方式。"
                    "默认按 F12 静音，可在「控制」中调整。")
        remaining.append(line)
    first, other = "\n".join(remaining).split("\n\n", 1)
    extra = "\n\n".join(v.strip() for v in other.split("\n\n") if v.strip())
    migration = ("新装时请保留旧实例，不要覆盖原目录。首次启动需要联网。"
                 "想用原来的地图、按键和收藏，可在新实例的「选项 → Motiquies 数据迁移」中导入。"
                 "\nKeep the old instance until you have checked the imported data. "
                 "An internet connection is required on first launch.")
    keys = ("其他默认按键\n按 C 缩放，右 Ctrl 趴下，X 切换机械动力背包。\n"
            "Other default keys are C for zoom, Right Ctrl for prone and X for the backpack.")
    text = "\n\n".join((title, route, "安装与资料迁移\n" + first, migration,
                           "版本说明\n" + notes, keys, "安装补充说明\n" + extra))
    return (text + "\n").replace("\n", "\r\n").encode("utf8")


def installer(data, original_size, size, new_hash):
    text = data.decode("utf8")
    text = once(text, LOCK["standard351"], new_hash)
    text = once(text, f"SIZE=int('{original_size}')", f"SIZE=int('{size}')")
    text = once(text, "motiquies-first-install-351", "motiquies-first-install-352")
    text = text.replace(BASE, NEXT)
    require("VERSION='Motiquies'" in text and "controls-351.tsv" in text, "Receipt protection lost")
    for name, (_, _, _, expected) in UPSTREAM.items():
        require(name in text and expected in text, "Author download changed")
    compile(text, INSTALL, "exec")
    return text.encode("utf8")


def mod_sizes(path):
    with ZipFile(path) as z:
        sizes = {e.filename[len("overrides/mods/"):]: e.file_size for e in members(z)
                 if e.filename.startswith("overrides/mods/") and e.filename.endswith(".jar")}
        for name, (_, _, size, _) in UPSTREAM.items():
            require(name not in sizes, "Bundled author-only file")
            sizes[name] = size
        return sizes


def complete(paths, output, changes=None, notes=None):
    """An empty invocation is a byte-for-byte 3.5.1 reproduction, never a 3.5.2 update."""
    target = NEXT if changes else BASE
    require(bool(notes) == bool(changes), "Patch and notes must be supplied together")
    output.mkdir()
    standard = output / normal(target)
    mobile = output / portable(target)
    replacements = {}
    with ZipFile(paths.standard351) as source, ZipFile(standard, "x") as out:
        manifest = validate_manifest(source, BASE)
        if changes:
            manifest["version"] = target
            replacements = {
                "manifest.json": (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode(),
                PREFIX + CURRENT: (target + "\n").encode(),
                DOC: manual(source.read(DOC), notes),
            }
            replacements.update({PREFIX + name: payload for name, payload in changes.items()})
        for item in members(source):
            n = item.filename
            data = replacements.pop(n) if n in replacements else source.read(item)
            put(out, n, data, item.compress_type)
        for n in sorted(replacements):
            require(n == PREFIX + ADDON, f"Unreviewed additional file: {n}")
            put(out, n, replacements[n], ZIP_STORED)
    full_digest = stamp(standard)
    sizes = mod_sizes(standard)
    with ZipFile(paths.portable351) as source, ZipFile(mobile, "x") as out:
        for item in members(source):
            n = item.filename
            data = standard if n == NESTED else source.read(item)
            if changes:
                if n == PCL_DOC:
                    data = manual(data, notes)
                elif n == SIZES:
                    data = json.dumps(sizes, sort_keys=True, ensure_ascii=False).encode()
                elif n == INSTALL:
                    data = installer(data, paths.standard351.stat().st_size, standard.stat().st_size, full_digest)
            put(out, n, data, ZIP_STORED)
    pcl_digest = stamp(mobile)
    if not changes:
        require(full_digest == LOCK["standard351"] and pcl_digest == LOCK["portable351"],
                "3.5.1 reproduction mismatch. Check the toolchain and compressed output.")
    return {standard.name: full_digest, mobile.name: pcl_digest}


def compare(original, built, allowed):
    with ZipFile(original) as old, ZipFile(built) as new:
        before = {i.filename for i in members(old)}
        after = {i.filename for i in members(new)}
        require(not before - after, "Removed archive entries")
        changed = after - before
        for n in sorted(before):
            with old.open(n) as a, new.open(n) as b:
                if hashlib.file_digest(a, "sha256").digest() != hashlib.file_digest(b, "sha256").digest():
                    changed.add(n)
        require(changed == allowed, f"Unexpected archive changes: {changed ^ allowed}")
        return sorted(changed)


def verify_packages(paths, output, changes, notes, expected):
    standard = output / normal(NEXT)
    mobile = output / portable(NEXT)
    for f in (standard, mobile):
        require(f.with_suffix(".sha256").read_bytes() ==
                (digest(f) + "  " + f.name + "\n").encode("ascii"), "Broken checksum sidecar")
        require(digest(f) == expected[f.name], "Package changed")
    full_changes = compare(paths.standard351, standard, {
        "manifest.json", DOC, PREFIX + CURRENT, *(PREFIX + n for n in changes)
    })
    portable_changes = compare(paths.portable351, mobile, {PCL_DOC, INSTALL, SIZES, NESTED})
    with ZipFile(standard) as z, ZipFile(mobile) as pcl:
        validate_manifest(z, NEXT)
        require(all(z.read(PREFIX + n) == data for n, data in changes.items()), "Unexpected installed data")
        opts = z.read("overrides/configureddefaults/options.txt").decode()
        for n, k in [("key.voice_chat", "v"), ("key.push_to_talk", "f1"),
                     ("hotKey.fxntstorage.toggle_backpack", "x"), ("key.tacz.crawl.desc", "right.control")]:
            require(f"key_{n}:key.keyboard.{k}" in opts.splitlines(), "Binding changed: " + n)
        require("microphone_activation_type=PTT" in
                z.read("overrides/config/voicechat/voicechat-client.properties").decode().splitlines(),
                "New player voice default")
        require(json.loads(pcl.read(SIZES)) == mod_sizes(standard), "PCL mod sizes")
        with pcl.open(NESTED) as nested:
            require(hashlib.file_digest(nested, "sha256").hexdigest() == expected[standard.name],
                    "PCL does not wrap the verified full ZIP")
        for archive, name in ((z, DOC), (pcl, PCL_DOC)):
            doc = archive.read(name).decode().replace("\r", "")
            require(notes in doc and "Motiquies 数据迁移" in doc, "Notes or migration advice missing")
            require(all(s in doc for s in ("Jade Liquid 默认关闭", "Jade Liquid 设置", "总开关",
                    "施法修正", "森罗下界", "服务器配套", "8 秒", "15 秒", "180 秒",
                    ".motiquies-update", "保留旧实例")), "Incomplete installation notes")
            require(not any(s in doc.lower() for s in ("待验证", "候选", "未发布", "已上线", "待上线",
                    "未上线", "not been released", "candidate", "pending", "40 帧", "40 fps")),
                    "Stale or status-dependent package documentation")
    return {"standard_changed": full_changes, "portable_changed": portable_changes,
            "mod_count_with_author_downloads": len(mod_sizes(standard)), "upstream": list(UPSTREAM)}
