"""Build the signed-release migration payload using the published 3.4.1 inputs."""

import argparse
import hashlib
import io
import os
import subprocess
import zipfile
from pathlib import Path


MENU = "motiquies-menus-0.2.11.jar"
UPDATER = "motiquies-updater.jar"
CLASS = "org/motiquies/menus/UpdaterBootstrapMigration.class"
CHANNEL = "3.4.0-RC10"
OFFICIAL_UPDATER = "4a6fabcbbc91c1292cfe5c42e63edb2028c222eaf78dd93a569bb8181d257be9"


def change_once(text, before, after):
    """Replace exactly one occurrence of ``before``, failing if the anchor is ambiguous."""
    if text.count(before) != 1:
        raise ValueError(f"Cannot identify the expected source line: {before}")
    return text.replace(before, after, 1)


def main():
    """Compile the bootstrap migration and package the updated menu JAR."""
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("release", "menu-source", "confirmation-source", "sdk", "javac", "out"):
        parser.add_argument("--" + option, required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    temp = args.out / "src"
    temp.mkdir()
    classes = args.out / "classes"
    with zipfile.ZipFile(args.release) as z:
        previous_menu = z.read("overrides/mods/" + MENU)
        official_updater = z.read("overrides/mods/" + UPDATER)
    # The worker embeds the exact official 3.4.1 updater bytes.
    if hashlib.sha256(official_updater).hexdigest() != OFFICIAL_UPDATER:
        raise ValueError("Bootstrap does not match the official 3.4.1 updater")
    base = args.out / "menu-before.jar"
    base.write_bytes(previous_menu)
    theme = (args.menu_source / "MenuTheme.java").read_text(encoding="utf-8")
    if '"Motiquies 3.4.0"' in theme:
        theme = change_once(theme, '"Motiquies 3.4.0"', '"Motiquies 3.4.1"')
    theme = change_once(
        theme, "NostalgiaInstall.schedule(FMLPaths.GAMEDIR.get());",
        "NostalgiaInstall.schedule(FMLPaths.GAMEDIR.get());\n"
        "        UpdaterBootstrapMigration.schedule(FMLPaths.GAMEDIR.get());",
    )
    version = (args.menu_source / "PackUpdate.java").read_text(encoding="utf-8")
    if '"3.4.0-RC8"' in version:
        version = change_once(version, '"3.4.0"', '"3.4.1"')
        version = change_once(version, '"3.4.0-RC8"', f'"{CHANNEL}"')
    else:
        version = change_once(version, '"3.4.0-RC9"', f'"{CHANNEL}"')
    confirmation = args.confirmation_source.read_text(encoding="utf-8")
    first, rest = confirmation.split("    private static final Map<String,String> CORE=Map.of(", 1)
    _, end = rest.split(");", 1)
    confirmation = first + (
        '    private static final Map<String,String> CORE=Map.ofEntries(\n'
        '        Map.entry("motiquies_menus","0.2.11"),\n'
        '        Map.entry("motiquies_frame_pacing","0.1.4"),\n'
        '        Map.entry("motiquies_client_migration","0.3.27"),\n'
        '        Map.entry("motiquies_meter","0.2.0"),\n'
        '        Map.entry("motiquies_mobile_lite","0.3.0"),\n'
        '        Map.entry("motiquies_dnd","0.1.1"),\n'
        '        Map.entry("motiquies_dnd_zh","1.0.0"),\n'
        '        Map.entry("createfactorycontroller","1.2.4-neoforge-1.21.1"),\n'
        '        Map.entry("dndesires","2.3a-BETA"),\n'
        '        Map.entry("immersive_paintings","0.7.15"),\n'
        '        Map.entry("karintea","1.0.0"),\n'
        '        Map.entry("gammazone","1.0.0"));'
    ) + end
    confirmation = confirmation.replace("PackUpdate.LOCAL", "PackUpdate.CHANNEL")
    sources = {
        "MenuTheme.java": theme,
        "PackUpdate.java": version,
        "UpdateConfirmation.java": confirmation,
        "UpdaterBootstrapMigration.java": Path(__file__).with_name("UpdaterBootstrapMigration.java").read_text(encoding="utf-8"),
    }
    for name, text in sources.items():
        (temp / name).write_text(text, encoding="utf-8", newline="\n")
    libs = sorted(args.sdk.glob("*.jar"))
    if not libs:
        raise ValueError("The NeoForge client SDK is empty")
    subprocess.run(
        [args.javac, "--release", "21", "-encoding", "UTF-8", "-proc:none", "-cp",
         os.pathsep.join(map(str, [base, *libs])), "-d", classes, *(temp / name for name in sources)],
        check=True,
    )
    changed = {p.relative_to(classes).as_posix(): p.read_bytes() for p in classes.rglob("*.class")}
    worker = io.BytesIO()
    with zipfile.ZipFile(worker, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(CLASS, changed[CLASS])
        z.writestr("motiquies-bootstrap/updater.jar", official_updater)
    # Splice the compiled migration class into the baseline menu JAR in original member order.
    with zipfile.ZipFile(base) as source, zipfile.ZipFile(args.out / MENU, "w", zipfile.ZIP_DEFLATED) as out:
        if set(changed) - set(source.namelist()) != {CLASS}:
            raise ValueError("Unexpected new class while compiling the migration")
        for name in source.namelist():
            out.writestr(name, changed[name] if name in changed else source.read(name))
        out.writestr(CLASS, changed[CLASS])
        out.writestr("motiquies-bootstrap/updater.jar", official_updater)
        out.writestr("motiquies-bootstrap/worker.jar", worker.getvalue())
    print(hashlib.sha256((args.out / MENU).read_bytes()).hexdigest(), MENU)


if __name__ == "__main__":
    main()
