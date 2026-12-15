# Motiquies 3.4.0-RC3 · 组件与复编

[官网更新日志](https://motiquies.yuchan.moe/server-download.html#release-3-4-0-rc3) · [全部模组](https://motiquies.yuchan.moe/server-mods.html#all-mods) · [安装教程](https://motiquies.yuchan.moe/help/launcher-import.html) · [网站源码](https://github.com/YU322142/Motiquies-web) · [复现范围](../../docs/REPRODUCTION-GAPS.md)

[重建发行文件和隔离服模组目录](../../rebuild/rc3/) · [电脑帧时间对比](../../rebuild/rc3/desktop.md)

## 从 RC2 到 RC3

2026-12-14 的客户端内置 JAR 由 298 个增至 300 个。「梦想与欲望」仍从作者渠道取得。新增更新器 1.0.0、安卓轻量组件 0.2.2 和本地版本标记。菜单 0.2.5 升至 0.2.7。沉浸画框仍为 0.7.15，原色上传已有，本次增加 F7 按需翻译。KubeJS 只调整窗口标题，配方和服务端模组组合沿用 RC2。PCL2 便携版更新安装说明和包内的 modpack.zip，另 58 个文件内容相同。

首次从 RC2 升级请安装到新实例，保留旧实例并使用[迁移向导](https://motiquies.yuchan.moe/help/migrator.html)。[迁移组件 0.3.26](../client-data-migration/)通过 26 项测试，重建完整 JAR 的 SHA-256 为 `0a14274c552106f5186cc6a95214553585055bb3530d7736ebef51c272a9dacc`，与 RC3 一致。

**增量更新限制**　[原版确认逻辑](menus/src/org/motiquies/menus/UpdateConfirmation.java)在目标为 RC3、存在待确认事务时仍检查已撤下的标识牌模组，会导致确认失败。完整安装不走该路径。标识制作继续使用[网页](https://sign.motiquies.yuchan.moe/)。[修正候选与测试](menus/next/)改查实际随包提供的安卓兼容预设组件，分别验证发行版和候选行为。候选没有打进已发布的客户端。后续发版需按目标包更新版本和必需组件，实测成功回执与回滚。

## 公开范围

以下按源码公开批次列出，只有上文所列的四个客户端组件发生版本或内容变化。比对基准为 RC3 客户端和兼容的 RC2 服务端测试样本。表中分子是成功重编且字节相同的类数，分母是参考文件中的类总数。每行保留独立许可。菜单的 Lucide 图标保留单独声明。沉浸画框沿用上游 GPL，历史 JAR 的内置源码 ZIP 缺原色改动，详见[源码补正和重建办法](painting-key/)。

| 功能 | 对照样本 | 标识 | 类文件 | 许可 |
|---|---|---|---:|---|
| [签名增量更新](updater/) | RC3 客户端 | `motiquies_updater` | 7/7 | MIT |
| [安卓轻量与流畅模式](mobile-lite/) | RC3 客户端 | `motiquies_mobile_lite` | 10/10 | MIT |
| [主界面、连接与更新确认](menus/) | RC3 客户端 | `motiquies_menus` | 53/53 | MIT AND ISC |
| [沉浸画框原色与按键翻译](painting-key/) | 客户端及服务端 | `immersive_paintings` | 客户端 91/91，服务端 90/90 | GPL-3.0-only |
| [控制学面板归属](synaxis-panel-owner/) | 服务端样本 | `motiquies_synaxis_panel_owner` | 5/5 | MIT |
| [控制线缆、授权与装拆](synaxis-survival-wiring/) | 服务端样本 | `motiquies_synaxis_survival_wiring` | 11/11 | MIT |
| [铁魔法书传送保护](teleport-guard/) | 服务端样本 | `motiquies_teleport_guard` | 2/2 | MIT |
| [珠宝指南交互](jewelry-guide/) | 服务端样本 | `motiquies_jewelry_guide_server` | 1/1 | MIT |
| [26.3 玩法移植](motiquies-wilderness/) | 双端 | `motiquies_wilderness` | 68/68 | MIT |
| [动态配方与 JEI](wilderness-dynamic-jei/) | RC3 客户端 | `motiquies_wilderness_jei` | 5/5 | MIT |
| [传送门与 Sable](wilderness-sable-portal-compat/) | 双端 | `motiquies_sable_portal_compat` | 4/4 | MIT |
| [陶罐图案与合成](pottery/) | 双端 | `motiquies_pottery_compat` | 13/13 | MIT |
| [地图朝向](map-facing/) | 双端 | `motiquies_map_facing` | 2/2 | MIT |
| [旧流体包裹注册](fluid-cardboard/) | 双端 | `moti_fluid_cardboard_compat` | 2/2 | MIT |
| [新旧流体运输](phantom-fluid/) | 双端 | `motiquies_phantom_fluid_compat` | 4/4 | MIT |
| [GD656 战绩页在线名单](gd656-online-roster/) | RC3 客户端 | `motiquies_tab_count` | 5/5 | MIT |
| [Railways 贴图兼容](railways-atlas-compat/) | RC3 客户端 | `motiquies_railways_atlas` | 4/4 | MIT |
| [安卓渲染适配](android-compat/) | RC3 客户端 | `motiquies_android_client_compat` | 9/10 | MIT |
| [Punchy 反射查找缓存](lookup-cache/) | RC3 客户端 | motiquies_punchy_tacz_lookup | 5/5 | MIT |

关联项目包括[标识系统源码](https://github.com/YU322142/Motiquies-Sign-System)、[历史移植项目](https://github.com/YU322142/migration-collab-repo)及[网页说明](https://motiquies.yuchan.moe/server-help.html?article=common-questions#rc3-update)。

另见 [MapSyncer](../mapsync-hybrid-server/)、[汤姆存储](../server-mods/tom-storage-performance/)、[女仆餐厅](../restaurant-workpoint/)、[服务端保护](../server-guards/)、[资源与兼容补丁](../server-overlays/)、[安卓渲染器](../krypton-android/) 与 [MineAstr](https://github.com/YU322142/MineAstr/tree/minecraft-neoforge-1.21.1)。

## 重编 19 个组件

1. 用 Python 3.11 或更新版本和 JDK 21。比对环境使用 Temurin 21.0.10。每个子目录的 `dependencies.lock.json` 记录参考 JAR、输入及各个类的 SHA-256。
2. 在仓库外建立一个平铺的 SDK 目录，只需准备目标模块的 `classpath` 所列文件。游戏与 NeoForge 21.1.248 库来自自己的合法安装，模组取自对应的原始实例。内嵌依赖包括 NeoForge 内的 MixinExtras、Create 内的 Registrate 和 Ponder、Sable 的 companion。画框的单独翻译测试仍以原色版为输入。要复建整个画框，请使用[从上游重建](../../rebuild/from-upstream/)，无需 RC2。
3. 从仓库根目录运行下面的命令。每次选择新的外部输出目录，其他组件把 menus 改为表格链接的目录名。

```sh
python -B tools/rebuild_rc3.py menus --sdk ../sdk --output ../menus-check
```

脚本不联网。先验证依赖，编译后核对所选类的完整集合与内容，并运行模块提供的测试。成功后查看输出目录内的 `comparison.json`。本批次在两个空目录分别比对了 216 个类。复编只产生可核验的类文件。恢复完整安装还需外部依赖、素材、许可与打包流程，生产服世界和账号不在复现范围内。
