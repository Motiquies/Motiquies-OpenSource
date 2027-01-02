"""Jade Liquid bytecode and isolated callback tests on both desktop and mobile payloads. No game."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile

from inputs import (ADDON, JADE, LOCK, NEXT, PREFIX, ROOT, Inputs, command, digest, members,
                    normal, portable, require, sha, write_json)
from patches import validate_jade
from jadeqa.probe import probe


def inspect_classes(paths: Inputs, file: Path):
    def listing(class_name):
        tool = paths.jdk / ("javap.exe" if paths.javac.suffix == ".exe" else "javap")
        return command([tool, "-J-Xmx80m", "-p", "-c", "-classpath", file,
                        "com.zfwear.jadeliquid." + class_name], ROOT).replace("\r", "")

    # Match the argument and the receiving field, not merely a translatable label.
    spec = listing("JadeLiquidConfig")
    enabled = re.search(r"// String enabled\n\s*\d+: iconst_([01])\n\s*\d+: invokevirtual .*"
                        r"Builder.define:\(Ljava/lang/String;Z\).*\n\s*\d+: putstatic .*Field ENABLED:", spec)
    require(LOCK["jadeliquid"]["default_enabled"] is False and enabled and enabled.group(1) == "0",
            "The reviewed default is off")
    home = listing("client.GuiGlass")
    init = home.partition("void onInit(")[2].partition("\n\n")[0]
    require("HomeConfigScreen" in init and "jadeliquid.title" in init and ".addListener:" in init
            and ".ENABLED:" not in init and "JadeLiquidConfigScreen." in home,
            "The settings button must also be available with the effect off")
    settings = listing("client.JadeLiquidConfigScreen")
    require("jadeliquid.enabled" in settings and all(
        re.search(r"JadeLiquidConfig.ENABLED:[^\n]+\n(?:[^\n]+\n){0,2}[^\n]+BooleanValue\." + op + ":",
                  settings) for op in ("set", "get")), "No working binding for the enable toggle")
    draw = listing("glass.GlassRenderer").partition("boolean draw(")[2].partition("\n\n")[0]
    guard = re.search(
        r"Code:\s+0: getstatic\s+#[0-9]+\s+// Field [^\n]+JadeLiquidConfig.ENABLED:[^\n]+"
        r"\s+\d+: invokevirtual [^\n]+BooleanValue.get:[^\n]+"
        r"\s+\d+: checkcast [^\n]+java/lang/Boolean\s+\d+: invokevirtual [^\n]+Boolean.booleanValue:[^\n]+"
        r"\s+\d+: ifeq\s+(\d+)\s+\d+: getstatic [^\n]+// Field failed:Z", draw)
    require(guard and re.search(r"\n\s+" + guard.group(1) + r": iconst_0\s+\d+: ireturn", draw),
            "The glass draw must check the live setting and return false before submitting cached materials")
    names = {}
    with ZipFile(file) as z:
        for language, labels in {"en_us": ["Jade Liquid settings", "Jade Liquid"],
                                 "zh_cn": ["Jade Liquid 设置", "总开关"]}.items():
            table = json.loads(z.read("assets/jadeliquid/lang/" + language + ".json"))
            names[language] = [table["jadeliquid.title"], table["jadeliquid.enabled"]]
            require(names[language] == labels, "Check release notes against current localization")
    return dict(default_enabled=False, glass_draw_gate="ENABLED.get() else return false", setting_names=names, binding="get/set", launcher="Jade HomeConfigScreen")


def verify(paths: Inputs, candidate: Path):
    candidate = candidate.resolve()
    require(ROOT in candidate.parents, "Use an isolated candidate")
    summary = json.loads((candidate / "verification.json").read_bytes())
    require(summary["target"] == NEXT and summary["published"] is False
            and summary["input_locks"] == digest(ROOT/"inputs.lock.json"), "Wrong candidate")
    pkg = candidate / "delivery" / normal(NEXT)
    pcl = candidate / "delivery" / portable(NEXT)
    for f in (pkg, pcl):
        require(digest(f) == summary["full"][f.name], "Package changed")
    with ZipFile(pcl) as archive, archive.open("modpack.zip") as embedded:
        require(hashlib.file_digest(embedded, "sha256").hexdigest() == summary["full"][pkg.name],
                "Portable launcher embeds a different package")
    with ZipFile(pkg) as archive:
        matches = [item.filename for item in members(archive) if
                   "jadeliquid" in re.sub(r"[-._ ]", "", item.filename.lower())]
        require(matches == [PREFIX + ADDON], "Check duplicate files and player config overrides")
        addon = archive.read(PREFIX + ADDON)
        validate_jade(addon, archive.read(PREFIX + JADE))
    component = candidate / "changes" / ADDON
    require(sha(addon) == digest(component) == summary["changed_files"][ADDON], "Wrong QA layer")
    require(ADDON in summary["mq1_payloads"] and not any(
        key.startswith("config/") for key in summary["mq1_payloads"]), "Unexpected managed config")
    return dict(game_started=False, simulated_dependencies=True, callback_result=probe(paths, pkg, component),
                packages=summary["full"], addon=sha(addon), size=len(addon),
                packaged_settings=False, **inspect_classes(paths, component))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--inputs", type=Path)
    cli.add_argument("--candidate", type=Path, required=True)
    cli.add_argument("--report", type=Path, required=True)
    args = cli.parse_args()
    require(ROOT in args.report.resolve().parents and not args.report.exists(), "Use a fresh local report")
    report = verify(Inputs(args.inputs), args.candidate)
    write_json(args.report, report)
    print("Verified both payloads, alpha callback pairing, default off and manual toggle. No player config override.")
