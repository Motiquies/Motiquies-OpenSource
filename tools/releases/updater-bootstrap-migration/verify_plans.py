"""Run all historical release plans against the original updater logic and test signatures."""

import argparse
import base64
import contextlib
import http.server
import os
import re
import subprocess
import tempfile
import threading
import zipfile
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

from plans import CHANNEL, MENU, UPDATER, sha
from verify_worker import HARNESS


def main():
    """Serve signed fixtures locally, run each historical plan, and verify results."""
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("delta", "boot", "engine-source", "engine", "external", "menu", "jdk"):
        parser.add_argument("--" + option, required=True, type=Path)
    parser.add_argument("--source", nargs=2, action="append", required=True)
    parser.add_argument("--live", action="store_true", help="Exercise the exact released updater against the public feed")
    args = parser.parse_args()
    javac, java = (args.jdk / f"{tool}.exe" for tool in ("javac", "java"))
    private = Ed25519PrivateKey.generate()
    public = base64.b64encode(private.public_key().public_bytes(Encoding.DER, PublicFormat.SubjectPublicKeyInfo)).decode()
    sources = dict(args.source)
    package = args.delta / f"Motiquies-{CHANNEL}-CurseForge.zip"
    downloads = {package.name: package.read_bytes(), args.engine.name: args.engine.read_bytes()}
    for version in sources:
        body = (args.delta / f"{version}.plan").read_bytes()
        downloads[f"Motiquies-{version}-update.txt"] = base64.b64encode(private.sign(body)) + b"\n" + body

    class Handler(http.server.BaseHTTPRequestHandler):
        """In-memory HTTP handler serving signed plan and carrier fixtures."""
        def do_GET(self):
            """Serve fixtures from memory, including single-range requests for deltas."""
            path = self.path.lstrip("/")
            if path not in downloads:
                self.send_error(404)
                return
            data = downloads[path]
            if requested := self.headers.get("Range"):
                match = re.fullmatch(r"bytes=(\d+)-(\d+)", requested)
                if not match:
                    self.send_error(416)
                    return
                start, end = map(int, match.groups())
                assert 0 <= start <= end < len(data)
                self.send_response(206)
                self.send_header("Content-Range", f"bytes {start}-{end}/{len(data)}")
                data = data[start : end + 1]
            else:
                self.send_response(200)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *_):
            """Silence per-request HTTP logging in test output."""
            pass

    with tempfile.TemporaryDirectory(dir=args.delta.parent, prefix="delta-qa-") as name:
        temp = Path(name).resolve()
        source = temp / "src"
        source.mkdir()
        with http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            # Build a local updater variant whose trusted key and download hosts point at this server.
            for name in ("Boot", "UpdatePreference", "Guards", "Fetch", "Engine"):
                origin = args.boot if name == "Boot" else args.engine_source / f"{name}.java"
                text = origin.read_text(encoding="utf-8")
                if name == "Boot":
                    text, count = re.subn(r"static final String\[\] KEYS=\{[^}]+\};",
                                          f'static final String[] KEYS={{"{public}"}};', text)
                    assert count == 1
                if name == "Fetch":
                    text = text.replace(
                        '"https://mc.yzstu.top/downloads/","https://motiquies.yuchan.moe/downloads/"',
                        f'"http://127.0.0.1:{server.server_port}/"',
                    )
                    assert "https://" not in text
                (source / f"{name}.java").write_text(text, encoding="utf-8")
            (source / "Smoke.java").write_text(
                "package org.motiquies.update; import java.nio.file.*; public class Smoke {"
                " public static void main(String[] args) throws Exception { Boot.run(Path.of(args[0])); } }",
                encoding="utf-8",
            )
            (source / "BootstrapSmoke.java").write_text(HARNESS, encoding="utf-8")
            if args.live:
                subprocess.run([javac, "--release", "21", "-cp", args.menu, "-d", temp,
                                source / "BootstrapSmoke.java"], check=True)
            else:
                subprocess.run(
                    [javac, "--release", "21", "-cp", args.menu, "-d", temp, *source.glob("*.java")], check=True
                )
            external = args.external.read_bytes()
            with contextlib.ExitStack() as cleanup:
                cleanup.callback(server.shutdown)
                for version, source_archive in sources.items():
                    with tempfile.TemporaryDirectory(dir=temp, prefix=f"{version}-") as game_path:
                        game = Path(game_path)

                        def put(relative, content):
                            """Write a fixture file into a disposable game directory."""
                            path = game / relative
                            path.parent.mkdir(exist_ok=True, parents=True)
                            path.write_bytes(content)

                        with zipfile.ZipFile(source_archive) as previous:
                            for entry in previous.namelist():
                                if entry.startswith(("overrides/mods/", "overrides/licenses/")) and not entry.endswith("/"):
                                    put(entry[10:], previous.read(entry))
                        if not (game / "mods" / args.external.name).exists():
                            put("mods/" + args.external.name, external)
                        pristine_updater = (game / UPDATER).read_bytes()
                        if args.live:
                            updater_path = game / UPDATER
                            runner = game / "qa-runner"
                            runner.mkdir()
                            subprocess.run([javac, "--release", "21", "-cp", updater_path, "-d", runner,
                                            source / "Smoke.java"], check=True)
                            boot_classpath = str(runner) + os.pathsep + str(updater_path)
                        else:
                            boot_classpath = str(temp)
                        keep = {
                            "config/motiquies-auto-update.txt": b"on\n",
                            "options.txt": b"renderDistance:17\n",
                            "kubejs/config/client.json": b'{"show_components":false}',
                            "config/jei/bookmarks.ini": b"bookmark",
                            "xaero/player/waypoints.txt": b"warp",
                            "mods/my-disabled.jar.disabled": b"disabled",
                        }
                        for path, data in keep.items():
                            put(path, data)
                        local = zipfile.ZipFile(game / "mods/user_custom.jar", "w")
                        with local:
                            local.writestr("META-INF/neoforge.mods.toml", '[[mods]]\nmodId="user_custom"\n')
                        keep["mods/user_custom.jar"] = (game / "mods/user_custom.jar").read_bytes()
                        put(".motiquies-update/current", (version + "\n").encode())

                        def launch():
                            """Run the updater entry point against the fixture game directory."""
                            subprocess.run([java, "-cp", boot_classpath, "org.motiquies.update.Smoke", game],
                                           check=True, timeout=40)

                        launch()
                        # The updater only stages a pending release; it must not replace itself yet.
                        assert (game / ".motiquies-update/pending").read_text().strip() == CHANNEL
                        assert (game / UPDATER).read_bytes() == pristine_updater
                        for row in (args.delta / f"{version}.plan").read_text(encoding="utf-8").splitlines()[1:]:
                            if row.startswith(("base\t", "id\t")):
                                continue
                            name, _, expected, *_ = row.split("\t")
                            installed = game / name
                            assert (not installed.exists() if expected == "-" else sha(installed.read_bytes()) == expected), name
                        cp = str(temp) + os.pathsep + str(game / MENU)
                        subprocess.run([java, "-cp", cp, "org.motiquies.menus.BootstrapSmoke", "confirm", game], check=True)
                        launch()
                        assert (game / ".motiquies-update/current").read_text().strip() == CHANNEL
                        assert all((game / name).read_bytes() == data for name, data in keep.items())
                        print("PASS", version, "signed delta, real menu confirmation, unchanged player settings", flush=True)


if __name__ == "__main__":
    main()
