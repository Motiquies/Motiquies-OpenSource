# JEI List Renderer Texture Fix 1.0.0

Client-only resource-pack-style NeoForge mod shipped in Motiquies 3.4.1 as
`jei-list-renderer-texture-fix-neoforge-1.21.1-1.0.0.jar`
(SHA-256 `d499ae4ce586c474ffb3edc4010695c6f72aa8b8a93e184c8f85a020094f534e`, 13799 bytes).
It provides three texture aliases used by JEI's list renderer for sprites missing
from a resource reload.

## Source and asset licensing

`src/main/resources/META-INF/neoforge.mods.toml`, `build.py` and
[`dependencies.lock.json`](dependencies.lock.json) are first-party Motiquies work
under the included [MIT license](LICENSE). The mod ships three upstream textures:

| JAR path | Upstream mod | SHA-256 |
| --- | --- | --- |
| `assets/bits_n_bobs/textures/blocks/nixie_board/text_atlas.png` | Bits n Bobs | `eeb56694f52fb9aeee07bcd88d8d21161164ecc29e2a760d9b6d145ce05e3c2b` |
| `assets/create/textures/entity/cardboard_entity.png` | Create | `a830fa140ab5f84d9a5481eaa54aa550bf7ec532ed9038575e95f5c1cc033772` |
| `assets/untitledduckmod/textures/entity/greylag_goose.png` | Untitled Duck Mod | `94871aabf8f520bb33f2093ff5253dd0e3c6c3e5146fb94c0b94b2c11fd1f155` |

The texture bytes are intentionally **not committed** here because their upstream
mod asset licenses have not been individually cleared for redistribution. Supply
them from your own legally obtained copies of the upstream mods; the build verifies
the exact SHA-256 before packaging.

## Build

```sh
python -B build.py --texture-dir <external-texture-root> --output <new-external-directory>
```

`<external-texture-root>` must contain the three PNG files at the same relative
paths shown above. The output directory receives the JAR and a copy of the MIT
license. The deterministic archive is functionally equivalent to the published JAR,
but the historical Windows ZIP includes extra metadata and directory entries, so
the archive SHA-256 can differ; the published artifact hash is recorded in
[`dependencies.lock.json`](dependencies.lock.json).

## Verification scope

The source build was checked with local copies of the three textures; the
historical runtime behavior belongs to the 3.4.1 client QA and was not re-run here.
