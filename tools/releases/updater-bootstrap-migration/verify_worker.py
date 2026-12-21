"""Exercise the real menu confirmation and the shutdown worker on disposable instances."""

import hashlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path


HARNESS = """
package org.motiquies.menus;
import java.nio.file.*;
import java.nio.channels.FileChannel;
import java.util.Map;
public class BootstrapSmoke {
    public static void main(String[] args) throws Exception {
        Path game = Path.of(args[1]).toRealPath();
        var state = game.resolve(".motiquies-update");
        switch (args[0]) {
            case "confirm" -> {
                var core = Map.ofEntries(Map.entry("motiquies_menus","0.2.11"),
                    Map.entry("motiquies_frame_pacing","0.1.4"),
                    Map.entry("motiquies_client_migration","0.3.27"),
                    Map.entry("motiquies_meter","0.2.0"),
                    Map.entry("motiquies_mobile_lite","0.3.0"),
                    Map.entry("motiquies_dnd","0.1.1"),
                    Map.entry("motiquies_dnd_zh","1.0.0"),
                    Map.entry("createfactorycontroller","1.2.4-neoforge-1.21.1"),
                    Map.entry("dndesires","2.3a-BETA"),Map.entry("immersive_paintings","0.7.15"),
                    Map.entry("karintea","1.0.0"),Map.entry("gammazone","1.0.0"));
                if (!UpdateConfirmation.confirm(state, core::get)) throw new AssertionError("confirmation");
            }
            case "replace" -> System.out.println(UpdaterBootstrapMigration.replace(game));
            case "schedule" -> {
                try (var runningGame = FileChannel.open(game.resolve("mods/motiquies-updater.jar"))) {
                    UpdaterBootstrapMigration.schedule(game);
                    System.out.println("READY");
                    System.in.read();
                }
            }
            default -> throw new IllegalArgumentException(args[0]);
        }
    }
}
"""


def check(jdk, menu, archives):
    """Verify confirmation, pending, custom-bootstrap, shutdown, backup, and settings contracts.

    Each release archive is replayed in a fresh temporary player instance; the
    real menu harness runs ``confirm``, ``replace``, and ``schedule`` modes.
    """
    java = jdk / "java.exe"
    javac = jdk / "javac.exe"
    with zipfile.ZipFile(menu) as jar:
        updater = jar.read("motiquies-bootstrap/updater.jar")
        with zipfile.ZipFile(io.BytesIO(jar.read("motiquies-bootstrap/worker.jar"))) as worker:
            assert worker.read("motiquies-bootstrap/updater.jar") == updater
    with tempfile.TemporaryDirectory(dir=menu.parent, prefix="worker-check-") as name:
        home = Path(name)
        source = home / "BootstrapSmoke.java"
        source.write_text(HARNESS, encoding="utf-8")
        subprocess.run(
            [javac, "--release", "21", "-cp", menu, "-d", home, source], check=True
        )
        run = [java, "-cp", str(home) + os.pathsep + str(menu), "org.motiquies.menus.BootstrapSmoke"]
        for index, pack in enumerate(archives):
            # Seed each disposable instance with the legacy updater from this archive.
            with zipfile.ZipFile(pack) as z:
                old = z.read("overrides/mods/motiquies-updater.jar")
            game = home / f"player instance {index}"
            for folder in ("mods", "config", "xaero", ".motiquies-update"):
                (game / folder).mkdir(parents=True)
            installed = game / "mods/motiquies-updater.jar"
            installed.write_bytes(old)
            prefs = game / "config/motiquies-auto-update.txt"
            prefs.write_text("off\n")
            options = game / "options.txt"
            options.write_bytes(b"renderDistance:14\nfullscreen:true\n")
            waypoint = game / "xaero/my-waypoint"
            waypoint.write_bytes(b"keep")
            disabled = game / "mods/player-added.jar.disabled"
            disabled.write_bytes(b"keep")
            state = game / ".motiquies-update"
            (state / "current").write_text("3.4.0-RC10\n")
            result = subprocess.check_output([*run, "replace", game], text=True, timeout=12)
            assert result.strip() == "false" and installed.read_bytes() == old
            prefs.write_text("on\n")
            pending = state / "pending"
            pending.write_text("3.4.0-RC10\n")
            subprocess.run([*run, "confirm", game], check=True, timeout=12)
            assert (state / "healthy").read_text().strip() == "3.4.0-RC10"
            result = subprocess.check_output([*run, "replace", game], text=True, timeout=12)
            assert result.strip() == "false" and installed.read_bytes() == old
            pending.unlink()
            # Mimic an updater modified by the player. It must remain byte-for-byte intact.
            installed.write_bytes(old + b"custom")
            result = subprocess.check_output([*run, "replace", game], text=True, timeout=12)
            assert result.strip() == "false" and installed.read_bytes() == old + b"custom"
            installed.write_bytes(old)
            with subprocess.Popen([*run, "schedule", game], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as process:
                assert process.stdout.readline().strip() == b"READY"
                assert installed.read_bytes() == old, "Updater replaced while parent was still running"
                process.stdin.write(b"\n")
                process.stdin.flush()
                assert process.wait(timeout=20) == 0
            until = time.monotonic() + 20
            while installed.read_bytes() != updater and time.monotonic() < until:
                time.sleep(0.1)
            assert installed.read_bytes() == updater, f"Shutdown migration failed for {pack.name}"
            backup = state / ("updater-before-" + hashlib.sha256(old).hexdigest() + ".jar.bak")
            assert backup.read_bytes() == old
            assert prefs.read_text() == "on\n"
            assert options.read_bytes() == b"renderDistance:14\nfullscreen:true\n"
            assert waypoint.read_bytes() == disabled.read_bytes() == b"keep"
            result = subprocess.check_output([*run, "replace", game], text=True, timeout=12)
            assert result.strip() == "false", "Already migrated JAR must not be modified"
            print("PASS", pack.name, "confirmation, off, pending, custom bootstrap, shutdown, backup, settings", flush=True)


if __name__ == "__main__":
    check(Path(sys.argv[1]), Path(sys.argv[2]).resolve(), [Path(p) for p in sys.argv[3:]])
