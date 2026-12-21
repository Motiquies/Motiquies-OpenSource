"""Exercise the released signed RC4C updater and Android shutdown migration in MuMu."""

import argparse
import hashlib
import os
import shlex
import subprocess
import tempfile
from pathlib import Path
from uuid import uuid4
from zipfile import ZipFile


LEGACY = "524210631f539df9b77c20ec670acf4ca1797261294e3ebb496c46800996cecc"
UPDATED = "4a6fabcbbc91c1292cfe5c42e63edb2028c222eaf78dd93a569bb8181d257be9"
MENU = "mods/motiquies-menus-0.2.11.jar"
UPDATER = "mods/motiquies-updater.jar"
EXPECTED = {
    "options.txt": b"renderDistance:13\n",
    "config/motiquies-auto-update.txt": b"on\n",
    "config/jei/bookmarks.ini": b"test bookmark\n",
    "xaero/player/test-waypoint.txt": b"test waypoint\n",
    "saves/fixture/fixture.txt": b"test save\n",
}


def main():
    """Run the updater, confirmation, and shutdown replacement checks on an Android device."""
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("adb", "jdk", "pack", "menu"):
        parser.add_argument("--" + option, required=True, type=Path)
    parser.add_argument("--device", required=True)
    parser.add_argument("--runtime", required=True)
    args = parser.parse_args()
    token = uuid4().hex[:8]
    base = (
        "/sdcard/Android/data/com.movtery.zalithlauncher.v2/files/"
        f"motiquies-updater-341-qa-{token}"
    )
    transfer = f"/data/local/tmp/motiquies-updater-341-qa-{token}"
    command = [args.adb, "-s", args.device]
    runtime = shlex.quote(args.runtime)

    def adb(*parts):
        """Run an adb command against the selected device and return trimmed output."""
        return subprocess.check_output([*command, *map(str, parts)], text=True, timeout=150).strip()

    def shell(text):
        """Execute a device shell command without allocating a PTY."""
        return adb("shell", "-n", text)

    def java(path, cls, *parameters):
        """Launch a device-side Java class with the MuMu runtime library paths."""
        tokens = [path, cls, *parameters]
        suffix = " ".join(shlex.quote(str(value)) for value in tokens)
        return shell(f'cd {runtime} && LD_LIBRARY_PATH="$PWD/lib:$PWD/lib/server" ./bin/java -cp {suffix}')

    def checksum(path):
        """Return the device-side SHA-256 of an isolated fixture file."""
        return shell(f"sha256sum {shlex.quote(base + '/' + path)}").split()[0]

    with tempfile.TemporaryDirectory() as box:
        work = Path(box)
        with ZipFile(args.pack) as pack:
            previous = pack.read("overrides/" + UPDATER)
            original_menu = pack.read("overrides/" + MENU)
        assert hashlib.sha256(previous).hexdigest() == LEGACY
        for path, content in {
            **EXPECTED, UPDATER: previous, MENU: original_menu,
            ".motiquies-update/current": b"3.4.0-RC7\n",
        }.items():
            file = work / path
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(content)
        helper = Path(__file__).with_name("verify_worker.py")
        import runpy
        smoke = runpy.run_path(str(helper))["HARNESS"]
        start = work / "Smoke.java"
        start.write_text(
            "package org.motiquies.update; import java.nio.file.*; public final class Smoke {"
            " public static void main(String[] a) throws Exception { Boot.run(Path.of(a[0])); } }",
            encoding="utf8",
        )
        confirmation = work / "BootstrapSmoke.java"
        confirmation.write_text(smoke, encoding="utf8")
        classes = work / "classes"
        subprocess.run([args.jdk / "javac.exe", "--release", "21", "-cp",
                        os.pathsep.join(map(str, [work / UPDATER, args.menu.resolve()])),
                        "-d", classes, start, confirmation], check=True)
        with ZipFile(work / "harness.jar", "w") as jar:
            for clazz in classes.rglob("*.class"):
                jar.write(clazz, clazz.relative_to(classes).as_posix())
        # Stage a disposable fixture on the device; never touch the user's real game files.
        shell(f"mkdir {shlex.quote(base)} {shlex.quote(transfer)}")
        for name in ("mods", ".motiquies-update", "options.txt", "config", "xaero", "saves", "harness.jar"):
            adb("push", work / name, transfer + "/")
            shell(f"cp -R {shlex.quote(transfer + '/' + name)} {shlex.quote(base + '/')}")
        boot_path = f"{base}/harness.jar:{base}/{UPDATER}"
        menu_path = f"{base}/harness.jar:{base}/{MENU}"
        result = java(boot_path, "org.motiquies.update.Smoke", base)
        assert "MQ1 applied" in result, result
        assert checksum(UPDATER) == LEGACY
        assert shell(f"cat {base}/.motiquies-update/pending") == "3.4.0-RC10"
        java(menu_path, "org.motiquies.menus.BootstrapSmoke", "confirm", base)
        result = java(boot_path, "org.motiquies.update.Smoke", base)
        assert "confirmed 3.4.0-RC10" in result, result
        assert checksum(UPDATER) == LEGACY
        java(menu_path, "org.motiquies.menus.BootstrapSmoke", "schedule", base)
        assert checksum(UPDATER) == UPDATED
        assert checksum(f".motiquies-update/updater-before-{LEGACY}.jar.bak") == LEGACY
        for path, data in EXPECTED.items():
            assert checksum(path) == hashlib.sha256(data).hexdigest(), path
        print("PASS Android signed RC4C delta, title confirmation, shutdown replacement, backup and user files")
        print("Isolated fixture", base)


if __name__ == "__main__":
    main()
