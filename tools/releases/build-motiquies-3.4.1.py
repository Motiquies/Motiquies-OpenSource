"""Build 3.4.1 candidate archives from the verified 3.4.0 client release."""

import argparse
import hashlib
import io
import json
import os
import re
import subprocess
import zipfile
from pathlib import Path


VERSION = "3.4.1"
CHANNEL = "3.4.0-RC9"
MENUS = "overrides/mods/motiquies-menus-0.2.11.jar"
UPDATER = "overrides/mods/motiquies-updater.jar"
MODS = {
    "karintea-1.21.1-1.0.0.jar": "388621308786eaaf9fa9e6236842224997cba668c10408fe0318577fd2b2759f",
    "gammazone-1.0.0.jar": "b60b7e8080774a524c3f64ec439783f5e4817a43cce25bfe553e928713a610c8",
}


def digest(path):
    """Return the SHA-256 hex digest of a file using streaming reads."""
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def ensure_hash(path, expected):
    """Raise ``ValueError`` unless ``path`` hashes to ``expected``."""
    if digest(path) != expected:
        raise ValueError(f"Unexpected SHA-256 for {path.name}")


def compile_menus(args, base):
    """Compile the 3.4.1 menu source edits and splice only those classes into the baseline JAR.

    Returns the rebuilt JAR bytes. Existing archive member order is preserved so
    the candidate remains byte-stable apart from the changed classes.
    """
    source = args.output / "src"
    classes = args.output / "classes"
    source.mkdir(exist_ok=True)
    classes.mkdir(exist_ok=True)
    baseline = args.output / Path(MENUS).name
    baseline.write_bytes(base)
    changes = {
        "MenuTheme.java": [('"Motiquies 3.4.0"', f'"Motiquies {VERSION}"')],
        "PackUpdate.java": [
            ('"3.4.0-RC8"', f'"{CHANNEL}"'), ('"3.4.0"', f'"{VERSION}"'),
        ],
        "WindowTitle.java": [
            ('if ("Motiquies', 'if ("Motiquies 3.4.0".equals(title) || "Motiquies'),
            ('return "Motiquies 3.4.0";', f'return "Motiquies {VERSION}";'),
        ],
    }
    for name, replacements in changes.items():
        text = (args.menu_source / name).read_text(encoding="utf-8")
        for before, after in replacements:
            if before not in text:
                raise ValueError(f"Unrecognized 3.4.0 source in {name}")
            text = text.replace(before, after, 1)
        (source / name).write_text(text, encoding="utf-8", newline="\n")
    dependencies = sorted(args.sdk.glob("*.jar"))
    if not dependencies:
        raise ValueError("Missing the NeoForge client compile classpath")
    subprocess.run(
        [
            args.javac, "--release", "21", "-encoding", "UTF-8", "-proc:none",
            "-cp", os.pathsep.join(map(str, [baseline, *dependencies])),
            "-d", classes, *(source / name for name in changes),
        ],
        check=True,
    )
    compiled = {p.relative_to(classes).as_posix(): p.read_bytes() for p in classes.rglob("*.class")}
    result = io.BytesIO()
    # Rebuild deterministically: keep baseline entry order and only replace compiled classes.
    with zipfile.ZipFile(io.BytesIO(base)) as before, zipfile.ZipFile(result, "w", 8) as after:
        if not compiled or not compiled.keys() <= set(before.namelist()):
            raise ValueError("Compiled menu classes do not match baseline layout")
        for name in before.namelist():
            after.writestr(name, compiled[name] if name in compiled else before.read(name))
    return result.getvalue()


def update_version(data):
    """Rewrite plain 3.4.0 version strings to 3.4.1 without touching RC tags."""
    return re.sub(rb"3\.4\.0(?!-RC[0-9])", VERSION.encode("ascii"), data)


def compile_updater(args, base):
    """Rebuild the updater bootstrap with 3.4.1 version ranking and signing keys.

    The baseline JAR must be unsigned and the source must already contain the
    active signing public keys; only Boot classes are rewritten.
    """
    directory = args.output / "updater"
    directory.mkdir()
    baseline = directory / "baseline.jar"
    baseline.write_bytes(base)
    text = args.updater_source.read_text(encoding="utf-8")
    with zipfile.ZipFile(io.BytesIO(base)) as archive:
        boot = archive.read("org/motiquies/update/Boot.class")
    keys = re.findall(r'MCow[A-Za-z0-9/+=]+', text)
    if not keys or any(key.encode("ascii") not in boot for key in keys):
        raise ValueError("Updater source does not contain the active signing public keys")
    text = text.replace('INITIAL="3.4.0-RC3"', 'INITIAL="3.4.0-RC4"')
    begin = text.index(" static int rank(")
    end = text.index(" static byte[] download", begin)
    text = text[:begin] + r''' private static final java.util.regex.Pattern RELEASE =
     java.util.regex.Pattern.compile("3\\.4\\.(0|[1-9][0-9]{0,3})(?:-RC([1-9][0-9]{0,3}))?");

 static int rank(String version) throws IOException {
  var release = RELEASE.matcher(version);
  require(release.matches(), "unsupported release");
  int patch = Integer.parseInt(release.group(1));
  int candidate = release.group(2) == null ? 10000 : Integer.parseInt(release.group(2));
  return patch * 10001 + candidate;
 }
''' + text[end:]
    source = directory / "Boot.java"
    source.write_text(text, encoding="utf-8", newline="\n")
    subprocess.run(
        [args.javac, "--release", "21", "-proc:none", "-cp", baseline, "-d", directory, source],
        check=True,
    )
    changed = {
        jar_path.relative_to(directory).as_posix(): jar_path.read_bytes()
        for jar_path in directory.rglob("*.class")
    }
    result = io.BytesIO()
    # Rebuild deterministically from the baseline order, rejecting signed inputs.
    with zipfile.ZipFile(io.BytesIO(base)) as before, zipfile.ZipFile(result, "w", 8) as after:
        if changed.keys() != {"org/motiquies/update/Boot.class", "org/motiquies/update/Boot$Module.class"}:
            raise ValueError("Unexpected updater class changes")
        if not changed.keys() <= set(before.namelist()):
            raise ValueError("The baseline updater is missing expected classes")
        for entry in before.namelist():
            if re.fullmatch(r"META-INF/[^/]+\.(SF|RSA|DSA|EC)", entry, flags=re.IGNORECASE):
                raise ValueError("The baseline updater is JAR-signed")
            after.writestr(entry, changed[entry] if entry in changed else before.read(entry))
    return result.getvalue()


