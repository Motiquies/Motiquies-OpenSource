"""Build Motiquies 3.4.3 candidate archives from the verified 3.4.2 release."""

import argparse
import hashlib
import io
import json
import os
import subprocess
import zipfile
from pathlib import Path


VERSION = "3.4.3"
CHANNEL = "3.4.3"
MENUS = "overrides/mods/motiquies-menus-0.2.11.jar"
UPDATER = "overrides/mods/motiquies-updater.jar"
BASE_MENU_SHA = "20b1cd20c0f166223e20c2a6a38a8aa47e185a5f14d2d345c130c3d2554e51f4"
UPDATER_SHA = "4a6fabcbbc91c1292cfe5c42e63edb2028c222eaf78dd93a569bb8181d257be9"
BASELINE = {
    "Motiquies-3.4.2-CurseForge.zip": "8ce297fa6065e1b69946ab7cd6280e5b6585aa7070c159c4145f73e00a29db19",
    "Motiquies-3.4.2-PCL2-portable.zip": "91721029a63797e3936e3e75c9df8468eaa169a4462d53eed067d709027ce139",
}
INPUTS = {
    "gammazone-1.2.0.jar": "e37df990c2f64f4ad0923491bb286d3565a4ab2981164e33adae548804bebd28",
    "gammazone-1.2.0-LICENSE.txt": "97b2d01eb45b54980cc66ec05b31d82d83471465bcb6872249ed9fa606223495",
    "voicechat-neoforge-1.21.1-2.6.21.jar": "901c4917960ce975cecc9a39c15d32c22beabc23ed3c36f0ce75df5a6cdd9366",
}


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def ensure_hash(path, expected):
    actual = digest(path)
    if actual != expected:
        raise ValueError(f"Unexpected SHA-256 for {path.name}: {actual} != {expected}")


def change_once(text, before, after):
    if text.count(before) != 1:
        raise ValueError(f"Expected exactly one occurrence of {before!r}, found {text.count(before)}")
    return text.replace(before, after, 1)


def compile_menus(args, base):
    if hashlib.sha256(base).hexdigest() != BASE_MENU_SHA:
        raise ValueError("Unexpected 3.4.2 menu baseline")
    source = args.output / "src"
    classes = args.output / "classes"
    source.mkdir(exist_ok=True)
    classes.mkdir(exist_ok=True)
    (args.output / Path(MENUS).name).write_bytes(base)

    sources = {}
    theme = (args.menu_source / "MenuTheme.java").read_text(encoding="utf-8")
    theme = change_once(theme, '"Motiquies 3.4.2"', '"Motiquies 3.4.3"')
    sources["MenuTheme.java"] = theme

    version = (args.menu_source / "PackUpdate.java").read_text(encoding="utf-8")
    version = change_once(version, 'static final String LOCAL="3.4.2";', 'static final String LOCAL="3.4.3";')
    version = change_once(version, 'static final String CHANNEL="3.4.2";', 'static final String CHANNEL="3.4.3";')
    sources["PackUpdate.java"] = version

    confirmation = (args.menu_source / "UpdateConfirmation.java").read_text(encoding="utf-8")
    confirmation = change_once(confirmation, 'Map.entry("gammazone","1.0.1"),', 'Map.entry("gammazone","1.2.0"),')
    sources["UpdateConfirmation.java"] = confirmation

    title = (args.menu_source / "WindowTitle.java").read_text(encoding="utf-8")
    title = change_once(title, 'if ("Motiquies 3.4.1".equals(title) ||', 'if ("Motiquies 3.4.2".equals(title) || "Motiquies 3.4.1".equals(title) ||')
    title = change_once(title, 'return "Motiquies 3.4.2";', 'return "Motiquies 3.4.3";')
    sources["WindowTitle.java"] = title

    for name, text in sources.items():
        (source / name).write_text(text, encoding="utf-8", newline="\n")
    dependencies = sorted(args.sdk.glob("*.jar"))
    if not dependencies:
        raise ValueError("Missing the NeoForge client compile classpath")
    subprocess.run(
        [
            args.javac, "--release", "21", "-encoding", "UTF-8", "-proc:none",
            "-cp", os.pathsep.join(map(str, [args.output / Path(MENUS).name, *dependencies])),
            "-d", classes, *(source / name for name in sources),
        ],
        check=True,
    )
    compiled = {p.relative_to(classes).as_posix(): p.read_bytes() for p in classes.rglob("*.class")}
    result = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(base)) as before, zipfile.ZipFile(result, "w", zipfile.ZIP_DEFLATED) as after:
        if not compiled or not compiled.keys() <= set(before.namelist()):
            raise ValueError("Compiled menu classes do not match baseline layout")
        for name in before.namelist():
            after.writestr(name, compiled[name] if name in compiled else before.read(name))
    return result.getvalue()


