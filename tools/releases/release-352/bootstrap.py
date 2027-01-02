"""Recompile the shipped 3.5.1 bootstrap before applying a bounded timeout-only revision."""
from pathlib import Path
from zipfile import ZipFile

from inputs import BOOT, LOCK, PREFIX, once, pack_jar, require, sha, unpack


MANIFEST = "META-INF/MANIFEST.MF"
MODIFIED = {"org/motiquies/update/Boot.class", "org/motiquies/update/Fetch.class", MANIFEST}
ENGINE = "org/motiquies/transaction/Engine.class"


def reviewed_sources(paths):
    """Read the approved checkout as an input. No changes are written back there."""
    repo = paths.releases.parents[1]
    result = {}
    for key, expected in LOCK["bootstrap_sources"].items():
        file = repo / key
        data = file.read_bytes().replace(b"\r\n", b"\n")
        require(sha(data) == expected, "Unreviewed updater source: " + key)
        require(file.name not in result, "Ambiguous updater source " + file.name)
        result[file.name] = data.decode("utf8")
    require(len(result) == 7, "Expected seven reviewed Java sources")
    return result


def timeout_patch(src):
    # Preserve MQ1 validation, origin order, cache freshness, exit handling and cancellation.
    revised = src.copy()
    boot = once(src["Boot.java"], " static void cleanState(Path d,String target)throws Exception {", """
 // The same per-request ceilings apply to the signed index, engine and both kinds of payload.
 static final int CONNECT_MS = 8_000;
 static final int READ_MS = 15_000;
 static void cleanState(Path d,String target)throws Exception {""")
    revised["Boot.java"] = once(boot, "con.setConnectTimeout(3500);con.setReadTimeout(5000);",
                                "con.setConnectTimeout(CONNECT_MS);con.setReadTimeout(READ_MS);")
    fetch = once(src["Fetch.java"], "public final class Fetch {", """public final class Fetch {
    // One shared budget per batch. Switching mirrors never restarts this clock.
    private static final long TRANSFER_NS = 180_000_000_000L;""")
    fetch = once(fetch, "return (int)Math.min(ms,4000);", "return (int)Math.min(ms, Boot.READ_MS);")
    fetch = once(fetch,
        "con.setConnectTimeout(remaining(until));con.setReadTimeout(external?15000:remaining(until));",
        """\n        con.setConnectTimeout(Math.min(Boot.CONNECT_MS, remaining(until)));
        con.setReadTimeout(remaining(until));
        """)
    revised["Fetch.java"] = once(fetch, "(warm ? 180L : 100L) * 1000000000L", "TRANSFER_NS")
    return revised


def compile_version(paths, work, template, source):
    directory = work / "src"
    directory.mkdir(parents=True)
    for name, text in sorted(source.items()):
        (directory / name).write_text(text, encoding="utf8", newline="\n")
    classes = paths.compile(list(directory.glob("*.java")), work / "classes", [], sdk=True)
    require(set(classes) == {n for n in template if n.endswith(".class")}, "Unexpected updater classes")
    require(sha(classes[ENGINE]) == LOCK["engine"], "Engine changed")
    return {**template, **classes}


def compile_pair(paths, work):
    with ZipFile(paths.standard351) as archive:
        original = archive.read(PREFIX + BOOT)
    require(sha(original) == LOCK["bootstrap"], "Unexpected 3.5.1 bootstrap")
    source = reviewed_sources(paths)
    old = compile_version(paths, work / "bootstrap351", unpack(original), source)
    require(pack_jar(old) == original, "3.5.1 could not be reproduced exactly")
    current = compile_version(paths, work / "bootstrap352", old, timeout_patch(source))
    current[MANIFEST] = once(current[MANIFEST], b"Implementation-Version: 1.1.0",
                            b"Implementation-Version: 1.1.1")
    require({n for n, data in current.items() if old[n] != data} == MODIFIED,
            "Only Boot, Fetch and the manifest can differ")
    result = pack_jar(current)
    require(len(result) == LOCK["loader_sizes"]["bootstrap352"] <= 262144, "Bootstrap exceeds the exit worker limit")
    return result


def build(paths, work):
    data = compile_pair(paths, work)
    require(sha(data) == LOCK["bootstrap352"], "Unexpected 3.5.2 build")
    return data
