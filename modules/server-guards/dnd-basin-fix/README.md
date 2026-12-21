# Hydraulic Basin Fix (motiquies-dnd-basin 1.0.0)

Server-side NeoForge 21.1.248 / Minecraft 1.21.1 Mixin compatibility fix for
Create 6.0.10, Create: Dreams & Desires 2.3a-BETA and Create Connected 1.3.3.
It is the source behind `motiquies-dnd-basin-1.0.0.jar` shipped by Motiquies
3.4.1 (SHA-256 `3467130c93e39e0e1dd0e2770e2e5f090ec5491367ddc18fd581179598bee476`,
8297 bytes).

## Behavior

- `BasinCommit` follows the actual return value of Create's basin transaction so
  a press only consumes charge when the recipe really commits.
- `PressCycle` suppresses the pre-commit `processRecipe()` charge on the hydraulic
  press when the basin cannot commit, leaving belt/in-world paths and saved state intact.
- `MatchStone` keeps the stone/cobblestone hydraulic compacting recipe cycle deterministic.
- The same fix generated four server KubeJS shaped-recipe overrides:
  `create_connected` crank wheel / large crank wheel and `dndesires` cog crank /
  large cog crank. They are included under [`kubejs/`](kubejs/).

## Source and licensing

The Mixin Java sources, resource metadata, build script and recipe JSON files in
this directory are first-party Motiquies work under the included [MIT license](LICENSE).
Create (Simibubi/Team Create), Create: Dreams & Desires (LopyLuna), Create Connected,
Minecraft, NeoForge, Sponge Mixin and MixinExtras are external dependencies with
their own licenses and are not redistributed here. The original JAR metadata is kept
verbatim in `src/main/resources/META-INF/neoforge.mods.toml`.

## Rebuild

Provide JDK 21, an external SDK directory containing the NeoForge 21.1.248 client and
universal jars, Minecraft 1.21.1 mapped client, Mixin/MixinExtras and remaining
compile jars, plus an external directory containing the three dependency jars listed
in [`dependencies.lock.json`](dependencies.lock.json) (a filename matching the glob
`*create_connected-1.3.3-mc1.21.1.jar` is accepted).

```sh
python -B build.py --sdk-root <external-sdk> --mods-dir <external-mods> --java-home <jdk21> --output <new-external-directory>
```

The output directory receives the rebuilt JAR, a copy of the MIT license, and the
four KubeJS recipe overrides under `kubejs/`. The build stops if any dependency SHA-256
or the rebuilt JAR SHA-256 differs. The historical JAR is ZIP_STORED with fixed
1980 timestamps, so the output is byte-identical (`3467130c...`).

## Verification scope

The archived 3.4.1 server file matches the pinned SHA-256 above. Gameplay behavior
was qualified on the historical server integration; this source export was verified
by rebuilding the exact JAR bytes.
