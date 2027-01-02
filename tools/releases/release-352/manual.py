"""Receipt generation for proven, obsolete rollback holds. No historical executable is added to a package."""
from __future__ import annotations

import hashlib
from zipfile import ZipFile

from inputs import (BASE, OLD, NEXT, LOCK, ROOT, PREFIX, MOD, RETRY, NEXT_COUNT, check, once,
                    pack_jar, require, sha, unpack)

REPAIR = ROOT / "repair"
HELPER_JAR = "motiquies-legacy-hold-350-1.0.0.jar"
LEGACY = "org.motiquies.legacy350"
CURRENT = "org.motiquies.retry"
JOURNAL = "9ffafa0ce39d8297a8e9b22ec489a81dff10d204d74651ddeb7dd0acd539cf16"
RC6_LENGTHS = (2213287, 41424, 175887, 32570)
HISTORICAL = "3.4.0-RC6"
COUNT = {OLD: 311, NEXT: NEXT_COUNT}
CHECKS = {OLD: 25, NEXT: 27}
DIRECTORY = {OLD: "motiquies_legacy350", NEXT: "verification"}


def core_name(version):
    return DIRECTORY[version] + "/" + version + ".tsv"


def manifest_name(version):
    return DIRECTORY[version] + "/manual-" + version + ".tsv"


def routes(paths, version):
    legacy = check(REPAIR / "rc6-to-stable.tsv", JOURNAL).read_bytes()
    yield HISTORICAL, "3.4.0", "legacy", legacy, RC6_LENGTHS
    if version == OLD:
        return
    # Journal v1 stores three columns. Use only the reviewed four-file transition and its pinned lengths.
    name = "Motiquies-3.5.0-update.txt"
    feed = check(paths.signed351 / name, LOCK["signed351"][name]).read_bytes().decode("utf-8").splitlines()
    assert_header = feed[1].split("\t")
    require(assert_header[:3] == ["MQ1", OLD, BASE] and assert_header[-1] == LOCK["engine"], "Wrong feed")
    changes = [row.split("\t") for row in feed[2:] if row.startswith(("mods/", "kubejs/"))]
    require(len(changes) == 4 and all(len(row) == 7 for row in changes), "Unknown 3.5.1 journal")
    native = "".join("\t".join(row[:3]) + "\n" for row in changes).encode()
    yield OLD, BASE, "native", native, [int(row[5]) for row in changes]


def managed(paths, version, changes):
    package = paths.standard350 if version == OLD else paths.standard351
    files = {}
    with ZipFile(package) as zipped:
        for entry in zipped.infolist():
            name = entry.filename.removeprefix(PREFIX)
            if name.startswith(MOD) and name.endswith(".jar") and name not in changes:
                with zipped.open(entry) as f:
                    files[name] = entry.file_size, hashlib.file_digest(f, "sha256").hexdigest()
    for name, (_, _, size, digest) in LOCK["external"].items():
        require(MOD + name not in files, "External dependency accidentally embedded")
        files[MOD + name] = size, digest
    for name, data in changes.items():
        if name != RETRY:
            require(name.startswith(MOD) and name.endswith(".jar"), "Unexpected file in receipt")
            files[name] = len(data), sha(data)
    return files


def receipt(paths, version, changes, retry_files=None):
    """Use real filenames and SHA-256. Bind the self-referential recovery JAR by canonical content."""
    lines = ["V\t" + version]
    for start, target, mode, journal, sizes in routes(paths, version):
        checksum = sha(journal)
        lines.append("\t".join(["R", start, target, mode, checksum, LOCK["engine"]]))
        for row, size in zip(journal.decode().splitlines(), sizes, strict=True):
            path, _, digest = row.split("\t")
            lines.append("\t".join(["S", checksum, path, str(size), digest]))
    files = managed(paths, version, changes)
    if version == NEXT:
        content = "".join(n + "\t" + sha(blob) + "\n" for n, blob in sorted(retry_files.items())
                          if n != manifest_name(version)).encode()
        files[RETRY] = -1, sha(content)
    require(len(files) == COUNT[version], "Missing managed JAR")
    for name, (size, digest) in sorted(files.items()):
        lines.append("\t".join(["F", name, str(size), digest]))
    return ("\n".join(lines) + "\n").encode()


def source(name, version):
    original = (REPAIR / name).read_text("utf-8")
    if version == OLD:
        original = original.replace("package " + CURRENT + ";", "package " + LEGACY + ";")
    substitutions = {"@VERSION@": version, "@MOD_COUNT@": str(COUNT[version]), "@CORE_COUNT@": str(CHECKS[version]),
                     "@MANIFEST@": manifest_name(version), "@SELF@": RETRY if version == NEXT else "",
                     "@CORE@": core_name(version)}
    for key, value in substitutions.items():
        original = original.replace(key, value)
    if version == NEXT:
        original = install_handoff(name, original)
    return original


