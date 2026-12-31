# 文档中心

这里汇总项目的背景、版本状态、构建方式与各目录入口。第一次阅读建议先看
[项目结构](PROJECT-STRUCTURE.md)。当前客户端从 [3.5.1 说明](RELEASE-3.5.1.md)开始。
[3.4.3 双端重建入口](../rebuild/stable-3.4.3/README.md)保留当时的客户端、服务端与外部依赖记录。

## 文档导航

| 文档 | 内容 |
| --- | --- |
| [3.5.1 客户端](RELEASE-3.5.1.md) | 构建版本锁、两种安装包、更新器、兼容组件、MineAstr、验证范围 |
| [项目结构](PROJECT-STRUCTURE.md) | 目录地图、3.4.1 数据流、模块分类、锁文件作用、注释约定与修改流程 |
| [迁移协作仓库整合说明](MIGRATION-REPO-INTEGRATION.md) | 原 migration-collab-repo 整合位置、锁定 PNG 资产、历史配置查找与构建用法 |
| [仓库总览与归档说明](LEGACY-REPOSITORIES.md) | 继续独立维护的仓库、归档仓库与公开源码位置、历史 Release 和旧内容查找 |
| [全部定制复现标准](COMPLETE-REPRODUCTION.md) | 各项修复与工具的验收闭环、权利边界和数据保护要求 |
| [复现缺口清单](REPRODUCTION-GAPS.md) | 当前未关闭的源码、输入、授权和运行态缺口 |
| [3.4.3 构建与验收](RELEASE-3.4.3.md) | 3.4.3 版本构成、Gamma Zone 1.2.0、更新链与上线回执 |
| [3.4.3 来源核对](RELEASE-3.4.3-SOURCES.md) | 3.4.3 Gamma Zone 1.2.0、许可证、菜单来源与隔离验收 |
| [3.4.3 服务端部署](RELEASE-3.4.3-SERVER.md) | 3.4.3 生产备份、部署、健康检查和回滚记录 |
| [3.4.2 构建与验收](RELEASE-3.4.2.md) | 3.4.2 版本构成、打包入口、升级说明与上线回执 |
| [3.4.2 来源核对](RELEASE-3.4.2-SOURCES.md) | 3.4.2 新增/更新模组、许可证、默认配置与更新链来源 |
| [3.4.2 服务端部署](RELEASE-3.4.2-SERVER.md) | 3.4.2 生产备份、部署、健康检查和回滚记录 |
| [3.4.1 构建与验收](RELEASE-3.4.1.md) | 3.4.1 版本构成、打包入口、升级说明、上线回执和容量基线 |
| [3.4.1 来源核对](RELEASE-3.4.1-SOURCES.md) | 3.4.1 双端逐文件来源、缺口闭合和公开套件实测记录 |
| [服务端容量基线](SERVER-HARDWARE-3.4.1.md) | 3.4.1 上线前后 CPU、内存和 MSPT 实测对照 |
| [SDK 冷复现记录](SDK-COLD-REPRODUCTION-20261117.md) | 两台全新 Windows 上的 SDK 生成器实际复现说明 |
| [上游归属与许可边界](UPSTREAM-MECHANOMANIA.md) | Mechanomania 上游、自带修改与 Motiquies 补丁的追溯范围 |
| [署名与来源政策](AUTHORSHIP-POLICY.md) | 组件署名、许可和第三方素材的处理规则 |

目录级说明：

- [组件索引](../modules/README.md) · [组件登记](../registry/components.json)
- [重建引擎总览](../rebuild/README.md) · [from-upstream 模块地图](../rebuild/from-upstream/MODULES.md) · [3.4.1 双端重建步骤](../rebuild/stable-3.4.1/README.md) · [历史 RC3 重建](../rebuild/rc3/README.md)
- [工具脚本](../tools/README.md) · [发布工具](../tools/releases/README.md) · [清单与来源登记](../registry/README.md) · [归档材料](../archive/README.md) · [公开测试](../tests/README.md)

## 项目概览

Motiquies 的定制修复、兼容层、数据迁移和构建工具。目标是让服务器的全部定制修改可以从公开源码和明确的上游依赖复现，并遵守每个组件的许可证。

