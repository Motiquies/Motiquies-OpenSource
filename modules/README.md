# 组件目录
本目录按组件保存 Motiquies 的源码、补丁、锁定输入和构建脚本。每个组件自己的 `README.md` 说明用途、构建方法、外部输入、验证范围和许可证；根目录 `LICENSE` 不替代组件自己的许可条款。
## 先读这些
- [项目结构与阅读指南](../docs/PROJECT-STRUCTURE.md)
- [AGENTS.md](../AGENTS.md)：公开维护规则
- [registry/components.json](../registry/components.json)：机器可读的组件登记
- [rebuild/stable-3.4.1/README.md](../rebuild/stable-3.4.1/README.md)：3.4.1 双端重建入口
## 目录约定
```text
modules/<category>/<component>/
├─ README.md              组件说明与构建入口
├─ LICENSE                组件许可（与根说明分开）
├─ PROVENANCE.md          来源/反编译/归档补充说明（按需）
├─ dependencies.lock.json 依赖、类指纹与预期产物摘要
├─ build.py / build_*.py  构建入口，输出必须在仓库外
├─ src/                   可编辑源码
├─ resources/             打进 JAR 的文本资源与元数据
└─ tests/ / test_*.py     无游戏环境可运行的自测
```
通用构建命令（具体以组件 README 为准）：

```text
python modules/<category>/<component>/build.py --sdk-root <external-sdk> --java-home <jdk21> --output <outside-repo-dir>
```
## 按类别索引
### RC3 组件源码
| 组件 | 角色 | 许可 | 来源状态 | 构建状态 |
| --- | --- | --- | --- | --- |
| [modules/rc3/android-compat](rc3/android-compat/README.md) | `runtime-source` | MIT | `reviewed-source-export` | `two-clean-class-comparisons` |
| [modules/rc3/fluid-cardboard](rc3/fluid-cardboard/README.md) | `runtime-source` | MIT | `reviewed-source-export` | `two-clean-class-comparisons` |
| [modules/rc3/gd656-online-roster](rc3/gd656-online-roster/README.md) | `runtime-source` | MIT | `reviewed-source-export` | `two-clean-class-comparisons` |
| [modules/rc3/jei-list-renderer-texture-fix](rc3/jei-list-renderer-texture-fix/README.md) | `runtime-source` | MIT for metadata and build script; three upstream PNG textures supplied externally under their own mod terms | `reviewed-source-export` | `deterministic-resource-build` |
| [modules/rc3/jewelry-guide](rc3/jewelry-guide/README.md) | `runtime-source` | MIT | `reviewed-source-export` | `two-clean-class-comparisons` |
| [modules/rc3/lookup-cache](rc3/lookup-cache/README.md) | `runtime-source` | MIT | `reviewed-source-export` | `two-clean-class-comparisons` |
| [modules/rc3/map-facing](rc3/map-facing/README.md) | `runtime-source` | MIT | `reviewed-source-export` | `two-clean-class-comparisons` |
| [modules/rc3/menus](rc3/menus/README.md) | `runtime-source` | MIT AND ISC | `reviewed-source-export` | `two-clean-class-comparisons` |
| [modules/rc3/mobile-lite](rc3/mobile-lite/README.md) | `runtime-source` | MIT | `reviewed-source-export` | `two-clean-class-comparisons` |
| [modules/rc3/motiquies-wilderness](rc3/motiquies-wilderness/README.md) | `runtime-source` | MIT | `reviewed-source-export` | `two-clean-class-comparisons` |
| [modules/rc3/painting-key](rc3/painting-key/README.md) | `runtime-source` | GPL-3.0-only | `reviewed-source-export` | `two-clean-class-comparisons` |
| [modules/rc3/phantom-fluid](rc3/phantom-fluid/README.md) | `runtime-source` | MIT | `reviewed-source-export` | `two-clean-class-comparisons` |
| [modules/rc3/pottery](rc3/pottery/README.md) | `runtime-source` | MIT | `reviewed-source-export` | `two-clean-class-comparisons` |
| [modules/rc3/railways-atlas-compat](rc3/railways-atlas-compat/README.md) | `runtime-source` | MIT | `reviewed-source-export` | `two-clean-class-comparisons` |
| [modules/rc3/synaxis-panel-owner](rc3/synaxis-panel-owner/README.md) | `runtime-source` | MIT | `reviewed-source-export` | `two-clean-class-comparisons` |
| [modules/rc3/synaxis-survival-wiring](rc3/synaxis-survival-wiring/README.md) | `runtime-source` | MIT | `reviewed-source-export` | `two-clean-class-comparisons` |
| [modules/rc3/teleport-guard](rc3/teleport-guard/README.md) | `runtime-source` | MIT | `reviewed-source-export` | `two-clean-class-comparisons` |
| [modules/rc3/updater](rc3/updater/README.md) | `runtime-source` | MIT | `reviewed-source-export` | `two-clean-class-comparisons` |
| [modules/rc3/wilderness-dynamic-jei](rc3/wilderness-dynamic-jei/README.md) | `runtime-source` | MIT | `reviewed-source-export` | `two-clean-class-comparisons` |
| [modules/rc3/wilderness-sable-portal-compat](rc3/wilderness-sable-portal-compat/README.md) | `runtime-source` | MIT | `reviewed-source-export` | `two-clean-class-comparisons` |