def install_handoff(name, original):
    """Keep the older standalone 3.5.0 helper byte-for-byte unchanged."""
    if name == "CompatibleBootstrap.java":
        for tag, key in (("FRESH_SHA", "bootstrap352"), ("SHA_351", "bootstrap"), ("SHA_350", "bootstrap350")):
            size_tag = "FRESH_SIZE" if tag == "FRESH_SHA" else tag.replace("SHA", "SIZE")
            original = once(original, "@" + tag + "@", LOCK[key])
            original = once(original, "@" + size_tag + "@", str(LOCK["loader_sizes"][key]))
    elif name == "ManualInstall.java":
        original = once(original, "    private final Path root, dir;",
                        '    private final Path root, dir;\n    private String predecessor = "fresh";')
        original = once(original, "        String actual;\n        if (ownJar)", """        String actual;
        if (path.equals(root.resolve(CompatibleBootstrap.FILE)) && mark.bytes != item.length) {
            // Only replace this one receipt expectation. The same length, digest and stamp
            // verification below remains mandatory for every approved predecessor.
            String allowed = CompatibleBootstrap.alternative(root, mark.bytes, item.length, item.digest);
            require(allowed != null, "BOOTSTRAP");
            item = new Item(mark.bytes, allowed);
            predecessor = allowed;
        }
        if (ownJar)""")
        original = once(original, '+" managed="+MOD_COUNT+', '+" managed="+MOD_COUNT+" bootstrap="+predecessor+')
    elif name == "ManualReview.java":
        original = once(original, "                    title.resize(mc, title.width, title.height);",
                        """                    // The first title-frame check ran while the old hold was still set.
                    // Retry only after this verified manual installation has been committed.
                    try {
                        org.motiquies.menus.UpdaterBootstrapMigration.schedule(root);
                    } catch (LinkageError ex) {
                        System.getLogger("Motiquies").log(System.Logger.Level.WARNING,
                            "Bootstrap handoff deferred to next startup", ex);
                    }
                    title.resize(mc, title.width, title.height);""")
    return original


def integrate(paths, retry):
    """Keep the pinned diagnostic implementation, attaching only the stable-title review logic."""
    old = once(retry, "    private RetryGate gate;", """    private RetryGate gate;
    private final ManualReview review = new ManualReview(root);
    private long reviewPreference;""")
    old = once(old, "return issue!=null && enabled && !armed", "return issue!=null && !review.checking() && enabled && !armed")
    old = once(old, """        enabled=Evidence.enabled(root);
        boolean show=""", """        boolean before=enabled;
        enabled=Evidence.enabled(root);
        if (before != enabled) review.reset();
        boolean show=""")
    old = once(old, "        if (busy || mc.level!=null) return;", """        if (issue!=null && !busy) {
            long now=System.nanoTime();
            if (now >= reviewPreference) {
                reviewPreference=now+1_000_000_000L;
                if (enabled != Evidence.enabled(root)) syncEnabled();
            }
            review.frame(mc, enabled, () -> trace!=null && trace.sessionOwned(), result -> {
                if ("RECOVERED".equals(result)) {
                    issue=null;
                    shown=false;
                }
                log("MANUAL","check="+result);
                syncEnabled();
            });
        }
        if (busy || mc.level!=null) return;""")
    marks = paths.source("retry-350/src/org/motiquies/retry/Checkpoints.java")
    marks = once(marks, '"MIXIN","MOD","SETUP","CLIENT"', '"MANUAL","MIXIN","MOD","SETUP","CLIENT"')
    marks = once(marks, "    boolean anotherInstance()", """    boolean sessionOwned() { return token!=null && token.isValid(); }
    boolean anotherInstance()""")
    return {"RetryClient.java": old, "Checkpoints.java": marks, **{
        name: source(name, NEXT) for name in ("ManualInstall.java", "ManualReview.java", "CompatibleBootstrap.java")}}


def helper(paths, temp):
    """Build an extra removable client mod. Uses a separate package, mod ID and resource namespace."""
    with ZipFile(paths.standard351) as z:
        original = z.read(PREFIX + RETRY)
        require(sha(original) == LOCK["recovery"], "Recovery ABI drift")
        prior = unpack(original)
    src = temp / "legacy-src"
    src.mkdir()
    java = []
    for name in ("ManualReview.java", "ManualInstall.java", "Legacy350Client.java"):
        file = src / name
        file.write_text(source(name, OLD), "utf8", newline="\n")
        java.append(file)
    built = paths.compile(java, temp / "legacy-classes", [], sdk=True)
    require(all(key.startswith(LEGACY.replace(".", "/") + "/") for key in built), "Split package")
    meta = "META-INF/neoforge.mods.toml"
    descriptor = prior[meta].decode().split("[[mixins]]")[0]
    descriptor = descriptor.replace("motiquies_retry", "motiquies_legacy350")
    descriptor = descriptor.replace("Motiquies Update Recovery", "Motiquies 3.5.0 Legacy Hold Check")
    descriptor = descriptor.replace("Local update failure guidance, privacy-safe startup checkpoints and explicit recovery.",
                                    "Check for a superseded legacy rollback on verified stock 3.5.0 installations.")
    require("mixins" not in descriptor and "motiquies_retry" not in descriptor, "Helper dependency collision")
    built[meta] = descriptor.encode()
    built[core_name(OLD)] = prior["verification/" + OLD + ".tsv"]
    built[manifest_name(OLD)] = receipt(paths, OLD, {})
    license_file = "META-INF/LICENSE-Motiquies-Retry.txt"
    built[license_file] = prior[license_file]
    return pack_jar(dict(sorted(built.items())))