def main():
    """Build and verify standard and portable 3.4.1 archives from the 3.4.0 baseline."""
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("baseline", "menu-source", "updater-source", "sdk", "javac", "inputs", "output"):
        parser.add_argument("--" + option, type=Path, required=True)
    args = parser.parse_args()
    release = args.output / "release"
    release.mkdir(parents=True, exist_ok=False)
    standard_old = args.baseline / "Motiquies-3.4.0-CurseForge.zip"
    portable_old = args.baseline / "Motiquies-3.4.0-PCL2-portable.zip"
    # Verify every pinned baseline input before emitting any candidate archive.
    for original in (standard_old, portable_old):
        ensure_hash(original, original.with_suffix(".sha256").read_text(encoding="utf-8-sig").split()[0])
    for file, sha in MODS.items():
        ensure_hash(args.inputs / file, sha)
    standard = release / f"Motiquies-{VERSION}-CurseForge.zip"
    portable = release / f"Motiquies-{VERSION}-PCL2-portable.zip"
    with zipfile.ZipFile(standard_old) as before, zipfile.ZipFile(standard, "w", 8, compresslevel=1) as after:
        menus = compile_menus(args, before.read(MENUS))
        updater = compile_updater(args, before.read(UPDATER))
        for name in before.namelist():
            data = before.read(name)
            if name == MENUS:
                data = menus
            elif name == UPDATER:
                data = updater
            elif name == "overrides/.motiquies-update/current":
                if data.strip() != b"3.4.0-RC8":
                    raise ValueError("Unexpected initial channel")
                data = (CHANNEL + "\n").encode("ascii")
            elif name in ("manifest.json", "overrides/kubejs/config/client.json", "安装及动作资源包说明.txt"):
                data = update_version(data)
            after.writestr(name, data)
        for file in MODS:
            path = args.inputs / file
            after.write(path, "overrides/mods/" + file)
            license_name = path.stem + "-LICENSE.txt"
            after.write(args.inputs / license_name, "overrides/licenses/" + license_name)
    standard_sha = digest(standard)
    # Verify archive CRCs and embedded version before embedding in the portable shell.
    with zipfile.ZipFile(standard) as archive:
        if archive.testzip() or json.loads(archive.read("manifest.json"))["version"] != VERSION:
            raise ValueError("Standard archive verification failed")
        sizes = {
            Path(name).name: archive.getinfo(name).file_size
            for name in archive.namelist()
            if name.startswith("overrides/mods/") and name.endswith(".jar")
        }
    sizes["DnDesires-1.21.1-2.3a-BETA.jar"] = 1249099
    with zipfile.ZipFile(portable_old) as before, zipfile.ZipFile(portable, "w") as after:
        for name in before.namelist():
            if name == "modpack.zip":
                after.write(standard, name)
                continue
            data = before.read(name)
            if name == "patch/install_recovery.py":
                old_sha = digest(standard_old).encode("ascii")
                before_size = str(standard_old.stat().st_size).encode("ascii")
                after_size = str(standard.stat().st_size).encode("ascii")
                if old_sha not in data or before_size not in data:
                    raise ValueError("Portable recovery metadata does not match baseline")
                data = update_version(data).replace(old_sha, standard_sha.encode("ascii")).replace(before_size, after_size)
                # Compile-check the recovery helper so syntax errors fail the build.
                compile(data, name, "exec")
            elif name == "patch/rc4b-sizes.json":
                data = json.dumps(sizes).encode("utf-8")
            elif name in ("使用说明.txt", "patch/portable_start.py"):
                data = update_version(data)
            after.writestr(name, data)
    # Confirm the portable wrapper embeds the exact standard archive bytes.
    with zipfile.ZipFile(portable) as archive, archive.open("modpack.zip") as pack:
        if hashlib.file_digest(pack, "sha256").hexdigest() != standard_sha:
            raise ValueError("Portable archive embeds a different pack")
    for path in (standard, portable):
        sha = digest(path)
        path.with_suffix(".sha256").write_text(f"{sha}  {path.name}\n", encoding="utf-8")
        print(path.name, path.stat().st_size, sha)


if __name__ == "__main__":
    main()