### RC4 / Android / 性能与核心源码
| 组件 | 角色 | 许可 | 来源状态 | 构建状态 |
| --- | --- | --- | --- | --- |
| [modules/rc4/android-lowmemory](rc4/android-lowmemory/README.md) | `runtime-source` | MIT for first-party recovered source; historical metadata says Private QA artifact; external dependencies separate | `decompiled-first-party-jar-provenance-reviewed-retained` | `compiles-with-jdk21-against-external-sdk` |
| [modules/rc4/dh-android-native](rc4/dh-android-native/README.md) | `runtime-source` | MIT for first-party recovered Java source; embedded third-party licenses retained; external dependencies separate | `decompiled-first-party-jar-provenance-reviewed-retained` | `compiles-with-jdk21-against-external-sdk` |
| [modules/rc4/dnd-legacy-core](rc4/dnd-legacy-core/README.md) | `candidate-source` | MIT | `reviewed-source-export` | `recompiled-jar-comparison` |
| [modules/rc4/performance](rc4/performance/README.md) | `candidate-source` | MIT | `reviewed-source-export` | `two-clean-jar-comparisons` |
| [modules/rc4/sable-android-qa](rc4/sable-android-qa/README.md) | `candidate-source` | MIT for first-party recovered Java source; historical metadata says Private QA artifact; Sable/Rapier upstream terms separate | `decompiled-first-party-jar-provenance-reviewed-retained` | `compiles-with-jdk21-against-external-sdk` |

