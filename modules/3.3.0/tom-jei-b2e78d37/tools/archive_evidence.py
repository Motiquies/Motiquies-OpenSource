from pathlib import Path
import difflib
import hashlib
import json
import shutil

root = Path(__file__).resolve().parents[1]
original = root.parents[1] / "qa-client330/game/mods/toms_storage-neoforge-1.21.1-2.4.1-perf5.2.jar"
expected = "35851f83707f11afa52113f8424e3c99c1d67ebc1e2f76b8ea938dc7be6ab740"
assert hashlib.sha256(original.read_bytes()).hexdigest() == expected
backup = root / "evidence/original" / original.name
backup.parent.mkdir(parents=True, exist_ok=True)
if not backup.exists():
    shutil.copyfile(original, backup)
assert backup.read_bytes() == original.read_bytes()
sources = [root / "build.py", root / "REPORT.md"]
for directory in ["src", "test", "tools"]:
    sources.extend(path for path in (root / directory).rglob("*") if path.is_file() and path.suffix in {".java", ".py", ".json", ".toml"})
patch = []
manifest = {}
for source in sorted(sources):
    relative = source.relative_to(root).as_posix()
    content = source.read_bytes()
    manifest[relative] = hashlib.sha256(content).hexdigest()
    patch.extend(difflib.unified_diff([], content.decode("utf-8").splitlines(keepends=True), fromfile="/dev/null", tofile="b/" + relative))
(root / "evidence/source-diff.patch").write_text("".join(patch), encoding="utf-8")
(root / "evidence/source-manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(f"Archived original, {len(sources)} source files, and full additive source diff")