服务器的大量内容来自 **[Mechanomania（MoePus）](https://www.curseforge.com/minecraft/modpacks/mechanomania)**。上游整合包、自带修改和 Motiquies 新增补丁分别追溯，不能因文件位于服务器或本仓库就认定为 Motiquies 原创。[上游归属与许可边界](UPSTREAM-MECHANOMANIA.md)记录当前复核范围。

相关入口：

- [3.4.0-RC3 与 RC2 的区别、19 个新增公开组件及复编记录](../modules/rc3/)
- 官网：<https://motiquies.yuchan.moe/>
- 安装与更新：<https://motiquies.yuchan.moe/server-download.html>
- 网站源码：<https://github.com/Motiquies/Motiquies-web>
- [组件登记](../registry/components.json)
- [仓库总览与归档说明](LEGACY-REPOSITORIES.md)
- [Motiquies Krypton Android](../modules/krypton-android/)：Zalith 渲染器插件的补丁、依赖锁和构建指引；签名 APK 在[渲染器发布页](https://github.com/Motiquies/Motiquies-OpenSource/releases/tag/krypton-android-v1.0.0)提供。

## 版本与重建入口

- **3.4.3 当前版本**：按[3.4.3 双端重建入口](../rebuild/stable-3.4.3/README.md)在 3.4.2 正式双包基础上更新 Gamma Zone 至 1.2.0、重编菜单并生成更新载体；发布记录见[3.4.3 构建与验收](RELEASE-3.4.3.md)。
- **3.4.1 基线重建**：按[3.4.1 双端重建入口](../rebuild/stable-3.4.1/README.md)准备外部输入并重建客户端/服务端；发布记录见[3.4.1 构建与验收](RELEASE-3.4.1.md)。
- **从 Mechanomania 原包重建 RC3**：[rebuild/from-upstream](../rebuild/from-upstream/)不需要旧版 Motiquies，目前可生成部分文件，文档列出了实际验证结果与尚缺内容。
- **已有 RC2 时重建 RC3 标准包、便携包和服务端升级包**：[rebuild/rc3](../rebuild/rc3/)；电脑实测对照见 [desktop.md](../rebuild/rc3/desktop.md)。
- RC3 的三个发行文件已通过完整 SHA-256 比对，另核对了隔离环境的 258 个模组与 3,746 个玩法文件；完整开服仍有外部依赖与授权缺口。
- RC4 相关源码：经典机械见 [modules/rc4/dnd-legacy-core](../modules/rc4/dnd-legacy-core/)，性能自选实验版与构建方法见 [modules/rc4/performance](../modules/rc4/performance/)。

完整范围与逐项验收条件见[全部定制复现标准](COMPLETE-REPRODUCTION.md)，当前不足见[缺口清单](REPRODUCTION-GAPS.md)。

## 3.4.1 双端完整重建

[3.4.1 双端重建入口](../rebuild/stable-3.4.1/README.md) 提供客户端与服务端完整重建步骤、全部锁定清单和构建脚本入口：

- 客户端目标 `registry/release-3.4.1-client-manifest.json`：**4,870 / 4,870** 逐字节一致；包括文本/默认配置覆盖、3.4.1 客户端覆盖层（22 份归档文本 + 2 张 PNG 与 4 个资源包/光影 ZIP 外部输入）、稳定组件和全部模组文件来源。
- 服务端目标 `registry/release-3.4.1-server-manifest.json`：**3,897 / 3,902** 逐字节一致；余下 5 项为盘点后推进的运行态数据或临时文件，非源码/部署配置缺口。
- `registry/release-3.4.1-mod-source-index.csv` 覆盖全部 331 个模组文件名，330 项可追溯到本仓库可编辑源码、补丁配方或锁定上游原件；`registry/release-3.4.1-gap-closure.csv` 逐项登记 890 项基线缺口的处置。
- 仓库仍不存放第三方 JAR、ZIP、PNG、`.so`、世界、玩家数据或密钥；所有第三方/上游输入由使用者在仓库外按 README 和锁文件提供。Mechanomania KubeJS 文本不重新分发，由 `apply_stable_client_text.py --upstream-cache` 从合法上游包按 SHA-256 读取。
- `rebuild/from-upstream/` 及其 `modules/rc3/` 源模块仍是 3.4.1 重建引擎的一部分，因此保留；已整理并移除不参与 3.4.1 重建的重复模块副本、旧 Tom 移植快照、RC3 审计快照和迁移归档里未引用的配置副本。
- 逐文件说明与辅助模块地图见 [rebuild/from-upstream/MODULES.md](../rebuild/from-upstream/MODULES.md)；服务端 TrueUUID 补丁归档在 `archive/rc4c-handoff/next52/auth.patch`，分端构建摘要见 `registry/release-3.4.1-split-builds.json`。

## 2026-12-22 新增源码模块与仓库归档

- [TLM Patchouli balance-preserving fix](../modules/neoforge-1.21.1/tlm-patchouli-spawn-box-balance--main/README.md)、[Yuushya 2.3.0 Patchouli Safety](../modules/neoforge-1.21.1/yuushya-2.3.0-patchouli-safety--main/README.md) 与 [Hardcore Revival death-message fix](../modules/legacy/hardcore-revival-death-message-fix/README.md)：从原单项目仓库导出到公开单仓，源码、历史和 Release 仍可追溯；仓库去向见[仓库总览与归档说明](LEGACY-REPOSITORIES.md)。

## 2026-12-21 新增源码模块

- [Hydraulic Basin Fix](../modules/server-guards/dnd-basin-fix/) 与 [motiquies_steady](../modules/server-guards/steady/)：3.4.1 服务端发布 JAR 的可编辑源码、依赖锁和构建入口；已用 JDK 21 复编并核对整包 SHA-256 与发布件一致。上游 Create、DnDesires、Create Connected、Sable、Simulated 和 Offroad 的 JAR 不入库，由使用者按锁文件提供。
- [Android Low Memory](../modules/rc4/android-lowmemory/)、[Android DH Native Zstd](../modules/rc4/dh-android-native/) 与 [Sable Android QA](../modules/rc4/sable-android-qa/)：客户端 Android 兼容模块的可编辑 Java/资源源码，由 3.4.1 发布 JAR 反编译恢复并修正到可由 JDK 21 编译；原生 `.so` 库作为外部锁定输入，不入库。
- [JEI List Renderer Texture Fix](../modules/rc3/jei-list-renderer-texture-fix/)：仅包含本项目的模组声明、构建脚本和纹理 SHA-256 锁；三条来自上游模组的 PNG 纹理未入库，由使用者从合法取得的模组文件提供，避免在授权未核实时再分发第三方素材。

**关于反编译恢复的 3 个 Android 模块**（`android-lowmemory`、`dh-android-native`、`sable-android-qa`）：它们反编译的是 Motiquies 自己发布的 QA 包装 JAR（类包名均为 `org.motiquies.*`），不是其他闭源项目的 JAR；仓库不含任何第三方类文件、纹理或原生库。为避免误认，每个模块都附有 `PROVENANCE.md`，并在 `registry/components.json` 标记为“反编译一手 JAR，维护者已复核并保留（A 方案）”。如后续找回原始作者源码，应优先替换反编译重建版本；这些恢复源码不参与 3.4.1 重建（其发布 JAR 从正式客户端包按清单哈希恢复）。

Nostalgia 相关的私有兼容源码仍按授权边界留在库外；所有新增模块各自的许可证、上游署名和未验证范围见模块 README 与 `registry/components.json`。

## 构建与运行

每个模块有自己的 README、许可证、依赖锁与构建入口。原始 Minecraft、NeoForge 和第三方模组由使用者从合法来源获得；本仓库不托管游戏、整合包、第三方 JAR、世界或玩家数据。

通常的独立编译入口：

```text
python modules/<module>/build.py --sdk-root <existing-sdk> --java-home <jdk21> --output <outside-this-repository>
```

具体模块可能还需要固定版本的原始模组或上游源码，必须按该模块 README 提供，不能用同名文件代替锁定的输入。构建脚本应在依赖不匹配时停止。当前 SDK 获取与历史组件覆盖仍有缺口，详见覆盖清单；这里没有承诺一个命令从空电脑重建整服。

## 范围、许可与历史原则

- `modules/`：按组件分开的源码、配置、构建脚本、测试和原许可。
- `modules/server-mods/`：运行源码重现；部分组件仅编译完整代码，素材与完整模组打包另列缺口。
- `modules/legacy/`：历史诊断与迁移工具；其中一些会写 NBT、创建实体或执行其他测试操作，**不是生产默认安装项**。
- `registry/`：公开来源、构建状态与未闭合项，区分当前生产、候选和历史工具。
- `tools/publication_check.py`：逐文件指纹、未审文件、二进制及明显隐私内容检查。
- `modules/rc4/performance` 等实验组件与正式组件分开记录，不因同在仓库内就视为生产默认组件。

许可与归属边界：

- Nostalgia 修改版及其重建配方没有取得作者的分发授权，因此不在此仓库中；这部分仍是完整公开复现目标的授权缺口。
- 其他组件保持自己的 MIT、BSD、GPL 等许可，不能以根目录的说明替代其条款。
- 上游模组 JAR、纹理、原生库、Mechanomania 原文本、世界和玩家数据不在仓库内，由使用者按各组件锁文件和 README 从合法来源提供。

注释与可读性约定：Python 文件顶部保留职责、输入、输出与边界说明，复杂步骤加行内注释；面向读者的说明以中文为主。与发布件逐字节对照的 Java 模块受 `javac` 调试行号表影响，说明写在模块 README 或文件末尾注释中，不在代码前部插行；反编译恢复的 Android 模块不承诺整包字节一致，可正常补注释与排版说明。详见[项目结构](PROJECT-STRUCTURE.md)。

旧仓库只有在源码、全部 Git 引用、发布物和外部链接均经过核对后才归档。原 Release 下载链接、历史和必要回滚资料需要保留。

## 检查与验收

```text
python -B -m unittest discover -s tests -v
python -B tools/publication_check.py
```

CI 的仓库检查不下载游戏、不启动服务器，也不自动部署。测试和检查脚本的范围见 [tests/README.md](../tests/README.md)；逐项验收条件见[全部定制复现标准](COMPLETE-REPRODUCTION.md)。