### NeoForge 1.21.1 组件（含 `--main` 快照）
| 组件 | 角色 | 许可 | 来源状态 | 构建状态 |
| --- | --- | --- | --- | --- |
| [modules/neoforge-1.21.1/cart-replant](neoforge-1.21.1/cart-replant/README.md) | `mirrored-private-source-module` | Original private compatibility module; third-party dependencies excluded | `private-canonical-source-mirror` | `passed` |
| [modules/neoforge-1.21.1/cctweaked-startup-shutdown-guard--main](neoforge-1.21.1/cctweaked-startup-shutdown-guard--main/README.md) | `mirrored-private-source-module` | no root license file; inspect source declarations before redistribution | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |
| [modules/neoforge-1.21.1/create-carriage-orientation-guard--main](neoforge-1.21.1/create-carriage-orientation-guard--main/README.md) | `mirrored-private-source-module` | no root license file; inspect source declarations before redistribution | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |
| [modules/neoforge-1.21.1/create-chute-unload-guard--main](neoforge-1.21.1/create-chute-unload-guard--main/README.md) | `mirrored-private-source-module` | no root license file; inspect source declarations before redistribution | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |
| [modules/neoforge-1.21.1/deferred-content-protection--main](neoforge-1.21.1/deferred-content-protection--main/README.md) | `mirrored-private-source-module` | no root license file; inspect source declarations before redistribution | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |
| [modules/neoforge-1.21.1/frame-meter](neoforge-1.21.1/frame-meter/README.md) | `mirrored-private-source-module` | Historical mod metadata declares MIT; separate attribution review pending | `private-canonical-source-mirror` | `passed` |
| [modules/neoforge-1.21.1/frame-pacing](neoforge-1.21.1/frame-pacing/README.md) | `mirrored-private-source-module` | Check individual attribution before export | `private-canonical-source-mirror` | `passed` |
| [modules/neoforge-1.21.1/heightmap-384-to-544-compat--main](neoforge-1.21.1/heightmap-384-to-544-compat--main/README.md) | `mirrored-private-source-module` | no root license file; inspect source declarations before redistribution | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |
| [modules/neoforge-1.21.1/immersive-paintings-original-colors](neoforge-1.21.1/immersive-paintings-original-colors/README.md) | `mirrored-private-source-module` | GPL-3.0-only source patch; retain upstream and third-party notices | `private-canonical-source-mirror` | `passed` |
| [modules/neoforge-1.21.1/immersivepaintings--1.21.1-neoforge](neoforge-1.21.1/immersivepaintings--1.21.1-neoforge/README.md) | `mirrored-private-source-module` | original files retained; exact obligations require review | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |
| [modules/neoforge-1.21.1/kaleidoscope-cookery-scarecrow-compat--main](neoforge-1.21.1/kaleidoscope-cookery-scarecrow-compat--main/README.md) | `mirrored-private-source-module` | no root license file; inspect source declarations before redistribution | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |
| [modules/neoforge-1.21.1/kaleidoscope-nether-backport--main](neoforge-1.21.1/kaleidoscope-nether-backport--main/README.md) | `mirrored-private-source-module` | no root license file; inspect source declarations before redistribution | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |
| [modules/neoforge-1.21.1/migration-resource-error-overlay--main](neoforge-1.21.1/migration-resource-error-overlay--main/README.md) | `mirrored-private-source-module` | no root license file; inspect source declarations before redistribution | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |
| [modules/neoforge-1.21.1/mishanguc-pale-oak-equivalence--main](neoforge-1.21.1/mishanguc-pale-oak-equivalence--main/README.md) | `mirrored-private-source-module` | no root license file; inspect source declarations before redistribution | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |
| [modules/neoforge-1.21.1/mobile-lite](neoforge-1.21.1/mobile-lite/README.md) | `mirrored-private-source-module` | MIT for original module; dependencies excluded | `private-canonical-source-mirror` | `rebuilt-java21` |
| [modules/neoforge-1.21.1/motiquies-wilderness](neoforge-1.21.1/motiquies-wilderness/README.md) | `mirrored-private-source-module` | Internal development build; provenance and release rights review pending | `private-canonical-source-mirror` | `passed` |
| [modules/neoforge-1.21.1/patchouli-flagged-icons--main](neoforge-1.21.1/patchouli-flagged-icons--main/README.md) | `mirrored-private-source-module` | MIT first-party compatibility source; upstream JAR/assets excluded | `private-canonical-source-mirror` | `pinned-library-build; exact-mixin-weaving and callback-contract tests passed; game QA pending` |
| [modules/neoforge-1.21.1/patchouli-jei-keys--main](neoforge-1.21.1/patchouli-jei-keys--main/README.md) | `mirrored-private-source-module` | MIT first-party compatibility source; upstream JAR/assets excluded | `private-canonical-source-mirror` | `pinned-library-build; exact-mixin-weaving, original RED, runtime-key contracts and independent rebuild passed; game QA pending` |
| [modules/neoforge-1.21.1/potted-farms-1.21.1-equivalence--main](neoforge-1.21.1/potted-farms-1.21.1-equivalence--main/README.md) | `mirrored-private-source-module` | no root license file; inspect source declarations before redistribution | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |
| [modules/neoforge-1.21.1/railways-atlas-compat](neoforge-1.21.1/railways-atlas-compat/README.md) | `mirrored-private-source-module` | Independent Motiquies compatibility source | `private-canonical-source-mirror` | `passed` |
| [modules/neoforge-1.21.1/rc3-historical-compat](neoforge-1.21.1/rc3-historical-compat/README.md) | `mirrored-private-source-module` | Original restricted metadata retained. Operator host excluded. | `private-canonical-source-mirror` | `rebuilt-java21` |
| [modules/neoforge-1.21.1/synaxis-panel-owner](neoforge-1.21.1/synaxis-panel-owner/README.md) | `mirrored-private-source-module` | Original Motiquies MIT source; upstream SDK external | `private-canonical-source-mirror` | `passed` |
| [modules/neoforge-1.21.1/synaxis-survival-wiring](neoforge-1.21.1/synaxis-survival-wiring/README.md) | `mirrored-private-source-module` | Original Motiquies MIT source; upstream SDK external | `private-canonical-source-mirror` | `passed` |
| [modules/neoforge-1.21.1/tlm-patchouli-spawn-box-balance--main](neoforge-1.21.1/tlm-patchouli-spawn-box-balance--main/README.md) | `mirrored-private-source-module` | no root license file; TLM book entries derived from external TLM JAR and Mechanomania pack text, inspect notices before redistribution | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |
| [modules/neoforge-1.21.1/tom-storage-performance-runtime-source](neoforge-1.21.1/tom-storage-performance-runtime-source/README.md) | `mirrored-private-source-module` | MIT original Tom author and owner-authorized reconstruction; notices and original/new provenance retained | `private-canonical-source-mirror` | `not-rebuilt-in-private-canonical; public snapshot has two complete compile-only builds` |
| [modules/neoforge-1.21.1/waypoint-fire-equivalence--main](neoforge-1.21.1/waypoint-fire-equivalence--main/README.md) | `mirrored-private-source-module` | no root license file; inspect source declarations before redistribution | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |
| [modules/neoforge-1.21.1/wilderness-dynamic-jei](neoforge-1.21.1/wilderness-dynamic-jei/README.md) | `mirrored-private-source-module` | Independent Motiquies compatibility source | `private-canonical-source-mirror` | `passed` |
| [modules/neoforge-1.21.1/wilderness-sable-portal-compat](neoforge-1.21.1/wilderness-sable-portal-compat/README.md) | `mirrored-private-source-module` | Independent Motiquies compatibility source | `private-canonical-source-mirror` | `passed` |
| [modules/neoforge-1.21.1/worldedit-direction-property-fix--main](neoforge-1.21.1/worldedit-direction-property-fix--main/README.md) | `mirrored-private-source-module` | no root license file; inspect source declarations before redistribution | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |
| [modules/neoforge-1.21.1/yuushya-2.3.0-patchouli-safety--main](neoforge-1.21.1/yuushya-2.3.0-patchouli-safety--main/README.md) | `mirrored-private-source-module` | MIT for patch scripts; Yuushya guidebook resources and Patchouli retain upstream terms | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |
| [modules/neoforge-1.21.1/zstdnet-frame-compat--codex_initial-release](neoforge-1.21.1/zstdnet-frame-compat--codex_initial-release/README.md) | `mirrored-private-source-module` | original files retained; exact obligations require review | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |

