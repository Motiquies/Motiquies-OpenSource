"""Build or check the offline updater-only ZIP for Motiquies 3.5.2, build 13.

Uses only Python's standard library. Reads two small ZIP members, without
extracting into an instance. No JAR execution, network, Java, or signing.
"""
from __future__ import annotations
import argparse
import io
import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_STORED

ROOT = Path(__file__).resolve().parent
STANDARD = "Motiquies-3.5.2-CurseForge.zip"
PACKAGE = "Motiquies-Updater-3.5.2.zip"
JAR = "motiquies-updater.jar"
MENU = "motiquies-menus-0.2.11.jar"
TEXT = "README.txt"
STD_BYTES = 742691327
MENU_BYTES = 280468
JAR_BYTES = 32116
STD_SHA = "eb92458b5cbe22c3d1975e850cff94d49b6da56bd73325efddf9bbf92ffd4df3"
MENU_SHA = "79b3d871769b8f55be56dba4632957c65ab160e051b2b329b16b358ebf0ac215"
JAR_SHA = "68a4a3aa0ec0f5817ac508edfb82b908cbf25260a1a2ef679ef5d0ecd54381ab"
TEXT_SHA = "f7d4264d66574545786b78337c130425d3ff3377f25b9884919abb53e47b0cf6"
ZIP_SHA = "5b72fb31a5b685453c4548af0bb4899ce9bc7d9e044d28d9d4c4878b29d4e60c"
REBUILD_SHA = "18d086ab6a3b6ee7530abf889ca3a2d4a4b39199b081c8bf965905b1a5995450"
HISTORY = {
    "Motiquies-Update-Recovery-3.5.1.zip": "75a3889d988df1fb910195a95408a78246581acd468ef1d249aa641f9f7cd00f",
    "Motiquies-Updater-3.5.1.zip": "6e182c19cc3a3034e977f7a62faf749a4540ca4148f8b54ccde36667a02781b2",
}


def check(condition, error):
    if not condition:
        raise ValueError(error)


def digest(data):
    return sha256(data).hexdigest()


def small(path, limit=512 * 1024):
    check(path.is_file() and not path.is_symlink() and 0 < path.stat().st_size <= limit, "Expected small input " + path.name)
    return path.read_bytes()


def sidecar(filename, expected):
    return f"{expected}  {filename}\n".encode("ascii")


def member(archive, name, size):
    matches = [i for i in archive.infolist() if i.filename == name]
    check(len(matches) == 1 and matches[0].file_size == size and matches[0].compress_size <= size + 1024,
          "Missing, ambiguous or unexpectedly large archive member " + name)
    return archive.read(matches[0])


def original(standard, rehash=False):
    check(standard.name == STANDARD and standard.stat().st_size == STD_BYTES, "Not the complete standard build 13 ZIP")
    if rehash:
        checksum = sha256()
        with standard.open("rb") as f:
            for chunk in iter(lambda: f.read(128 * 1024), b""):
                checksum.update(chunk)
        check(checksum.hexdigest() == STD_SHA, "Wrong standard archive")
    else:
        # Member-only mode binds the earlier complete, independent rebuild to this exact payload.
        prior = small(ROOT.parent / "audit/rebuild-13.json")
        check(digest(prior) == REBUILD_SHA, "Missing or invalid prior build receipt")
        files = json.loads(prior)["identical_files"]
        check(files["delivery/" + STANDARD] == STD_SHA and files["changes/mods/" + JAR] == JAR_SHA
              and files["changes/mods/" + MENU] == MENU_SHA, "Mismatch in previous full hash report")
        check(small(standard.with_suffix(".sha256")) == sidecar(STANDARD, STD_SHA), "Wrong standard package sidecar")
    with ZipFile(standard) as z:
        check(member(z, "overrides/.motiquies-update/current", 6) == b"3.5.2\n", "Wrong local version")
        source = member(z, "overrides/mods/" + JAR, JAR_BYTES)
        menu = member(z, "overrides/mods/" + MENU, MENU_BYTES)
    check(digest(source) == JAR_SHA and digest(menu) == MENU_SHA, "Unknown JAR")
    with ZipFile(io.BytesIO(menu)) as z:
        check(member(z, "motiquies-bootstrap/updater.jar", len(source)) == source, "Embedded updater differs")
    with ZipFile(io.BytesIO(source)) as z:
        check(z.testzip() is None and b"Implementation-Version: 1.1.1\r\n" in z.read("META-INF/MANIFEST.MF"),
              "Expected original updater 1.1.1")
        check(z.read("META-INF/services/net.neoforged.neoforgespi.locating.IModFileCandidateLocator")
              == b"org.motiquies.update.Early\n", "Unexpected locator")
    return source


