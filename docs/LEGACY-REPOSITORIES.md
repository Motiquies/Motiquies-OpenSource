# 仓库总览与归档说明

本文档记录 Motiquies 组织下与服务器相关的全部仓库：哪些继续独立维护、哪些已并入
[Motiquies-OpenSource](../README.md) 并归档，以及原 `migration-collab-repo` 和
Simulated/Aeronautics 历史快照的位置。机器可读版本见
[registry/legacy-repositories.json](../registry/legacy-repositories.json)。

所有旧仓库都已从个人账号转入 [Motiquies](https://github.com/Motiquies) 组织。
**归档只停止代码修改，不删除仓库**：历史提交、Issue/PR 记录、Release 附件和旧下载链接都保留。
GitHub 仍会把原 `YU322142/<repo>` 链接重定向到新位置；新文档应优先使用 `Motiquies/<repo>`。

## 继续独立维护的仓库

这些仓库不属于 `Motiquies-OpenSource` 单仓，继续作为独立项目维护，根目录 `LICENSE`
与各自 README 为准。下表同时列出它们与公开单仓相关模块或文档的关系。

| 仓库 | 定位 | Motiquies 相关入口或说明 |
| --- | --- | --- |
| [Motiquies-OpenSource](https://github.com/Motiquies/Motiquies-OpenSource) | 公开源码单仓 | 本仓库；组件、重建引擎、锁文件与文档，[文档中心](README.md) |
| [Motiquies-web](https://github.com/Motiquies/Motiquies-web) | 官网 | <https://motiquies.yuchan.moe/>，模组目录链接同步指向本组织公开源码 |
| [Motiquies-Sign-System](https://github.com/Motiquies/Motiquies-Sign-System) | 轨道交通标识编辑器 | <https://sign.motiquies.yuchan.moe/> |
| [Motiquies-Customizations](https://github.com/Motiquies/Motiquies-Customizations) | 闭源维护总仓 | 私有；保存闭源完整快照、许可和内部来源记录 |
| [release-assets](https://github.com/Motiquies/release-assets) | 组织发布资产镜像 | 锁定 PNG 与完整迁移快照，见[迁移整合说明](MIGRATION-REPO-INTEGRATION.md) |
| [MineAstr](https://github.com/Motiquies/MineAstr) | 独立维护的 AstrBot/QQ/Discord 聊天桥接模组 | 3.4.1 客户端使用其 `minecraft-neoforge-1.21.1` 分支，见[复现缺口](REPRODUCTION-GAPS.md)与 `rebuild/from-upstream/inputs.json` |
| [Toms-Storage](https://github.com/Motiquies/Toms-Storage) | 独立维护的 Tom's Simple Storage 稳定版分支 | 性能/稳定性兼容源码见 [modules/server-mods/tom-storage-performance](../modules/server-mods/tom-storage-performance/README.md) 与 `modules/neoforge-1.21.1/tom-storage-performance-runtime-source/`；原上游为 tom5454/Toms-Storage |
| [ImmersivePaintings](https://github.com/Motiquies/ImmersivePaintings) | 独立维护的 Immersive Paintings 分支 | 原色上传、翻译键与 NeoForge 适配见 [modules/rc3/painting-key](../modules/rc3/painting-key/README.md) 与 `modules/neoforge-1.21.1/immersivepaintings--1.21.1-neoforge/`；保留上游 GPL 与素材条款 |
| [Chest-Colorizer-NeoForge](https://github.com/Motiquies/Chest-Colorizer-NeoForge) | 独立维护的 Chest Colorizer NeoForge 等价移植 | 历史记录见 [archive/migration-baseline/docs/CHEST-COLORIZER-LATEST.md](../archive/migration-baseline/docs/CHEST-COLORIZER-LATEST.md) |
| [Create-Dynamic-Blocking](https://github.com/Motiquies/Create-Dynamic-Blocking) | 独立维护的 Create 动态阻挡兼容项目 | 3.4.1 配置使用 `overrides/config/create_dynamic_blocking.json` |
| [XiyusLogin-Auto-Session-OTA](https://github.com/Motiquies/XiyusLogin-Auto-Session-OTA) | 独立维护的 Xiyu's Login 自动会话/OTA 兼容项目 | 公开重建与分端构建登记见 `registry/release-3.4.1-mod-source-index.csv` 与 `registry/release-3.4.1-split-builds.json` |
| [zstdnet-frame-compat](https://github.com/Motiquies/zstdnet-frame-compat) | 独立维护的 ZstdNet 帧兼容源码工具 | 生产修订与历史快照见 [modules/server-overlays/zstdnet-production-frame-fix](../modules/server-overlays/zstdnet-production-frame-fix/README.md) 与 `modules/neoforge-1.21.1/zstdnet-frame-compat--codex_initial-release/` |
| [nbt-inventory-splice](https://github.com/Motiquies/nbt-inventory-splice) | 独立维护的离线 NBT 背包提取/写回工具 | 服务器运维工具，不参与整合包构建；输出为副本 |
| [astrbot-disk-sentinel](https://github.com/Motiquies/astrbot-disk-sentinel) | 独立维护的磁盘阈值告警工具 | 通过 AstrBot HTTP API 通知；不参与整合包构建 |

## 已归档的组件仓库

以下仓库的文本源码已导出或并入 `Motiquies-OpenSource`，原仓库已归档。历史 Release 附件
（含早期构建的 JAR 下载）仍可从原仓库 Release 页面获得。对应模块的 README 说明构建方法、
外部输入和许可。

| 归档仓库 | 规范公开位置 |
| --- | --- |
| `CCTweaked-Startup-Shutdown-Guard` | [modules/server-guards/cctweaked-startup-shutdown-guard](../modules/server-guards/cctweaked-startup-shutdown-guard/README.md) |
| `Create-Carriage-Orientation-Guard` | [modules/server-guards/create-carriage-orientation-guard](../modules/server-guards/create-carriage-orientation-guard/README.md) |
| `Create-Chute-Unload-Guard` | [modules/server-guards/create-chute-unload-guard](../modules/server-guards/create-chute-unload-guard/README.md) |
| `Create-SavedData-Probe` | [modules/legacy/create-saveddata-probe](../modules/legacy/create-saveddata-probe/README.md) |
| `Deferred-Content-Protection` | [modules/server-guards/deferred-content-protection](../modules/server-guards/deferred-content-protection/README.md) |
| `Hardcore-Revival-Death-Message-Fix` | [modules/legacy/hardcore-revival-death-message-fix](../modules/legacy/hardcore-revival-death-message-fix/README.md) |
| `Heightmap-384-to-544-Compat` | [modules/server-guards/heightmap-384-to-544-compat](../modules/server-guards/heightmap-384-to-544-compat/README.md) |
| `Kaleidoscope-Cookery-Scarecrow-Compat` | [modules/server-guards/kaleidoscope-cookery-scarecrow-compat](../modules/server-guards/kaleidoscope-cookery-scarecrow-compat/README.md) |
| `Kaleidoscope-Nether-Backport` | [modules/neoforge-1.21.1/kaleidoscope-nether-backport--main](../modules/neoforge-1.21.1/kaleidoscope-nether-backport--main/README.md) |
| `Migration-Resource-Error-Overlay` | [modules/neoforge-1.21.1/migration-resource-error-overlay--main](../modules/neoforge-1.21.1/migration-resource-error-overlay--main/README.md) |
| `MishangUC-Pale-Oak-Equivalence` | [modules/neoforge-1.21.1/mishanguc-pale-oak-equivalence--main](../modules/neoforge-1.21.1/mishanguc-pale-oak-equivalence--main/README.md) |
| `POI-Migration-Diagnostic` | [modules/legacy/poi-migration-diagnostic](../modules/legacy/poi-migration-diagnostic/README.md) |
| `Potted-Farms-1.21.1-Equivalence` | [modules/neoforge-1.21.1/potted-farms-1.21.1-equivalence--main](../modules/neoforge-1.21.1/potted-farms-1.21.1-equivalence--main/README.md) |
| `Recipe-Set-Diagnostic` | [modules/legacy/recipe-set-diagnostic](../modules/legacy/recipe-set-diagnostic/README.md) |
| `TLM-Patchouli-Spawn-Box-Balance` | [modules/neoforge-1.21.1/tlm-patchouli-spawn-box-balance--main](../modules/neoforge-1.21.1/tlm-patchouli-spawn-box-balance--main/README.md) |
| `Waypoint-Fire-Equivalence` | [modules/server-guards/waypoint-fire-equivalence](../modules/server-guards/waypoint-fire-equivalence/README.md) |
| `WorldEdit-Direction-Property-Fix` | [modules/neoforge-1.21.1/worldedit-direction-property-fix--main](../modules/neoforge-1.21.1/worldedit-direction-property-fix--main/README.md) |
| `Yuushya-2.3.0-Patchouli-Safety` | [modules/neoforge-1.21.1/yuushya-2.3.0-patchouli-safety--main](../modules/neoforge-1.21.1/yuushya-2.3.0-patchouli-safety--main/README.md) |

## 已归档的历史仓库

### 迁移协作总仓

- `migration-collab-repo`：固定提交 `354bf6af8d186d7b154c8423cbafa3e9a28a7349`。
  公开文本子集在 [archive/migration-baseline](../archive/migration-baseline/README.md)，
  完整快照在 `release-assets` 的 `migration-354bf6af` Release；整合范围和方案 B 查找方法见
  [迁移协作仓库整合说明](MIGRATION-REPO-INTEGRATION.md)。

### MCSync

- `MCSync`：已归档。新的无缝更新方案已取代它，不再作为服务器更新链路的一部分。
  历史源码与 Release 保留在原仓库，使用说明以本仓库的
  [3.4.1 升级文档](RELEASE-3.4.1.md)和官网下载页为准。

### 历史 Fabric 1.21.11 适配仓库

这些仓库是早期 Minecraft 1.21.11 / Fabric 阶段的非官方适配，不属于当前 NeoForge 1.21.1
客户端或服务端构建；归档以保留历史和 Release。部分资源转换工具仍在
`modules/server-overlays/` 独立维护。

- `CreateDragonsPlus`：Create: Dragons Plus 的 Fabric 1.21.11 适配。
- `CreateEnchantmentIndustry`：Create: Enchantment Industry 2.4.2 的 Fabric 1.21.11 适配。
- `KaleidoscopeTavern-Refabricated`：Kaleidoscope Tavern 的 Fabric 适配源码。

### Simulated/Aeronautics 与 Sable 历史快照

以下仓库是未完成的 Simulated/Aeronautics Fabric 1.21.11 移植阶段的私有快照；其中可能包含
仅限内部参考的第三方素材（ARR），不作为公开源码分发。当前服务器端 Sable/Create 相关兼容
以公开单仓的 `modules/server-guards/`、`modules/rc3/` 和 `modules/rc4/` 为准。

- `Simulated-Aeronautics-private-functional`
- `Simulated-Project`
- `sable`
- `sable-companion`
- `Veil`
- `Create-Fly`

## 查找旧内容

1. 先按上表进入 `Motiquies-OpenSource` 对应模块；组件 README 说明外部输入、构建方式和许可。
2. 需要旧版 JAR 下载时，访问对应归档仓库的 Releases（旧 `YU322142/<repo>` 链接会重定向）。
3. 需要迁移阶段的完整配置、`pack/`、`upstream-reference/` 或其他端口时，按
   [迁移协作仓库整合说明](MIGRATION-REPO-INTEGRATION.md)使用 `migration-354bf6af` Release ZIP、
   归档仓库固定提交，或闭源仓库 `Motiquies-Customizations` 的完整快照。
4. 修改任何归档仓库前，先在 `Motiquies-OpenSource` 建立对应改动；归档仓库只作为历史记录。