### 3.3.0 历史与兼容输入
| 组件 | 角色 | 许可 | 来源状态 | 构建状态 |
| --- | --- | --- | --- | --- |
| [modules/3.3.0/client-project-413b1faf](3.3.0/client-project-413b1faf/README.md) | `mirrored-private-source-module` | declared license only; locate full terms before consolidation | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |
| [modules/3.3.0/restaurant-metadata-9a65cefd](3.3.0/restaurant-metadata-9a65cefd/README.md) | `mirrored-private-source-module` | unknown; no license inferred | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |
| [modules/3.3.0/restaurant-workpoint-e41](3.3.0/restaurant-workpoint-e41/README.md) | `mirrored-private-source-module` | All Rights Reserved declared by first-party mod metadata; no MIT license inferred; upstream JARs excluded | `private-canonical-source-mirror` | `SDK-env portable; pinned original RED, real Mixin weave and83 headless selector checks passed; actual game PENDING` |
| [modules/3.3.0/shader-followups-b94f5039](3.3.0/shader-followups-b94f5039/README.md) | `mirrored-private-source-module` | license file present; exact obligations require review | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |
| [modules/3.3.0/tom-jei-b2e78d37](3.3.0/tom-jei-b2e78d37/README.md) | `mirrored-private-source-module` | declared license only; locate full terms before consolidation | `private-canonical-source-mirror` | `pinned-library-build 1.0.3-production; diagnostic sources archived with origins retained; exact artifact contracts passed; game QA pending` |

