"""Compile the pack-owned version/diagnostics layers and accept reviewed local changes."""
import io
import json
import re
import tomllib
import manual
import bootstrap
from pathlib import Path
from zipfile import ZipFile

from inputs import (ADDON, BASE, BOOT, CFG, JADE, LOCK, MENU, MOD, NEXT, PREFIX, RETRY, ROOT, VOICE, once,
                    pack_jar, require, sha, unpack)

MIXINS = "motiquies_menus.mixins.json"
UPDATER = "motiquies-bootstrap/updater.jar"
WORKER = "motiquies-bootstrap/worker.jar"
WORKER_CLASS = "org/motiquies/menus/UpdaterBootstrapMigration.class"
RETRY_MAIN = "org/motiquies/retry/RetryClient.class"
PREFIXES = {"menus": "org.motiquies.menus", "retry": "org.motiquies.retry"}
CORE = "verification/3.5.2.tsv"


def identity(jar):
    with ZipFile(io.BytesIO(jar)) as z:
        text = z.read("META-INF/neoforge.mods.toml").decode().replace("\r", "")
        mods = tomllib.loads(text)["mods"]
        require(len(mods) == 1, "Expected a single mod")
        return mods[0]["modId"], mods[0]["version"]


def core_table(paths):
    code = paths.source("release-351/menus/UpdateConfirmation.java")
    entries = re.findall(r'Map.entry\("([^"]+)",\s*"([^"]+)"\)', code)
    require(len(entries) == len(dict(entries)) == 27, "Unexpected 3.5.1 verification table")
    return dict(entries)


def validate_jade(addon, base_jar):
    """This is a separate MIT-licensed client mod. Keep the upstream Jade JAR byte-identical."""
    lock = LOCK["jadeliquid"]
    require(sha(base_jar) == lock["jade_sha256"], "Unexpected Jade input")
    require(len(addon) == lock["size"] and sha(addon) == lock["sha256"]
            and identity(addon) == ("jadeliquid", "0.1.0-mqs352"),
            "Jade Liquid must match the reviewed build")
    files = unpack(addon)
    require(any("LICENSE" in name.upper() and sha(data.replace(b"\r\n", b"\n")) == lock["license_sha256"]
                for name, data in files.items()), "Missing or modified MIT attribution")
    require(not any(name.lower().endswith((".jar", ".zip", ".dll", ".exe", ".so"))
                    for name in files), "Unexpected nested binary")
    text = files["META-INF/neoforge.mods.toml"].decode().replace("\r", "")
    doc = tomllib.loads(text)
    require(doc["license"] == "MIT" and doc["mods"][0]["displayTest"] == "IGNORE_ALL_VERSION",
            "Jade Liquid metadata")
    require(any(item["modId"] == "jade" and item["versionRange"] == "[15.10.0,)"
                and item["type"] == "required" and item["side"] == "CLIENT"
                for item in doc["dependencies"]["jadeliquid"]), "Jade dependency drift")


