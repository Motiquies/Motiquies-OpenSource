"""Generate the 3.5.0 incremental update and unsigned indexes outside the source tree."""
from pathlib import Path
import argparse
import json
import tempfile
from zipfile import ZipFile
from compile_release import bridge, VERSION, CFG, FOOD, MENU, BOOT, RETRY, LOCK, checked, external, require

SOURCE = "3.5.0"
ARCHIVE = f"Motiquies-{VERSION}-CurseForge.zip"
FILES = (CFG, "mods/" + MENU, "mods/" + FOOD, "mods/" + RETRY)
PROTECTED = ("motiquies_menus", "motiquies_nether_quality", "motiquies_retry")


def inspect(path, lock):
    checked(path, LOCK[lock])
    with ZipFile(path) as z:
        require(len(z.infolist()) == len(set(z.namelist())), "Duplicate ZIP member")
        files = {n[10:]: bridge.sha(z.read(n)) for n in z.namelist()
                 if n.startswith("overrides/mods/") and n.endswith(".jar")}
        files[CFG] = bridge.sha(z.read("overrides/" + CFG))
        manifest = json.loads(z.read("manifest.json"))
        require([(r["projectID"], r["fileID"], r["required"]) for r in manifest["files"]]
                == [(a, b, True) for a, b, _, _ in LOCK["external"].values()], "Upstream drift")
        for mod, (_, _, _, digest) in LOCK["external"].items():
            require("mods/" + mod not in files, "Embedded third-party download")
            files["mods/" + mod] = digest
        return files


def plan(standard350, standard351, dest):
    dest = external(dest)
    old = inspect(standard350, "standard350")
    new = inspect(standard351, "standard351")
    require((old[CFG], old[bridge.MENU], old[bridge.UP]) ==
            (LOCK["config350"], LOCK["menu350"], bridge.BASE_UPDATER), "Base drift")
    require(new[bridge.UP] == LOCK["bootstrap"], "Unexpected bootstrap")
    require(len(old) == 312 and len(new) == 314, "Wrong install inventory")
    require({n for n in old.keys() | new.keys() if old.get(n) != new.get(n)}
            == set(FILES) | {bridge.UP}, "Unexpected mod changes")
    with ZipFile(standard351) as z:
        delta = bridge.jar({"overrides/" + n: z.read("overrides/" + n) for n in FILES})
    spans = bridge.bounds(delta)
    require(set(spans) == set(FILES), "Only release changes may be served as ranges")
    header = lambda a, b, engine: "\t".join(["MQ1", a, b, "1.21.1/21.1.248", "START", "END", engine])
    lines = [header(SOURCE, VERSION, bridge.ENGINE)]
    lines.extend("id\t" + n for n in PROTECTED)
    lines.extend("\t".join(["base", n, old[n]]) for n in sorted(old)
                 if n not in (CFG, "mods/" + BOOT))
    for n in FILES:
        require(spans[n][0] == new[n], n)
        lines.append("\t".join([n, old.get(n, "-"), *spans[n]]))
    files = {ARCHIVE: delta, SOURCE + ".unsigned": ("\n".join(lines) + "\n").encode(),
             VERSION + ".unsigned": (header(VERSION, VERSION, "-") + "\n").encode()}
    fingerprints = {key: bridge.sha(data) for key, data in files.items()}
    if "unsigned" in LOCK:
        require(fingerprints == LOCK["unsigned"], "Unexpected feed content")
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix="feed351-") as d:
        output = Path(d) / "feed"
        output.mkdir()
        for name, blob in files.items():
            (output / name).write_bytes(blob)
        output.rename(dest)
    print(json.dumps(fingerprints, indent=2))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for field in ("standard350", "standard351", "dest"):
        cli.add_argument(field, type=Path)
    plan(**vars(cli.parse_args()))
