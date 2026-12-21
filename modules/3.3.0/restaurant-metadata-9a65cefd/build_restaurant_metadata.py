"""Build the reviewed Maid Restaurant 0.2.9 metadata-only maintenance JAR."""

import argparse
import copy
import difflib
import hashlib
import io
import json
from pathlib import Path
import re
import tomllib
import zipfile


SOURCE_SHA256 = "cc80278a000b3c7abb91ac923bfebacc60afc7cc7e605d0a63e6eb75373c98a0"
METADATA = "META-INF/neoforge.mods.toml"
VERSION = "0.2.9+motiquies.metadata.1"
SUBSTITUTIONS = {
    "${loader_version_range}": "[1,)",
    "${neo_version}": "21.1.217",
    "${minecraft_version_range}": "[1.21.1]",
    'version="0.2.9"': f'version="{VERSION}"',
}
DEPENDENCIES = [
    {"modId": "neoforge", "type": "required", "versionRange": "[${neo_version},)", "ordering": "NONE", "side": "BOTH"},
    {"modId": "minecraft", "type": "required", "versionRange": "${minecraft_version_range}", "ordering": "NONE", "side": "BOTH"},
    {"modId": "touhou_little_maid", "type": "required", "versionRange": "[1.5.0,)", "ordering": "NONE", "side": "BOTH"},
    {"modId": "kaleidoscope_cookery", "type": "required", "versionRange": "[1.1.2,)", "ordering": "NONE", "side": "BOTH"},
]


def sha256(data: bytes) -> str:
    """Return the lowercase SHA-256 hex digest of bytes."""
    return hashlib.sha256(data).hexdigest()


def validate_source(data: bytes) -> None:
    """Reject duplicate entries, signature files, CRC errors, or unreviewed release hashes."""
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError("Source contains duplicate ZIP entries")
        # Signed archives embed signature entries that would not match the reviewed release.
        signatures = [
            name for name in names
            if name.upper().startswith("META-INF/")
            and (name.upper().endswith((".SF", ".RSA", ".DSA", ".EC"))
                 or name.rsplit("/", 1)[-1].upper().startswith("SIG-"))
        ]
        if signatures:
            raise ValueError(f"Source contains signature entries: {signatures}")
        if archive.testzip() is not None:
            raise ValueError("Source ZIP CRC check failed")
    if sha256(data) != SOURCE_SHA256:
        raise ValueError("Source SHA256 differs from the reviewed official release")


def expand_metadata(metadata: str) -> str:
    """Validate reviewed metadata identity and replace each placeholder exactly once."""
    variables = re.findall(r"\$\{[^}]+\}", metadata)
    if sorted(variables) != sorted(list(SUBSTITUTIONS)[:3]):
        raise ValueError("Source metadata contains unexpected or repeated variables")
    parsed = tomllib.loads(metadata)
    mods = parsed.get("mods", [])
    if len(mods) != 1 or mods[0].get("modId") != "maid_restaurant" or mods[0].get("version") != "0.2.9":
        raise ValueError("Source mod identity differs from reviewed metadata")
    if parsed.get("loaderVersion") != "${loader_version_range}":
        raise ValueError("Source loader version differs from reviewed metadata")
    if parsed.get("dependencies", {}).get("maid_restaurant") != DEPENDENCIES:
        raise ValueError("Source dependencies differ from reviewed metadata")
    for old, new in SUBSTITUTIONS.items():
        if metadata.count(old) != 1:
            raise ValueError(f"Expected exactly one occurrence of {old}")
        metadata = metadata.replace(old, new, 1)
    if "${" in metadata:
        raise ValueError("Candidate still contains an unexpanded variable")
    return metadata


def build(source: Path, output: Path, receipt: Path) -> dict:
    """Rewrite only the mod metadata TOML in a verified JAR and write receipt plus diff files."""
    if source.resolve() == output.resolve():
        raise ValueError("Candidate must have a separate output path")
    source_data = source.read_bytes()
    validate_source(source_data)
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + ".tmp")
    with zipfile.ZipFile(io.BytesIO(source_data)) as original:
        before = original.read(METADATA).decode("utf-8")
        after = expand_metadata(before)
        # Preserve every original ZipInfo (order, timestamps, compression) for non-metadata entries.
        with zipfile.ZipFile(temporary, "w") as candidate:
            candidate.comment = original.comment
            for entry in original.infolist():
                content = after.encode("utf-8") if entry.filename == METADATA else original.read(entry)
                candidate.writestr(copy.copy(entry), content)
        # Reopen the candidate and prove only the metadata entry changed.
        with zipfile.ZipFile(temporary) as candidate:
            if candidate.testzip() is not None or candidate.namelist() != original.namelist():
                raise ValueError("Candidate ZIP entries or CRC differ unexpectedly")
            comparisons = []
            for name in original.namelist():
                old = original.read(name)
                new = candidate.read(name)
                same = old == new
                if name != METADATA and not same:
                    raise ValueError(f"Candidate changed non-metadata entry {name}")
                comparisons.append({"path": name, "before_sha256": sha256(old), "after_sha256": sha256(new), "equal": same})
    temporary.replace(output)
    result = {
        "source": str(source.resolve()),
        "source_url": "https://cdn.modrinth.com/data/RTiyYo0U/versions/vEgMAYm3/maid_restaurant-0.2.9.jar",
        "source_sha256": SOURCE_SHA256,
        "candidate": str(output.resolve()),
        "candidate_sha256": sha256(output.read_bytes()),
        "mod_version": VERSION,
        "changed_entries": [METADATA],
        "added_entries": [],
        "removed_entries": [],
        "substitutions": SUBSTITUTIONS,
        "entries": comparisons,
        "crc_verified": True,
        "runtime_verified": False,
    }
    receipt.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    diff = difflib.unified_diff(before.splitlines(True), after.splitlines(True), fromfile="official/" + METADATA, tofile="motiquies/" + METADATA)
    receipt.with_suffix(".diff").write_text("".join(diff), encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    result = build(args.source, args.output, args.receipt)
    print(json.dumps({key: result[key] for key in ("candidate", "candidate_sha256", "changed_entries", "runtime_verified")}, ensure_ascii=False))
