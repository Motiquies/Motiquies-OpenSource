"""Build Motiquies 3.4.2 candidate archives from the verified 3.4.1 release."""

import argparse
import hashlib
import io
import json
import os
import re
import subprocess
import zipfile
from pathlib import Path


VERSION = "3.4.2"
CHANNEL = "3.4.2"
MENUS = "overrides/mods/motiquies-menus-0.2.11.jar"
UPDATER = "overrides/mods/motiquies-updater.jar"
RC10_MENU_SHA = "05bbaa40573973c92a6855634b6a00330405180c3b6beca9160a4f82401af967"
UPDATER_SHA = "4a6fabcbbc91c1292cfe5c42e63edb2028c222eaf78dd93a569bb8181d257be9"
BASELINE = {
    "Motiquies-3.4.1-CurseForge.zip": "c08ba1bebffad68084a37578cef9b45a49b72cc72146a4a3469cdeb332197ed0",
    "Motiquies-3.4.1-PCL2-portable.zip": "baf6f3d34039e8452ee199d7c7772e26478781a20ccad65bc1257d582d314584",
}
INPUTS = {
    "gammazone-1.0.1.jar": "60581f2c6b24b81833aa25e4d6cdbb6a47c01d5eeb3a15f8493a01f5bd22da17",
    "gammazone-1.0.1-LICENSE.txt": "29aceb38c73720ba29e6320c509d3941986bb2a33943cf04cd15c4d43e77cceb",
    "voicechat-neoforge-1.21.1-2.6.21.jar": "901c4917960ce975cecc9a39c15d32c22beabc23ed3c36f0ce75df5a6cdd9366",
}

VOICECHAT_NOTICE = """Simple Voice Chat
Author: Max Henkel
Version: NeoForge 1.21.1-2.6.21
Source: https://github.com/henkelmax/simple-voice-chat
Distribution: https://modrinth.com/plugin/simple-voice-chat

The unmodified official NeoForge JAR is bundled with this pack. The mod metadata
in the bundled JAR declares its license as \"All rights reserved\". Refer to the
upstream project and the JAR metadata for the applicable terms.
"""

VOICECHAT_DEFAULT_KEYS = """key_key.push_to_talk:key.keyboard.f1
key_key.voice_chat:key.keyboard.f9
key_key.voice_chat_group:key.keyboard.f6
key_key.mute_microphone:key.keyboard.f12
key_key.disable_voice_chat:key.keyboard.keypad.6
key_key.hide_icons:key.keyboard.keypad.7
"""

