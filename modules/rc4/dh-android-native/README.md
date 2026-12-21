# Motiquies Android DH Native Zstd 0.1.3

Client-only Android-native Zstd 1.5.7-6 loader for Distant Horizons 3.2.0-b with 1.21.11 fade/screen-quad shader compatibility gates.

The historical 3.4.1 client artifact is `motiquies-dh-android-native-0.1.3.jar` (SHA-256 `17ff7d7eac7f94546c839cf1478ec83752c53fb498d0f6485a34f6f2c9a675c8`,
560408 bytes). It was shipped in the official 3.4.1 client package.

## Source and licensing

The Java sources under `src/main/java` were recovered by decompiling that
published artifact with IntelliJ IDEA's Fernflower decompiler and adding only the
`(Object)` casts required for `javac` validity; the metadata, mixin descriptors,
licenses, receipts and native-library hash manifests under `src/main/resources`
are the original non-class entries from the same JAR. The embedded zstd-jni-DH, Zstandard, xxhash and divsufsort license texts are kept under `src/main/resources/META-INF/motiquies/dh-native/licenses/`.

This first-party source export is licensed under the included [MIT license](LICENSE);
the historical `META-INF/neoforge.mods.toml` is preserved verbatim so release
identities remain traceable. Distant Horizons, Sponge Mixin, ASM, SLF4J and the zstd-jni-DH native binaries are external dependencies; no third-party binaries are stored in this repository.

> **Decompiled-source provenance**: the Java files here were recovered by decompiling our own first-party Motiquies QA JAR, not a third-party closed-source project; no third-party classes or assets are included. See [`PROVENANCE.md`](PROVENANCE.md). Maintainer provenance review on 2026-12-21 accepted retaining this first-party reconstructed source in the public repository (option A: keep with provenance note); human legal review is still advisable before relicensing it outside this project. If the original source is found it should replace this reconstruction. The 3.4.1 rebuild does not depend on this reconstructed source because the published JAR is recovered from the official client package.

## Build

Provide JDK 21 and an external SDK directory containing NeoForge 21.1.248,
Minecraft 1.21.1 mapped client, Sponge Mixin, ASM and the module-specific
compile inputs. Output stays outside this repository.The two Android `.so` libraries expected by `sha256.properties` are supplied externally via `--native-dir` (x86_64 and arm64-v8a).

```sh
python -B build.py --sdk-root <external-sdk> --java-home <jdk21> --output <new-external-directory> [--extra-jars <external-jars...>] [--native-dir <external-native-dir>]
```

The build compiles all `src/main/java` sources, merges `src/main/resources`, copies
`LICENSE`, verifies native library SHA-256 values against the embedded manifest when
`--native-dir` is used, and writes a deterministic JAR. The recompiled archive is
functionally equivalent to the historical JAR but is not byte-identical because
decompilation does not preserve every compiler debug/constant-pool detail; the
pinned SHA-256 above remains the release reference. The two Android `.so` libraries expected by `sha256.properties` are supplied externally via `--native-dir` (x86_64 and arm64-v8a).

## Verification scope

The recovered sources compile cleanly with JDK 21 against the stated external
dependencies. Client-only Android-native Zstd 1.5.7-6 loader for Distant Horizons 3.2.0-b with 1.21.11 fade/screen-quad shader compatibility gates. Runtime behavior belongs to the historical 3.4.1 QA;
this source export did not launch Minecraft.