def patch_standard_note(text):
    text = change_once(text, "Motiquies 3.4.2 正式版", "Motiquies 3.4.3 正式版")
    text = text.replace("Motiquies 3.4.2", "Motiquies 3.4.3")
    text = change_once(text, "3.4.2 客户端已内置 Simple Voice Chat", "3.4.3 客户端已内置 Simple Voice Chat")
    text = change_once(text, "Gamma Zone 已更新至 1.0.1，由服务器启用。", "Gamma Zone 已更新至 1.2.0（客户端虚拟方块光与着色器兼容），由服务器启用。")
    return text


def build_standard(args, menus, manifest_data):
    release = args.output / "release"
    standard = release / f"Motiquies-{VERSION}-CurseForge.zip"
    standard_old = args.baseline / "Motiquies-3.4.2-CurseForge.zip"
    with zipfile.ZipFile(standard_old) as before, zipfile.ZipFile(standard, "w", 8, compresslevel=1) as after:
        for name in before.namelist():
            data = before.read(name)
            if name in ("overrides/mods/gammazone-1.0.1.jar", "overrides/licenses/gammazone-1.0.1-LICENSE.txt"):
                continue
            if name == MENUS:
                data = menus
            elif name == UPDATER:
                if hashlib.sha256(data).hexdigest() != UPDATER_SHA:
                    raise ValueError("Unexpected 3.4.2 updater baseline")
            elif name == "overrides/.motiquies-update/current":
                data = (VERSION + "\n").encode("ascii")
            elif name == "manifest.json":
                data = manifest_data
            elif name == "overrides/kubejs/config/client.json":
                data = data.replace(b"3.4.2", b"3.4.3")
            elif name == "安装及动作资源包说明.txt":
                data = patch_standard_note(data.decode("utf-8")).encode("utf-8")
            after.writestr(name, data)
        after.write(args.inputs / "gammazone-1.2.0.jar", "overrides/mods/gammazone-1.2.0.jar")
        after.write(args.inputs / "gammazone-1.2.0-LICENSE.txt", "overrides/licenses/gammazone-1.2.0-LICENSE.txt")
    standard_sha = digest(standard)
    with zipfile.ZipFile(standard) as archive:
        if archive.testzip() or json.loads(archive.read("manifest.json"))["version"] != VERSION:
            raise ValueError("Standard archive verification failed")
        names = set(archive.namelist())
        for required in (
            "overrides/mods/gammazone-1.2.0.jar",
            "overrides/mods/voicechat-neoforge-1.21.1-2.6.21.jar",
            "overrides/licenses/gammazone-1.2.0-LICENSE.txt",
            "overrides/licenses/Simple-Voice-Chat-NOTICE.txt",
        ):
            if required not in names:
                raise ValueError(f"Missing {required}")
        if "overrides/mods/gammazone-1.0.1.jar" in names or "overrides/licenses/gammazone-1.0.1-LICENSE.txt" in names:
            raise ValueError("Old Gamma Zone files remain")
        sizes = {
            Path(name).name: archive.getinfo(name).file_size
            for name in archive.namelist()
            if name.startswith("overrides/mods/") and name.endswith(".jar")
        }
    if "DnDesires-1.21.1-2.3a-BETA.jar" in sizes:
        raise ValueError("DnDesires should be supplied by the launcher")
    sizes["DnDesires-1.21.1-2.3a-BETA.jar"] = 1249099
    return standard, standard_sha, sizes


