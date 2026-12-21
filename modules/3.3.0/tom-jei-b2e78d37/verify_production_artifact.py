"""Fail closed on QA/diagnostic/vendor classes in the actual product archive."""
import argparse
import hashlib
from pathlib import Path
import tomllib
import zipfile

CLASSES = {
    "TomJeiFocusKey", "TomJeiIsolationMod", "TomSearchFocusGuard",
    "mixin/TomJeiRuntimeAccess", "mixin/TomJeiRuntimeLifecycleMixin",
    "mixin/TomJeiSearchHandlerMixin", "mixin/TomTerminalSearchMixin",
}


def verify(path):
    """Fail closed unless the production JAR contains only reviewed runtime classes/resources; return SHA-256."""
    with zipfile.ZipFile(path) as archive:
        assert archive.testzip() is None, "Invalid archive CRC"
        names = archive.namelist()
        expected = {"org/motiquies/tomjei/" + n + ".class" for n in CLASSES}
        actual = {n for n in names if n.endswith(".class")}
        # Exact class allowlist rejects diagnostic, test, vendor, or missing runtime classes.
        assert actual == expected, "Diagnostic/test/vendor or missing runtime classes: " + repr(actual ^ expected)
        for name in names:
            content = archive.read(name)
            # Scan every entry's bytes for diagnostic-only markers and QA references.
            assert not any(marker in content for marker in (
                b"TomJeiProbe", b"TomSearchProbeView", b"probeSnapshot",
                b"motiquies$searchText", b"motiquies$searchFocused", b"motiquies$searchMode",
                b"org/motiquies/qa/", b"qaclipboard")), "Diagnostic entrypoint/reference: " + name
        metadata = tomllib.loads(archive.read("META-INF/neoforge.mods.toml").decode())
        assert metadata["mods"][0]["version"] == "1.0.3-production", "Wrong product version"
        # The archive must contain exactly the runtime classes plus the three reviewed metadata/resource files.
        assert set(names) == expected | {"META-INF/MANIFEST.MF", "META-INF/neoforge.mods.toml", "motiquies_tom_jei_isolation.mixins.json"}, "Unexpected packaged resource"
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("artifact", type=Path)
    args = parser.parse_args()
    print("PRODUCTION ARCHIVE PASS " + verify(args.artifact))