### 服务端与双端保护组件
| 组件 | 角色 | 许可 | 来源状态 | 构建状态 |
| --- | --- | --- | --- | --- |
| [modules/server-guards/cctweaked-startup-shutdown-guard](server-guards/cctweaked-startup-shutdown-guard/README.md) | `server-customization-source` | MIT; Create attribution retained where applicable | `reviewed-source-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/server-guards/create-carriage-orientation-guard](server-guards/create-carriage-orientation-guard/README.md) | `server-customization-source` | MIT; Create attribution retained where applicable | `reviewed-source-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/server-guards/create-chute-unload-guard](server-guards/create-chute-unload-guard/README.md) | `server-customization-source` | MIT; Create attribution retained where applicable | `reviewed-source-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/server-guards/deferred-content-protection](server-guards/deferred-content-protection/README.md) | `server-customization-source` | MIT; Create attribution retained where applicable | `reviewed-source-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/server-guards/dnd-basin-fix](server-guards/dnd-basin-fix/README.md) | `released-server-source` | MIT for first-party Mixin, build script and KubeJS recipe JSON; upstream dependencies separate | `reviewed-source-export` | `rebuilt-jar-sha256-matches-release` |
| [modules/server-guards/dummy-damage-log-fix](server-guards/dummy-damage-log-fix/README.md) | `released-server-source` | MIT for first-party Mixin and tools; upstream dependencies separate | `reviewed-source-export` | `two-fresh-builds-byte-identical-to-release-with-pinned-toolchain` |
| [modules/server-guards/heightmap-384-to-544-compat](server-guards/heightmap-384-to-544-compat/README.md) | `server-customization-source` | MIT; Create attribution retained where applicable | `reviewed-source-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/server-guards/kaleidoscope-cookery-scarecrow-compat](server-guards/kaleidoscope-cookery-scarecrow-compat/README.md) | `server-customization-source` | MIT; Create attribution retained where applicable | `reviewed-source-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/server-guards/steady](server-guards/steady/README.md) | `released-server-source` | MIT for first-party source export; historical JAR metadata says All Rights Reserved; upstream dependencies separate | `reviewed-source-export` | `rebuilt-jar-sha256-matches-release` |
| [modules/server-guards/waypoint-fire-equivalence](server-guards/waypoint-fire-equivalence/README.md) | `server-customization-source` | MIT; Create attribution retained where applicable | `reviewed-source-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |

### 第三方模组资源/类覆盖
| 组件 | 角色 | 许可 | 来源状态 | 构建状态 |
| --- | --- | --- | --- | --- |
| [modules/server-overlays/backport-cat-serializer](server-overlays/backport-cat-serializer/README.md) | `independent-first-party-tool-source` | MIT applies only to own tooling; upstream ARR versus metadata Unlicense conflict unresolved | `independent-source-only-scope-reviewed` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/server-overlays/create-dragons-plus-server-resources](server-overlays/create-dragons-plus-server-resources/README.md) | `independent-first-party-resource-transform-tool` | MIT own tool only; upstream LGPL/GPL and Create license notices retained | `independent-tool-source-candidate-no-vendor-resource-payload` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/server-overlays/hotbath-registry-fix](server-overlays/hotbath-registry-fix/README.md) | `gpl-source-delta-tool` | GPL-3.0-only; upstream GPL retained | `reviewed-source-delta-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/server-overlays/kaleidoscope-nether-server-resources](server-overlays/kaleidoscope-nether-server-resources/README.md) | `independent-first-party-resource-transform-tool` | MIT own tool only; upstream official MIT declaration retained without inventing missing copyright fields | `independent-tool-source-candidate-no-vendor-resource-payload` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/server-overlays/tracks-block-tag-fix](server-overlays/tracks-block-tag-fix/README.md) | `independent-first-party-resource-transform-tool` | MIT own tool only; upstream MIT code and explicit reserved asset notices retained | `reviewed-two-stage-producer-candidate-no-vendor-payload` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/server-overlays/worldedit-direction](server-overlays/worldedit-direction/README.md) | `gpl-source-overlay` | GPL-3.0-or-later; original combined license and authors retained | `pinned-upstream-source-and-reviewed-historical-delta-candidate` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/server-overlays/yuushya-patchouli-safe](server-overlays/yuushya-patchouli-safe/README.md) | `independent-first-party-resource-transform-tool` | MIT own tool only; upstream code MIT and assets CC-BY-NC-SA-4.0 per preserved author Terms | `independent-tool-source-candidate-no-vendor-resource-payload` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/server-overlays/zstdnet-production-frame-fix](server-overlays/zstdnet-production-frame-fix/README.md) | `independent-first-party-jar-transform-tool` | MIT first-party tool/helper; upstream MIT notice retained; external APIs/native dependencies not relicensed | `reviewed-original-two-java-tool-source-with-parameterized-guarded-builder` | `two-fresh-new-deterministic-archives-byte-identical-with-pinned-tested-toolchain` |

### 运行源码重建组件
| 组件 | 角色 | 许可 | 来源状态 | 构建状态 |
| --- | --- | --- | --- | --- |
| [modules/server-mods/tom-storage-performance](server-mods/tom-storage-performance/README.md) | `reconstructed-runtime-source-compile-only` | MIT original Tom author and owner-authorized reconstruction; notices and original/new provenance retained | `reviewed-source-only-subset-182-runtime-java-and-three-original-pure-regressions` | `two-fresh-complete-290-class-compiles-byte-identical-with-143-locked-external-inputs` |

