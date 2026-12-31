"""Exercise initial install recovery in a new directory. Never launches the PCL GUI."""
import argparse
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import tempfile
from zipfile import ZipFile

from compile_release import LOCK, MENU, checked, require, digest, external


def validate(standard351, portable351, extras, output):
    checked(standard351, LOCK["standard351"])
    checked(portable351, LOCK["portable351"])
    require(os.name == "nt", "Run portable QA on Windows")
    out = external(output)
    out.mkdir()
    passed = []

    def ok(label):
        print(label, flush=True)
        passed.append(label)

    with tempfile.TemporaryDirectory(dir=out, prefix="Portable QA 中文 ") as work:
        root = Path(work)
        with ZipFile(portable351) as package:
            require(package.testzip() is None, "Bad ZIP member")
            for n in package.namelist():
                require((root / n).resolve().is_relative_to(root), "Outside package")
            package.extractall(root)
        pack = root / "modpack.zip"
        require(digest(pack) == LOCK["standard351"], "Nested full pack mismatch")
        ok("Portable includes identical standard package")
        patch = root / "patch"
        script = patch / "portable_start.py"
        require("if sys.argv[1:] != ['--check-install']:" in script.read_text("utf-8-sig"),
                "Refusing to open a window")
        # --check-install validates the bundled PCL binary and lays down the initial owner record.
        subprocess.run([patch / "runtime/python.exe", "-X", "utf8", script, "--check-install"],
                       cwd=root, check=True, creationflags=subprocess.CREATE_NO_WINDOW, timeout=120)
        checked(root / "Plain Craft Launcher 2.exe",
                "e78df5bfe1d294b19a7a95fd64c362209da9ce1e87e400fff91dd54b50b7ec9b")
        marker = patch / "motiquies-first-install-351"
        require(marker.read_text("ascii") == LOCK["standard351"], "First-install receipt")
        ok("Verified PCL2 and first-install receipt")
        api = runpy.run_path(str(patch / "install_recovery.py"))
        require(api["VERSION"] == "Motiquies", "Unstable name")
        name = api["VERSION"]
        inst = root / ".minecraft/versions" / name

        def offline(target, urls, size, expected):
            require(target.name in LOCK["external"], "Unexpected download")
            require(LOCK["external"][target.name][2:] == [size, expected], "Upstream changed")
            shutil.copyfile(checked(extras / target.name, expected), target)

        def scenario(result):
            require(api["recover"](root, offline) == result, result)
            ok(result)

        def preserved():
            try:
                api["recover"](root, offline)
            except RuntimeError:
                return
            raise AssertionError("Personal directory touched")

        inst.mkdir(parents=True)
        marker.rename(patch / "held")
        preserved()
        require(inst.exists() and pack.exists(), "Absent receipt should protect the directory")
        (patch / "held").rename(marker)
        ok("Same name, no receipt, preserved")
        saves = inst / "options.txt"
        saves.write_bytes(b"keeper")
        preserved()
        require(saves.read_bytes() == b"keeper", "Options lost")
        saves.rename(root / "saved.txt")
        ok("Existing settings preserved")
        scenario("restart")
        require(not inst.exists() and pack.is_file(), "Expected new first-install attempt")
        scenario("first")
        with ZipFile(pack) as z:
            require(z.testzip() is None, "Bad standard ZIP")
            m = json.loads(z.read("manifest.json"))
            require((m["name"], m["version"]) == ("Motiquies", "3.5.1"), "Manifest version")
            for member in z.namelist():
                if not member.startswith("overrides/") or member.endswith("/"):
                    continue
                dest = inst / member[10:]
                require(dest.resolve().is_relative_to(inst), "Unexpected member")
                dest.parent.mkdir(parents=True, exist_ok=True)
                with z.open(member) as src, dest.open("xb") as f:
                    shutil.copyfileobj(src, f)
        (inst / (name + ".json")).write_text(json.dumps({"id": name, "versions": ["1.21.1", "21.1.248"]}))
        partial = inst / "mods" / MENU
        partial.write_bytes(b"PK")
        scenario("verified")
        checked(partial, LOCK[MENU])
        require(len(list((inst / "mods").glob("*.jar"))) == 313, "Mod count")
        scenario("installed")
        done = patch / "RC4B-installed"
        done.rename(patch / "held1")
        scenario("consumed")
        done.rename(patch / "held2")
        (inst / "saves").mkdir()
        partial.write_bytes(b"custom")
        scenario("played")
        require(partial.read_bytes() == b"custom", "Changed a played instance")
        ok("Played instance untouched")
    (out / "results.json").write_text(json.dumps(passed, indent=2) + "\n", "utf8")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("standard351", "portable351", "extras", "output"):
        p.add_argument(field, type=Path)
    validate(**{k: v.resolve() for k, v in vars(p.parse_args()).items()})