def build_portable(args, standard, standard_sha, sizes):
    release = args.output / "release"
    standard_old = args.baseline / "Motiquies-3.4.2-CurseForge.zip"
    portable_old = args.baseline / "Motiquies-3.4.2-PCL2-portable.zip"
    portable = release / f"Motiquies-{VERSION}-PCL2-portable.zip"
    old_sha = digest(standard_old).encode("ascii")
    before_size = str(standard_old.stat().st_size).encode("ascii")
    after_size = str(standard.stat().st_size).encode("ascii")
    with zipfile.ZipFile(portable_old) as before, zipfile.ZipFile(portable, "w") as after:
        for name in before.namelist():
            if name == "modpack.zip":
                after.write(standard, name)
                continue
            data = before.read(name)
            if name == "patch/install_recovery.py":
                text = data.decode("utf-8")
                if old_sha.decode() not in text or before_size.decode() not in text:
                    raise ValueError("Portable recovery metadata does not match baseline")
                text = text.replace(old_sha.decode(), standard_sha)
                text = text.replace(before_size.decode(), after_size.decode())
                text = text.replace("VERSION='Motiquies 3.4.2'", "VERSION='Motiquies 3.4.3'")
                text = text.replace("ARCHIVE='Motiquies-3.4.2-CurseForge.zip'", "ARCHIVE='Motiquies-3.4.3-CurseForge.zip'")
                text = text.replace("releases/download/v3.4.2/", "releases/download/v3.4.3/")
                text = text.replace("'version']=='3.4.2'", "'version']=='3.4.3'")
                text = text.replace(
                    "in ('3.4.2','3.4.0-RC6')",
                    "in ('3.4.3','3.4.2','3.4.0-RC6')",
                )
                if "3.4.1" in text:
                    raise ValueError("Stale 3.4.1 reference remains in install_recovery.py")
                data = text.encode("utf-8")
                compile(data, name, "exec")
            elif name == "patch/rc4b-sizes.json":
                data = json.dumps(sizes).encode("utf-8")
            elif name == "使用说明.txt":
                text = data.decode("utf-8")
                text = change_once(text, "Motiquies 3.4.2 · PCL2 便携版", "Motiquies 3.4.3 · PCL2 便携版")
                text = text.replace("Motiquies 3.4.2", "Motiquies 3.4.3")
                text = text.replace("3.4.2 已内置 Simple Voice Chat", "3.4.3 已内置 Simple Voice Chat")
                data = text.encode("utf-8")
            elif name == "署名与来源.txt":
                text = data.decode("utf-8-sig")
                text = text.replace("Gamma Zone 1.0.1", "Gamma Zone 1.2.0")
                data = text.encode("utf-8")
            after.writestr(name, data)
    with zipfile.ZipFile(portable) as archive, archive.open("modpack.zip") as pack:
        if hashlib.file_digest(pack, "sha256").hexdigest() != standard_sha:
            raise ValueError("Portable archive embeds a different pack")
    return portable


def build_updater(args):
    release = args.output / "release"
    standard_old = args.baseline / "Motiquies-3.4.2-CurseForge.zip"
    with zipfile.ZipFile(standard_old) as archive:
        jar = archive.read(UPDATER)
    if hashlib.sha256(jar).hexdigest() != UPDATER_SHA:
        raise ValueError("Unexpected updater JAR")
    updater = release / f"Motiquies-Updater-{VERSION}.zip"
    readme = f"""Motiquies {VERSION} updater bootstrap

Fresh {VERSION} installs already include this updater. The existing 3.4.x updater
recognizes {VERSION}; this standalone file is for recovering a manual or legacy install.
Launch the current game once and quit normally before replacing the updater JAR.
Back up the existing mods/motiquies-updater.jar, then replace that file with the JAR
from this ZIP. Keep .motiquies-update and your personal settings.

从 3.4.2 / 3.4.1 增量升级的玩家无需手动更换更新器。若旧实例需要手动恢复，请先正常启动当前
版本并完整退出一次，备份实例 mods/motiquies-updater.jar，再用本 ZIP 中的同名文件覆盖。
保留现有的 .motiquies-update 目录和个人设置。
"""
    with zipfile.ZipFile(updater, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("motiquies-updater.jar", jar)
        archive.writestr("README.txt", readme.encode("utf-8"))
    return updater


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("baseline", "menu-source", "sdk", "javac", "inputs", "output"):
        parser.add_argument("--" + option, type=Path, required=True)
    args = parser.parse_args()
    args.output = args.output.resolve()
    release = args.output / "release"
    release.mkdir(parents=True, exist_ok=False)
    for name, expected in BASELINE.items():
        path = args.baseline / name
        ensure_hash(path, expected)
        if path.with_suffix(".sha256").read_text(encoding="utf-8-sig").split()[0] != expected:
            raise ValueError(f"Baseline SHA file mismatch for {name}")
    for name, expected in INPUTS.items():
        ensure_hash(args.inputs / name, expected)

    with zipfile.ZipFile(args.baseline / "Motiquies-3.4.2-CurseForge.zip") as archive:
        manifest = json.loads(archive.read("manifest.json"))
        base_menu = archive.read(MENUS)
    menus = compile_menus(args, base_menu)
    manifest["name"] = f"Motiquies {VERSION}"
    manifest["version"] = VERSION
    manifest_data = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    standard, standard_sha, sizes = build_standard(args, menus, manifest_data)
    portable = build_portable(args, standard, standard_sha, sizes)
    updater = build_updater(args)
    for path in (standard, portable, updater):
        sha = digest(path)
        path.with_suffix(".sha256").write_text(f"{sha}  {path.name}\n", encoding="utf-8")
        print(path.name, path.stat().st_size, sha, flush=True)


if __name__ == "__main__":
    main()