VOICE_REPAIR_METHOD = """
    private static void repairVoiceChatKeys(net.minecraft.client.Options options) {
        try {
            var mappings = options.keyMappings;
            boolean pttConfigured = false;
            var config = FMLPaths.GAMEDIR.get().resolve("config/voicechat/voicechat-client.properties");
            if (Files.isRegularFile(config)) {
                for (var line : Files.readAllLines(config)) {
                    if (line.trim().equals("microphone_activation_type=PTT")) { pttConfigured = true; break; }
                }
            }
            String[][] desired = {
                {"key.voice_chat", "key.keyboard.f9"},
                {"key.voice_chat_group", "key.keyboard.f6"},
                {"key.mute_microphone", "key.keyboard.f12"},
                {"key.disable_voice_chat", "key.keyboard.keypad.6"},
                {"key.hide_icons", "key.keyboard.keypad.7"}
            };
            var used = new java.util.HashMap<String, java.util.List<String>>();
            for (var key : mappings) {
                used.computeIfAbsent(key.saveString(), x -> new java.util.ArrayList<>()).add(key.getName());
            }
            boolean changed = false;
            for (var entry : desired) {
                net.minecraft.client.KeyMapping target = null;
                for (var key : mappings) if (entry[0].equals(key.getName())) { target = key; break; }
                if (target == null) continue;
                String current = target.saveString();
                boolean conflict = false;
                var sharing = used.get(current);
                if (!"key.keyboard.unknown".equals(current) && sharing != null) {
                    for (var name : sharing) if (!name.equals(entry[0])) { conflict = true; break; }
                }
                if (!conflict) continue;
                String replacement = null;
                for (var candidate : new String[]{entry[1], "key.keyboard.f9", "key.keyboard.f6", "key.keyboard.f12", "key.keyboard.f1", "key.keyboard.keypad.6", "key.keyboard.keypad.7"}) {
                    var owners = used.get(candidate);
                    if (owners == null || owners.isEmpty()) { replacement = candidate; break; }
                }
                if (replacement == null) continue;
                used.get(current).remove(entry[0]);
                target.setKey(com.mojang.blaze3d.platform.InputConstants.getKey(replacement));
                used.computeIfAbsent(replacement, x -> new java.util.ArrayList<>()).add(entry[0]);
                changed = true;
            }
            if (pttConfigured) {
                net.minecraft.client.KeyMapping ptt = null;
                for (var key : mappings) if ("key.push_to_talk".equals(key.getName())) { ptt = key; break; }
                if (ptt != null && "key.keyboard.unknown".equals(ptt.saveString())) {
                    for (var candidate : new String[]{"key.keyboard.f1", "key.keyboard.f6", "key.keyboard.f9", "key.keyboard.f12", "key.keyboard.keypad.6", "key.keyboard.keypad.7"}) {
                        if (!used.containsKey(candidate)) {
                            ptt.setKey(com.mojang.blaze3d.platform.InputConstants.getKey(candidate));
                            used.computeIfAbsent(candidate, x -> new java.util.ArrayList<>()).add("key.push_to_talk");
                            changed = true;
                            break;
                        }
                    }
                }
            }
            if (changed) {
                net.minecraft.client.KeyMapping.resetMapping();
                options.save();
            }
        } catch (Exception ex) {
            LogUtils.getLogger().warn("Unable to repair Motiquies voice chat keys", ex);
        }
    }
"""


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
    if hashlib.sha256(base).hexdigest() != RC10_MENU_SHA:
        raise ValueError("Unexpected RC10 menu baseline")
    source = args.output / "src"
    classes = args.output / "classes"
    source.mkdir(exist_ok=True)
    classes.mkdir(exist_ok=True)
    (args.output / Path(MENUS).name).write_bytes(base)

    sources = {}
    theme = (args.menu_source / "MenuTheme.java").read_text(encoding="utf-8")
    theme = change_once(theme, '"Motiquies 3.4.1"', '"Motiquies 3.4.2"')
    old_method_end = """        if (mineAstr && punchy != null) {
            punchy.setKey(com.mojang.blaze3d.platform.InputConstants.UNKNOWN);
            net.minecraft.client.KeyMapping.resetMapping();
            options.save();
        }
    }
"""
    new_method_end = """        if (mineAstr && punchy != null) {
            punchy.setKey(com.mojang.blaze3d.platform.InputConstants.UNKNOWN);
            net.minecraft.client.KeyMapping.resetMapping();
            options.save();
        }
        repairVoiceChatKeys(options);
    }
""" + VOICE_REPAIR_METHOD
    theme = change_once(theme, old_method_end, new_method_end)
    sources["MenuTheme.java"] = theme

    version = (args.menu_source / "PackUpdate.java").read_text(encoding="utf-8")
    version = change_once(version, 'static final String LOCAL="3.4.1";', 'static final String LOCAL="3.4.2";')
    version = change_once(version, 'static final String CHANNEL="3.4.0-RC10";', 'static final String CHANNEL="3.4.2";')
    sources["PackUpdate.java"] = version

    confirmation = (args.menu_source / "UpdateConfirmation.java").read_text(encoding="utf-8")
    confirmation = change_once(
        confirmation,
        '        Map.entry("gammazone","1.0.0"));',
        '        Map.entry("gammazone","1.0.1"),\n        Map.entry("voicechat","1.21.1-2.6.21"));',
    )
    sources["UpdateConfirmation.java"] = confirmation

    title = args.window_title_source.read_text(encoding="utf-8")
    title = change_once(title, 'if ("Motiquies 3.4.0".equals(title) ||', 'if ("Motiquies 3.4.1".equals(title) || "Motiquies 3.4.0".equals(title) ||')
    title = change_once(title, 'return "Motiquies 3.4.1";', 'return "Motiquies 3.4.2";')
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
    text = change_once(text, "Motiquies 3.4.1 发布候选版", "Motiquies 3.4.2 正式版")
    text = text.replace("Motiquies 3.4.1", "Motiquies 3.4.2")
    anchor = "保留旧实例和个人资料。新实例可在主菜单的「选项」中打开「Motiquies 数据迁移」，选择需要导入的旧版资料。\n"
    extra = (
        anchor
        + "\n3.4.2 客户端已内置 Simple Voice Chat。联机语音由服务器提供，无需额外安装；首次进服按游戏内引导选择麦克风和语音方式。"
        + "语音菜单默认 F9，按住说话默认 F1，静音默认 F12，可在「控制」中修改。Gamma Zone 已更新至 1.0.1，由服务器启用。\n"
    )
    return change_once(text, anchor, extra)


def patch_voicechat_config(text):
    text = change_once(text, "onboarding_finished=true", "onboarding_finished=false")
    text = change_once(text, "microphone_activation_type=PTT", "microphone_activation_type=VOICE")
    return text