def read_inputs(paths, jars, overlays):
    mods, files, fingerprints = {}, {"menus": {}, "retry": {}}, {}
    mixins, resources = [], {}
    if jars:
        require(jars.is_dir(), f"No JAR directory: {jars}")
        for item in sorted(jars.iterdir()):
            if item.suffix == ".sha256":
                continue
            if item.name == Path(ADDON).name:
                require(not item.is_symlink(), "Refusing linked Jade Liquid input")
                mods[ADDON] = item.read_bytes()
                continue
            require(item.is_file() and not item.is_symlink() and
                    re.fullmatch(r"motiquies-[a-zA-Z0-9+_.-]+\.jar", item.name)
                    and ".." not in item.name and item.stat().st_size < 67108864,
                    "Only reviewed Motiquies JARs belong in this folder: " + item.name)
            key = MOD + item.name
            require(key.casefold() != BOOT and key.lower() not in {n.lower() for n in mods},
                    "Use the reviewed bootstrap sources only. Duplicate JARs are not accepted")
            blob = item.read_bytes()
            mod_id, _ = identity(blob)
            require(mod_id.startswith("motiquies_"), f"Only own modules may be included: {key}")
            require(not any(x.lower().endswith((".jar", ".dll", ".exe", ".so", ".zip"))
                            and (key != MENU or x not in (UPDATER, WORKER)) for x in unpack(blob)),
                    "Nested binary is outside the allowed release scope: " + key)
            mods[key] = blob
            fingerprints[key] = sha(blob)
    if ADDON not in mods:
        mods[ADDON] = paths.jadeliquid.read_bytes()
    fingerprints[ADDON] = sha(mods[ADDON])
    default = overlays is None
    for folder in ([ROOT / "overlays"] if default else overlays):
        require(folder.is_dir(), f"Missing source folder {folder}")
        for f in sorted(folder.rglob("*.java")):
            require(not f.is_symlink(), "No source symlinks")
            data = f.read_text("utf-8-sig")
            package = re.search(r"(?m)^package\s+([\w.]+);", data)
            matches = [kind for kind, pkg in PREFIXES.items()
                       if package and (package[1] == pkg or package[1].startswith(pkg + "."))]
            require(len(matches) == 1, "Only menus and retry Java overlays are supported: " + f.name)
            kind = matches[0]
            if default and {"menus": MENU, "retry": RETRY}[kind] in mods:
                continue
            require(f.name not in files[kind], f"Merge both variants of {f.name} before building")
            files[kind][f.name] = data
            fingerprints[kind + "/" + f.name] = sha(data.encode())
        if default and MENU in mods:
            continue
        config = folder / "client-mixins.json"
        for key in ("assets/voicechat/lang/zh_cn.json",):
            item = folder / key
            if not item.exists():
                continue
            data = item.read_bytes()
            obj = json.loads(data)
            require(not item.is_symlink() and key not in resources and len(data) <= 16384 and
                    isinstance(obj, dict) and obj and all(isinstance(k, str) and "voicechat" in k and
                    isinstance(v, str) and v.strip() for k, v in obj.items()),
                    "Unreviewed locale file: " + key)
            resources[key] = (json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()
            fingerprints[key] = sha(resources[key])
        if config.exists():
            names = json.loads(config.read_text("utf-8-sig"))
            require(isinstance(names, list) and all(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*", n)
                                                    for n in names), "Expected a mixin list")
            mixins.extend(names)
    if RETRY not in mods and "AddressLabel.java" not in files["retry"]:
        fallback = (ROOT / "overlays" / "AddressLabel.java").read_text("utf-8-sig")
        files["retry"]["AddressLabel.java"] = fallback
        fingerprints["retry/AddressLabel.java"] = sha(fallback.encode())
    require(len(set(mixins)) == len(mixins), "Duplicate client mixin")
    return mods, files, mixins, fingerprints, resources


def bump_menu(name, code):
    code = code.replace("@UPDATER_SHA256@", LOCK["bootstrap352"])
    if name == "WindowTitle.java":
        if 'return "Motiquies 3.5.1";' in code:
            code = once(code, 'return "Motiquies 3.5.1";', 'return "Motiquies 3.5.2";')
        if '"Motiquies 3.5.1".equals(title)' not in code:
            code = once(code, '"Motiquies 3.5.0".equals(title)',
                        '"Motiquies 3.5.1".equals(title) || "Motiquies 3.5.0".equals(title)')
    elif name in ("ClientControls.java", "PackUpdate.java", "MenuTheme.java", "UpdaterBootstrapMigration.java"):
        code = code.replace(BASE, NEXT)
    if name == "UpdaterBootstrapMigration.java":
        code = once(code, "bootstrap-migration-worker-351.jar", "bootstrap-migration-worker-352.jar")
        # Preserve all supported legacy hashes. Recognize the exact 3.5.1 release as well.
        code = once(code, "    static void schedule(Path gameDirectory) {",
                    "    public static void schedule(Path gameDirectory) {")
        marker = "private static final Set<String> LEGACY = Set.of("
        code = once(code, marker, marker + '"' + LOCK["bootstrap"] + '",\n        ')
    # Keep controls-351.tsv: players who rebound keys after that migration must not be reset.
    if name == "ClientControls.java":
        require('"controls-351.tsv"' in code, "Do not migrate 3.5.1 controls twice")
    return code


def retry_source(source):
    """Extend diagnostics. Do not relax the 3.5.0-only rollback helper exception."""
    original = "        if (!Set.of(BRIDGE,RELEASE,PATCH).contains(target)) return;"
    replacement = """        int expected = switch (target) {
            case BRIDGE -> 13;
            case RELEASE -> 25;
            case PATCH, "3.5.2" -> 27;
            default -> 0;
        };
        if (expected == 0) return;"""
    source = once(source, original, replacement)
    return once(source, "if (checked!=(target.equals(BRIDGE)?13:target.equals(PATCH)?27:25))",
                "if (checked != expected)")


def merge_classes(original, source_base, compiled, own_files):
    for name, payload in compiled.items():
        simple = Path(name).name.split("$")[0].removesuffix(".class") + ".java"
        if simple not in own_files and original.get(name) != source_base.get(name):
            require(payload == original[name], "Would overwrite a custom class. Supply its source: " + name)
        original[name] = payload


def validate_menu(files):
    for stem in ("PackUpdate", "MenuTheme", "UpdateConfirmation", "UpdateScreen",
                 "UpdaterBootstrapMigration", "mixin/WindowTitle"):
        data = files[f"org/motiquies/menus/{stem}.class"]
        require(NEXT.encode() in data and (stem == "mixin/WindowTitle" or BASE.encode() not in data),
                "Version layer incomplete: " + stem)
    require(b"controls-351.tsv" in files["org/motiquies/menus/ClientControls.class"],
            "Control migration history lost")
    migration = files[WORKER_CLASS]
    for checksum in ("bootstrap350", "bootstrap", "bootstrap352"):
        require(LOCK[checksum].encode() in migration, "Missing reviewed bootstrap hash: " + checksum)
    require(sha(files[UPDATER]) == LOCK["bootstrap352"] and
            unpack(files[WORKER]) == {WORKER_CLASS: files[WORKER_CLASS], UPDATER: files[UPDATER]},
            "Bootstrap or worker drift")
    mix = json.loads(files[MIXINS])
    require(len(mix["client"]) == len(set(mix["client"])), "Duplicate mixin")
    for client in mix["client"]:
        expected = (mix["package"] + "." + client).replace(".", "/") + ".class"
        require(expected in files, "Missing client mixin " + client)


def validate_retry(files, core):
    require(NEXT.encode() in files[RETRY_MAIN], "New verification target is missing")
    address = files["org/motiquies/retry/AddressLabel.class"]
    require("直接输入地址".encode() in address and b"Enter Server Address" in address,
            "Missing multiplayer address labels")
    for v, size in (("3.4.5", 13), ("3.5.0", 25), (BASE, 27), (NEXT, 27)):
        entries = [n.split("\t") for n in files["verification/" + v + ".tsv"].decode().splitlines() if n]
        require(len(entries) == len(dict(entries)) == size, "Diagnostic table drift: " + v)
        if v in (BASE, NEXT):
            require(dict(entries) == core, "Mismatch between the 27 menu and recovery checks")


def compile_layers(paths, temp, jars, overlays):
    mods, files, mixins, fingerprints, resources = read_inputs(paths, jars, overlays)
    cp = []
    original = {}
    with ZipFile(paths.standard351) as base:
        for n, checksum in [(MENU, LOCK[Path(MENU).name]), (RETRY, LOCK["recovery"]), (VOICE, LOCK["voice"])]:
            original[n] = base.read(PREFIX + n)
            require(sha(original[n]) == checksum, "Changed 3.5.1 module")
            jar = temp / Path(n).name
            jar.write_bytes(mods.get(n, original[n]))
            cp.append(jar)
        config = base.read(PREFIX + CFG)
        require(sha(config) == LOCK["config351"], "Configuration drift")
        for n, payload in mods.items():
            if n == ADDON:
                require(PREFIX + n not in base.namelist(), "Unexpected existing Jade Liquid")
                validate_jade(payload, base.read(PREFIX + JADE))
                continue
            require(PREFIX + n in base.namelist(), "A new mod needs an explicit compatibility review: " + n)
            require(identity(base.read(PREFIX + n)) == identity(payload), "Mod ID or version changed: " + n)
    mods[BOOT] = bootstrap.build(paths, temp)
    fingerprints[BOOT] = sha(mods[BOOT])
    menu_files = unpack(mods.get(MENU, original[MENU]))
    retry_files = unpack(mods.get(RETRY, original[RETRY]))
    core = core_table(paths)
    source_dir = temp / "staged-src"
    source_dir.mkdir()
    work = {}
    if MENU not in mods or files["menus"] or mixins or resources:
        for name in LOCK["source"]:
            if name.startswith("release-351/menus/"):
                work[Path(name).name] = paths.source(name)
        work.update(files["menus"])
        work = {name: bump_menu(name, text) for name, text in work.items()}
        menu_classes = []
        for name, text in sorted(work.items()):
            path = source_dir / name
            path.write_text(text, "utf8", newline="\n")
            menu_classes.append(path)
        compiled = paths.compile(menu_classes, temp / "menus", cp, sdk=True)
        merge_classes(menu_files, unpack(original[MENU]), compiled, files["menus"])
        menu_files[UPDATER] = mods[BOOT]
        menu_files[WORKER] = pack_jar({WORKER_CLASS: compiled[WORKER_CLASS], UPDATER: menu_files[UPDATER]})
        if mixins:
            cfg = json.loads(menu_files[MIXINS])
            cfg["client"].extend(mixins)
            menu_files[MIXINS] = json.dumps(cfg, ensure_ascii=False).encode()
        menu_files.update(resources)
        mods[MENU] = pack_jar(dict(sorted(menu_files.items())))
    validate_menu(menu_files)
    require(menu_files[UPDATER] == mods[BOOT], "Fresh and embedded bootstrap differ")

    # The new recovery callback references the verified menu's own scheduling entry point.
    approved_menu = temp / "reviewed-menu.jar"
    approved_menu.write_bytes(mods[MENU])
    # Use the shipped recovery artifact as the ABI. Compile only our updated classes and keep its license.
    if RETRY not in mods or files["retry"] or CORE not in retry_files:
        update = paths.source("retry-350/src/org/motiquies/retry/RetryClient.java")
        generated_base = manual.integrate(paths, retry_source(update))
        require(not generated_base.keys() & files["retry"].keys(), "Duplicate recovery implementation")
        sources = {**generated_base, **files["retry"]}
        generated = []
        for name, text in sorted(sources.items()):
            path = source_dir / name
            path.write_text(text, "utf8", newline="\n")
            generated.append(path)
        compiled = paths.compile(generated, temp / "retry", [approved_menu, *cp[1:]], sdk=True)
        merge_classes(retry_files, unpack(original[RETRY]), compiled, files["retry"])
        retry_files[CORE] = "".join(k + "\t" + v + "\n" for k, v in core.items()).encode()
    require(all(("org/motiquies/retry/" + key + ".class") in retry_files
                for key in ("ManualInstall", "ManualReview", "CompatibleBootstrap")), "Incomplete offline review implementation")
    retry_files[manual.manifest_name(NEXT)] = manual.receipt(paths, NEXT, mods, retry_files)
    mods[RETRY] = pack_jar(dict(sorted(retry_files.items())))
    validate_retry(retry_files, core)
    for n in (MENU, RETRY):
        require(identity(mods[n]) == identity(original[n]), "Metadata drift")
    new_config = once(config, b"Motiquies 3.5.1", b"Motiquies 3.5.2")
    return {CFG: new_config, **mods}, {
        "overlays": fingerprints, "client_mixins": mixins, "confirmation_checks": len(core),
        "compiled_sources": {p.name: sha(p.read_bytes()) for p in sorted(source_dir.glob("*.java"))}
    }