### 历史诊断工具
| 组件 | 角色 | 许可 | 来源状态 | 构建状态 |
| --- | --- | --- | --- | --- |
| [modules/legacy/create-saveddata-probe](legacy/create-saveddata-probe/README.md) | `legacy-diagnostic-not-default-production` | MIT for first-party source | `reviewed-source-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/legacy/dh-cache-only](legacy/dh-cache-only/README.md) | `historical-overlay-not-the-3.3.0-native-target` | Upstream LGPL/GPL and logo CC-BY-SA notices preserved; first-party producer GPL-3.0 | `reviewed-source-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/legacy/hardcore-revival-death-message-fix](legacy/hardcore-revival-death-message-fix/README.md) | `legacy-diagnostic-not-default-production` | no root license file; inspect source declarations before redistribution | `private-canonical-source-mirror` | `not-rebuilt-in-monorepo` |
| [modules/legacy/poi-migration-diagnostic](legacy/poi-migration-diagnostic/README.md) | `legacy-diagnostic-not-default-production` | MIT for first-party source | `reviewed-source-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/legacy/recipe-set-diagnostic](legacy/recipe-set-diagnostic/README.md) | `legacy-diagnostic-not-default-production` | MIT for first-party source | `reviewed-source-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |

### 根级别独立模块
| 组件 | 角色 | 许可 | 来源状态 | 构建状态 |
| --- | --- | --- | --- | --- |
| [modules/client-data-migration](client-data-migration/README.md) | `candidate-source` | MIT; original upstream dependencies separate | `reviewed-source-export` | `whole-archive-matches-released-component-with-pinned-toolchain` |
| [modules/common-compat](common-compat/README.md) | `candidate-source` | MIT | `reviewed-source-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/dh-iris-pass-compat](dh-iris-pass-compat/README.md) | `candidate-source` | MIT for first-party plugin/tools; upstream dependencies separate | `reviewed-source-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/dnd-zh](dnd-zh/README.md) | `client-localization-source` | MIT | `reviewed-source-export` | `exact-stable-3.4.0-artifact` |
| [modules/krypton-android](krypton-android/README.md) | `android-client-renderer` | MIT for Motiquies and NG-GL4ES; upstream and NDK notices supplied separately | `reviewed-source-patches-and-build-lock` | `fresh-source-build-succeeded-for-both-abis; signed-apk-uses-tested-native-payload` |
| [modules/mapsync-hybrid-server](mapsync-hybrid-server/README.md) | `server-customization-source` | GPL-3.0; upstream QOS MIT notice separately retained | `reviewed-source-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/patchouli-flagged-icons](patchouli-flagged-icons/README.md) | `candidate-source` | MIT | `reviewed-source-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/patchouli-jei-keys](patchouli-jei-keys/README.md) | `candidate-source` | MIT | `reviewed-source-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/restaurant-workpoint](restaurant-workpoint/README.md) | `candidate-source` | BSD-3-Clause; MasterMarisa attribution retained | `reviewed-source-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/tom-jei-isolation](tom-jei-isolation/README.md) | `candidate-source` | MIT | `reviewed-source-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |
| [modules/wand-toms-null-guard](wand-toms-null-guard/README.md) | `candidate-source` | MIT; ThetaDev/Polaris_Light notices retained | `reviewed-source-export` | `two-fresh-builds-byte-identical-with-pinned-tested-toolchain` |

## 许可与外部输入提醒

- 上游模组 JAR、纹理、原生库、Mechanomania 原文本、世界与玩家数据不在仓库内；按组件锁文件和 README 从合法来源提供。
- 对上游模组的修改保留原作者署名和原许可；GPL 组件（如 `mapsync-hybrid-server`、部分画框/WorldEdit/Tracks 相关组件）按其 `LICENSE*` 与 `NOTICE*` 执行。
- 反编译恢复的 Android 模块（`rc4/android-lowmemory`、`rc4/dh-android-native`、`rc4/sable-android-qa`）在各自 `PROVENANCE.md` 记录来源、已知限制与 A 方案保留决定。
- 组件登记中的 `serverReproductionComplete` 仍为 `false`；逐项缺口见 [docs/REPRODUCTION-GAPS.md](../docs/REPRODUCTION-GAPS.md)。