def build_standard(args, menus, manifest_data):
    release = args.output / "release"
    standard = release / f"Motiquies-{VERSION}-CurseForge.zip"
    standard_old = args.baseline / "Motiquies-3.4.1-CurseForge.zip"
    with zipfile.ZipFile(standard_old) as before, zipfile.ZipFile(standard, "w", 8, compresslevel=1) as after:
        for name in before.namelist():
            data = before.read(name)
            if name in ("overrides/mods/gammazone-1.0.0.jar", "overrides/licenses/gammazone-1.0.0-LICENSE.txt"):
                continue
            if name == MENUS:
                data = menus
            elif name == UPDATER:
                if hashlib.sha256(data).hexdigest() != UPDATER_SHA:
                    raise ValueError("Unexpected 3.4.1 updater baseline")
            elif name == "overrides/.motiquies-update/current":
                data = (VERSION + "\n").encode("ascii")
            elif name == "manifest.json":
                data = manifest_data
            elif name == "overrides/kubejs/config/client.json":
                data = data.replace(b"3.4.1", b"3.4.2")
            elif name == "安装及动作资源包说明.txt":
                data = patch_standard_note(data.decode("utf-8")).encode("utf-8")
            elif name == "overrides/config/voicechat/voicechat-client.properties":
                data = patch_voicechat_config(data.decode("utf-8")).encode("utf-8")
            elif name == "overrides/configureddefaults/options.txt":
                text = data.decode("utf-8")
                if "key_key.voice_chat:" in text:
                    raise ValueError("Voice chat key defaults already present")
                if not text.endswith("\n"):
                    text += "\n"
                data = (text + VOICECHAT_DEFAULT_KEYS).encode("utf-8")
            after.writestr(name, data)
        after.write(args.inputs / "gammazone-1.0.1.jar", "overrides/mods/gammazone-1.0.1.jar")
        after.write(args.inputs / "gammazone-1.0.1-LICENSE.txt", "overrides/licenses/gammazone-1.0.1-LICENSE.txt")
        after.write(args.inputs / "voicechat-neoforge-1.21.1-2.6.21.jar", "overrides/mods/voicechat-neoforge-1.21.1-2.6.21.jar")
        after.writestr("overrides/licenses/Simple-Voice-Chat-NOTICE.txt", VOICECHAT_NOTICE.encode("utf-8"))
    standard_sha = digest(standard)
    with zipfile.ZipFile(standard) as archive:
        if archive.testzip() or json.loads(archive.read("manifest.json"))["version"] != VERSION:
            raise ValueError("Standard archive verification failed")
        names = set(archive.namelist())
        for required in (
            "overrides/mods/gammazone-1.0.1.jar",
            "overrides/mods/voicechat-neoforge-1.21.1-2.6.21.jar",
            "overrides/licenses/gammazone-1.0.1-LICENSE.txt",
            "overrides/licenses/Simple-Voice-Chat-NOTICE.txt",
        ):
            if required not in names:
                raise ValueError(f"Missing {required}")
        if "overrides/mods/gammazone-1.0.0.jar" in names or "overrides/licenses/gammazone-1.0.0-LICENSE.txt" in names:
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
    standard_old = args.baseline / "Motiquies-3.4.1-CurseForge.zip"
    portable_old = args.baseline / "Motiquies-3.4.1-PCL2-portable.zip"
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
                text = text.replace("VERSION='Motiquies 3.4.1'", "VERSION='Motiquies 3.4.2'")
                text = text.replace("ARCHIVE='Motiquies-3.4.1-CurseForge.zip'", "ARCHIVE='Motiquies-3.4.2-CurseForge.zip'")
                text = text.replace("releases/download/v3.4.1/", "releases/download/v3.4.2/")
                text = text.replace("'version']=='3.4.1'", "'version']=='3.4.2'")
                text = text.replace(
                    "if mark.is_file()and mark.read_text('utf8').strip()=='3.4.0-RC6':matches.append(v)",
                    "if mark.is_file()and mark.read_text('utf8').strip() in ('3.4.2','3.4.0-RC6'):matches.append(v)",
                )
                text = text.replace(
                    "(mark.is_file() and mark.read_text('utf8').strip()=='3.4.0-RC6')",
                    "(mark.is_file() and mark.read_text('utf8').strip() in ('3.4.2','3.4.0-RC6'))",
                )
                if "3.4.1" in text:
                    raise ValueError("Stale 3.4.1 reference remains in install_recovery.py")
                data = text.encode("utf-8")
                compile(data, name, "exec")
            elif name == "patch/rc4b-sizes.json":
                data = json.dumps(sizes).encode("utf-8")
            elif name == "使用说明.txt":
                text = data.decode("utf-8")
                text = change_once(text, "Motiquies 3.4.0-RC4 · PCL2 发布候选版", "Motiquies 3.4.2 · PCL2 便携版")
                text = text.replace("Motiquies 3.4.0-RC4", "Motiquies 3.4.2")
                text = change_once(
                    text,
                    "现有玩家请保留旧实例，可通过游戏内迁移向导选择要带入的路标、键位和 JEI 资料。试用本候选版时，先退出旧启动器，再把本包解压到独立的新目录。\n",
                    "现有玩家请保留旧实例，可通过游戏内迁移向导选择要带入的路标、键位和 JEI 资料。试用新版本时，先退出旧启动器，再把本包解压到独立的新目录。\n\n"
                    "3.4.2 已内置 Simple Voice Chat。联机语音由服务器提供，无需额外安装；首次进服按游戏内引导选择麦克风和语音方式。语音菜单默认 F9，按住说话默认 F1，静音默认 F12，可在「控制」中修改。\n",
                )
                data = text.encode("utf-8")
            elif name == "署名与来源.txt":
                text = data.decode("utf-8-sig")
                if not text.endswith("\n"):
                    text += "\n"
                text += (
                    "\nSimple Voice Chat (NeoForge 1.21.1-2.6.21) 作者 Max Henkel，官方未修改 JAR 随包提供：\n"
                    "https://github.com/henkelmax/simple-voice-chat\n"
                    "Gamma Zone 1.0.1 作者 Zfwear，许可证为 MIT + NO CLAUDE License (LicenseRef-MITNC-1.0)：\n"
                    "https://github.com/zfwear/Gamma-Zone-Minecraft\n"
                )
                data = text.encode("utf-8")
            after.writestr(name, data)
    with zipfile.ZipFile(portable) as archive, archive.open("modpack.zip") as pack:
        if hashlib.file_digest(pack, "sha256").hexdigest() != standard_sha:
            raise ValueError("Portable archive embeds a different pack")
    return portable


