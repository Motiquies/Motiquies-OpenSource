"""Compile a separate opt-in QA jar against the 3.5.0 client. Never install it."""

import argparse
import json
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAME = "motiquies-nether-quality-0.1.0-test.1.jar"


def inputs(settings, mods):
    sys.path.insert(0, str(HERE.parent / "motion-350"))
    sys.path.insert(0, str(HERE.parent / "bridge-350"))
    from build_bridge import verify_inputs
    from build_motion import checked, require

    env = verify_inputs(json.loads(settings.read_bytes()))
    # Prefer NeoForge's patched classes to the unpatched base Minecraft jar.
    patched = "neoforge-21.1.248-client.jar"
    env["cp"] = sorted(env["cp"], key=lambda file: Path(file).name != patched)
    require(Path(env["cp"][0]).name == patched, "missing NeoForge client")
    lock = json.loads((HERE / "inputs.lock.json").read_bytes())
    require(lock["releaseEligible"] is False, "test build only")
    for name, expected in lock["files"].items():
        require(Path(name).name == name, "invalid filename")
        checked(mods / name, expected)
    # No classes from the original cookery bridge are needed at compile time.
    jars = [mods / name for name in lock["files"] if name.startswith("kaleidoscope")]
    require(len(jars) == 2, "require both upstream jars")
    return env, jars, lock


def build(settings, mods, destination):
    env, jars, lock = inputs(settings, mods)
    from build_motion import compile_files, digest, require

    dest = destination.resolve()
    mods = mods.resolve()
    require(not dest.exists(), "output already exists")
    for src in (mods.parent, HERE.parents[2]):
        require(src not in dest.parents and src != dest, "use a separate lab")
    dest.parent.mkdir(exist_ok=True, parents=True)
    src = HERE / "src" / "main"
    with tempfile.TemporaryDirectory(prefix="food-", dir=dest.parent) as td:
        tmp = Path(td)
        content = compile_files(env, (src / "java").rglob("*.java"), tmp / "classes", jars)
        pkg = "org/motiquies/foodcompat/"
        expected = {
            pkg + name + ".class"
            for name in ("QualityCompat", "LegacyFood", "mixin/EverlastingFoodMixin")
        }
        require(
            expected <= set(content) <= expected | {pkg + "LegacyFood$1.class"},
            "unexpected compiled files",
        )
        for rel in sorted((src / "resources").rglob("*")):
            if rel.is_file():
                content[rel.relative_to(src / "resources").as_posix()] = rel.read_bytes().replace(
                    b"\r\n", b"\n"
                )
        content["LICENSE"] = (HERE / "LICENSE").read_bytes().replace(b"\r\n", b"\n")
        with zipfile.ZipFile(tmp / NAME, "w") as archive:
            for key in sorted(content):
                info = zipfile.ZipInfo(key)
                info.create_system = 0
                archive.writestr(info, content[key])
        fingerprint = digest((tmp / NAME).read_bytes())
        print(fingerprint, NAME, flush=True)
        require(fingerprint == lock["sha256"], "unexpected jar")
        qa = compile_files(
            env, [HERE / "qa" / "CompatibilityCases.java"], tmp / "test", [*jars, tmp / NAME]
        )
        require(
            set(qa) == {"org/motiquies/foodqa/CompatibilityCases.class"}, "unexpected test classes"
        )
        dest.mkdir()
        (tmp / NAME).rename(dest / NAME)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("operator", "client_mods", "new_output"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    build(args.operator, args.client_mods, args.new_output)
