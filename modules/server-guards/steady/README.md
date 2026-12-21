# motiquies_steady 0.3.4

Server-only NeoForge 21.1.248 / Minecraft 1.21.1 compatibility module shipped by
Motiquies 3.4.1 as `motiquies_steady-0.3.4.jar`
(SHA-256 `a1cac9405574b92530524c3bf8af0fc5fe428c2afe000a810796099ddefb8da4`, 9569 bytes).
It observes Sable sub-level physics after each 40 Hz step and stabilizes wheel-mount
rebound through a single Mixin on Create Offroad 1.2.1's `WheelMountBlockEntity`.

## Source and licensing

`Steady.java`, `Scope.java`, `Rebound.java` and `mix/Wheel.java`
(package `moe.motiquies.steady` / `moe.motiquies.steady.mix`) are first-party
Motiquies work. This source export is licensed under the included [MIT license](LICENSE);
the original historical JAR metadata in `src/main/resources/META-INF/neoforge.mods.toml`
is preserved verbatim (`license="All Rights Reserved"`) so an exact rebuild stays
byte-identical. Sable (RyanHCode), Create Simulated, Create Offroad, Minecraft,
NeoForge, JOML, Sponge Mixin and MixinExtras are external dependencies with their
own licenses and are not redistributed in this repository.

## Rebuild

Provide JDK 21, an external SDK directory with the NeoForge 21.1.248 client/universal
jars, Minecraft 1.21.1 mapped client, JOML, Sable 1.2.2.1, Sponge Mixin and
MixinExtras jars, plus an external mods directory holding the locked Create Simulated
1.2.1 compile JAR (SHA-256 `4c614f44a2357ee51778d134825d8d6daf401daecadad36fe993a9fbe75716c4`)
and Create Offroad 1.2.1 runtime JAR (SHA-256
`4a9bae2b94bd006c13be8536f0769f9d61e16195b70f728a10c6d8818f9114dc`). See
[`dependencies.lock.json`](dependencies.lock.json).

```sh
python -B build.py --sdk-root <external-sdk> --mods-dir <external-mods> --java-home <jdk21> --output <new-external-directory>
```

The build compiles with JDK 21, packages fixed entry order, ZIP timestamps and
compression level 6, checks every pinned dependency SHA-256 and verifies the
output JAR equals the published SHA-256 above. Output stays outside the repository.

## Verification scope

The archived 3.4.1 server JAR matches the target SHA-256 and its four compiled
classes were reproduced byte-for-byte from this source with JDK 21.0.10+7.
Behavioral gameplay acceptance belongs to the historical release QA and is not
re-run by this source build.
