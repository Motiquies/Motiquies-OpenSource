"""Build the resource-only JEI list renderer texture aliases from user-supplied upstream textures."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import shutil
import zipfile

ROOT = Path(__file__).resolve().parent
LOCK = json.loads((ROOT / "dependencies.lock.json").read_text(encoding="utf-8"))
TARGET = LOCK["artifact"]["file"]
TIMESTAMP = (2026, 8, 18, 21, 24, 30)


def main():
    """Validate locked textures and write the deterministic resource-only JAR to a new output directory."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--texture-dir", required=True, type=Path,
                        help="Directory containing the three upstream textures under their jarPath paths")
    parser.add_argument("--output", required=True, type=Path, help="New output directory outside the repository")
    args = parser.parse_args()
    texture_root = args.texture_dir.resolve(strict=True)
    output = args.output.resolve()
    # Keep outputs outside the repository and input tree, and refuse to overwrite existing output.
    if output == ROOT or output.is_relative_to(ROOT) or output == texture_root:
        raise SystemExit("Output must be outside the repository and input directories")
    if output.exists():
        raise SystemExit("Refusing to overwrite an existing output directory")
    files = {"META-INF/neoforge.mods.toml": (ROOT / "src/main/resources/META-INF/neoforge.mods.toml").read_bytes()}
    # Every upstream texture must match its locked length and SHA-256 digest.
    for item in LOCK["textures"]:
        source = texture_root.joinpath(*item["jarPath"].split("/"))
        if not source.is_file():
            raise SystemExit(f"Missing upstream texture: {item['jarPath']}")
        data = source.read_bytes()
        if len(data) != item["bytes"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
            raise SystemExit(f"Unexpected upstream texture bytes: {item['jarPath']}")
        files[item["jarPath"]] = data
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name in sorted(files):
            data = files[name]
            # Fixed timestamp, DOS host system, and 0600 mode keep ZIP bytes reproducible.
            info = zipfile.ZipInfo(name, TIMESTAMP)
            info.create_system = 0
            info.external_attr = 0o600 << 16
            # Metadata is deflated; textures are already compressed so they are stored.
            compressed = zipfile.ZIP_DEFLATED if name.endswith((".toml", ".json")) else zipfile.ZIP_STORED
            info.compress_type = compressed
            archive.writestr(info, data, compress_type=compressed)
    output.mkdir(parents=True)
    (output / TARGET).write_bytes(buffer.getvalue())
    shutil.copyfile(ROOT / "LICENSE", output / "LICENSE")
    print(hashlib.sha256(buffer.getvalue()).hexdigest(), TARGET)
    print("Historical reference SHA-256:", LOCK["artifact"]["sha256"])


if __name__ == "__main__":
    main()
