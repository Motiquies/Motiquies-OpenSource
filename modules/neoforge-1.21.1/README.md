# modules/neoforge-1.21.1/

面向 Minecraft 1.21.1 / NeoForge 21.1.248 的组件源码。本目录同时包含**现行规范
模块**和早期按 `--main` 分支名保存的快照；对应关系和角色以
[registry/components.json](../../registry/components.json) 为准。

## 主要分组

- **客户端/双端功能组件**：`cart-replant/`、`frame-meter/`、`frame-pacing/`、
  `mobile-lite/`、`motiquies-wilderness/`、`synaxis-panel-owner/`、
  `synaxis-survival-wiring/`、`patchouli-flagged-icons--main/`、
  `patchouli-jei-keys--main/`、`rc3-historical-compat/`、
  `deferred-content-protection--main/`、`waypoint-fire-equivalence--main/`、
  `create-carriage-orientation-guard--main/`、`create-chute-unload-guard--main/`、
  `cctweaked-startup-shutdown-guard--main/`、`heightmap-384-to-544-compat--main/`、
  `kaleidoscope-cookery-scarecrow-compat--main/`、`kaleidoscope-nether-backport--main/`。
- **资源/工具型组件**：`immersive-paintings-original-colors/`（补丁配方）、
  `migration-resource-error-overlay--main/`（PowerShell 构建）、
  `mishanguc-pale-oak-equivalence--main/`、`worldedit-direction-property-fix--main/`、
  `zstdnet-frame-compat--codex_initial-release/`、`railways-atlas-compat/`、
  `potted-farms-1.21.1-equivalence--main/`。
- **完整/部分上游源码快照**：`immersivepaintings--1.21.1-neoforge/`（社区移植的
  Immersive Paintings 0.7.15 源码，GPL 边界另见目录内许可）、
  `tom-storage-performance-runtime-source/`（Tom Storage 运行 Java 源码，不含资源）。
- **`motiquies-wilderness` 生成工具**：`tools/generate_beds.py`、`generate_building.py`、
  `generate_camps.py`、`generate_nature.py`、`verify_building.py`，用于生成/核对
  26.3 玩法回移的建筑与自然资源；生成物与 JAR 位于仓库外。

## 通用约定

- 绝大多数构建脚本接受扁平 SDK 目录、JDK 21 路径和仓库外输出目录；产物类/整包
  摘要记录在各自的 `dependencies.lock.json` 或 `artifact.lock.json`。
- 与发布件逐字节对照的 Java 源请勿插行（行号会影响调试行号表）；说明见
  [项目结构](../../docs/PROJECT-STRUCTURE.md)。
- 上游快照保留原许可和原始文件，不与根目录许可混同；修改上游代码前先读对应
  `README.md`、`NOTICE*` 和锁文件。

返回[modules 索引](../README.md)。