def instructions():
    text = small(ROOT / TEXT).decode("utf-8")
    data = (text.strip().replace("\r\n", "\n").replace("\n", "\r\n") + "\r\n").encode("utf-8")
    check(digest(data) == TEXT_SHA and sidecar(JAR, JAR_SHA).rstrip() in data, "Readme does not match this updater")
    return data


def package(jar, text):
    output = io.BytesIO()
    with ZipFile(output, "w") as z:
        for name, payload in ((JAR, jar), (TEXT, text)):
            entry = ZipInfo(name, (2000, 1, 1, 0, 0, 0))
            entry.create_system = 0
            entry.external_attr = 0x20
            z.writestr(entry, payload, compress_type=ZIP_STORED)
    return output.getvalue()


def inspect(bundle, receipt, jar, text):
    check(len(bundle) == 36443 and digest(bundle) == ZIP_SHA, "Updater ZIP content mismatch")
    check(receipt == sidecar(PACKAGE, ZIP_SHA), "Incorrect updater sidecar")
    with ZipFile(io.BytesIO(bundle)) as z:
        check(z.namelist() == [JAR, TEXT] and z.testzip() is None, "Expected just the updater and instructions")
        check(z.read(JAR) == jar and z.read(TEXT) == text, "Updater or readme changed")


def check_history(folder):
    if not folder:
        return {}
    for name, expected in HISTORY.items():
        path = folder / name
        check(digest(small(path)) == expected and small(path.with_suffix(".sha256")) == sidecar(name, expected),
              "Historical 3.5.1 tool mismatch")
    return HISTORY.copy()


def negative_tests(bundle, receipt, jar, text):
    rejected = []
    for label, actual, hash_file in (
        ("truncated ZIP", bundle[:-1], receipt),
        ("changed updater", package(jar[:-1] + bytes([jar[-1] ^ 1]), text), receipt),
        ("changed instructions", package(jar, text + b"extra"), receipt),
        ("wrong checksum", bundle, sidecar(PACKAGE, JAR_SHA)),
        ("old filename", bundle, sidecar("Motiquies-Updater-3.5.1.zip", ZIP_SHA)),
    ):
        try:
            inspect(actual, hash_file, jar, text)
        except ValueError:
            rejected.append(label)
        else:
            raise ValueError("Invalid fixture accepted")
    return rejected


def write_or_verify_local(path, data, mode):
    # No overwrites, no writes outside this script's dedicated directory.
    check(path.parent == ROOT and not path.is_symlink(), "Unsafe output location")
    if mode == "build" and not path.exists():
        with path.open("xb") as f:
            f.write(data)
    check(small(path) == data, "Different output already exists. Review before rebuilding.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("build", "verify"))
    parser.add_argument("--standard", type=Path, required=True)
    parser.add_argument("--full", action="store_true", help="Read the full ZIP in 128 KiB chunks and verify its SHA-256")
    parser.add_argument("--history", type=Path, help="Read-only check of the two historical ZIPs and sidecars")
    parser.add_argument("--report", action="store_true", help="Save a new local proof in this directory")
    args = parser.parse_args()
    previous = check_history(args.history)
    jar = original(args.standard, args.full)
    text = instructions()
    bundle = package(jar, text)
    receipt = sidecar(PACKAGE, digest(bundle))
    inspect(bundle, receipt, jar, text)
    check(bundle == package(jar, text), "Non-reproducible archive")
    archive = ROOT / PACKAGE
    checksum = archive.with_suffix(".sha256")
    for path, data in ((archive, bundle), (checksum, receipt)):
        if path.exists() or path.is_symlink():
            write_or_verify_local(path, data, "verify")
    write_or_verify_local(archive, bundle, args.mode)
    write_or_verify_local(checksum, receipt, args.mode)
    inspect(small(archive), small(checksum), jar, text)
    rejected = negative_tests(bundle, receipt, jar, text)
    check(previous == check_history(args.history), "Historical tools changed")
    result = dict(standard=STANDARD, standard_sha256=STD_SHA, full_rehashed_in_this_run=args.full,
                  prior_rebuild_sha256=None if args.full else REBUILD_SHA, updater=JAR, updater_bytes=len(jar),
                  updater_sha256=digest(jar), updater_version="1.1.1", embedded_identical=True,
                  readme_sha256=digest(text), package=PACKAGE, package_bytes=len(bundle),
                  package_sha256=digest(bundle), checksum_sha256=digest(receipt),
                  historical_unchanged=previous, rejected=rejected, network=False, java_started=False,
                  signed=False, published=False)
    if args.report:
        data = (json.dumps(result, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        suffix = "-full" if args.full else ""
        write_or_verify_local(ROOT / ("verification" + suffix + ".json"), data, "build")
    print("PASS", PACKAGE, len(bundle), digest(bundle), "rejected", len(rejected), "historical", len(previous))


if __name__ == "__main__":
    main()