def build_updater(args):
    release = args.output / "release"
    standard_old = args.baseline / "Motiquies-3.4.1-CurseForge.zip"
    with zipfile.ZipFile(standard_old) as archive:
        jar = archive.read(UPDATER)
    if hashlib.sha256(jar).hexdigest() != UPDATER_SHA:
        raise ValueError("Unexpected updater JAR")
    updater = release / f"Motiquies-Updater-{VERSION}.zip"
    readme = f"""Motiquies {VERSION} updater bootstrap

Fresh {VERSION} installs already include this updater. The existing 3.4.1 updater
recognizes 3.4.2; this standalone file is for recovering a manual or legacy install.
Launch the current game once and quit normally before replacing the updater JAR.
Back up the existing mods/motiquies-updater.jar, then replace that file with the JAR
from this ZIP. Keep .motiquies-update and your personal settings.

Fresh {VERSION} installs already include this updater. If the game already shows 3.4.2,
quit normally, back up mods/motiquies-updater.jar, and extract this ZIP over that file
only when manual recovery is needed. Keep .motiquies-update and your settings.

从 3.4.1 增量升级的玩家无需手动更换更新器。若旧实例需要手动恢复，请先正常启动当前
版本并完整退出一次，备份实例 mods/motiquies-updater.jar，再用本 ZIP 中的同名文件覆盖。
保留现有的 .motiquies-update 目录和个人设置。
"""
    with zipfile.ZipFile(updater, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("motiquies-updater.jar", jar)
        archive.writestr("README.txt", readme.encode("utf-8"))
    return updater


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("baseline", "rc10-menu", "menu-source", "window-title-source", "sdk", "javac", "inputs", "output"):
        parser.add_argument("--" + option, type=Path, required=True)
    args = parser.parse_args()
    args.output = args.output.resolve()
    release = args.output / "release"
    release.mkdir(parents=True, exist_ok=False)
    for name, expected in BASELINE.items():
        path = args.baseline / name
        ensure_hash(path, expected)
        sha_file = path.with_suffix(".sha256")
        if sha_file.read_text(encoding="utf-8-sig").split()[0] != expected:
            raise ValueError(f"Baseline SHA file mismatch for {name}")
    for name, expected in INPUTS.items():
        ensure_hash(args.inputs / name, expected)

    with zipfile.ZipFile(args.baseline / "Motiquies-3.4.1-CurseForge.zip") as archive:
        manifest = json.loads(archive.read("manifest.json"))
    menus = compile_menus(args, args.rc10_menu.read_bytes())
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
