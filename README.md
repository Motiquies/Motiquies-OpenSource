# Motiquies Open Source

[3.4.1 双端完整重建入口](rebuild/stable-3.4.1/) · [从上游重建 RC3](rebuild/from-upstream/) · [逐项核对复建缺口](docs/REPRODUCTION-GAPS.md) · [RC4 经典机械源码](modules/rc4/dnd-legacy-core/) · [RC4 性能自选实验版与构建方法](modules/rc4/performance/)

Motiquies 的定制修复、兼容层、数据迁移和构建工具。目标是让服务器的全部定制修改可以从公开源码和明确的上游依赖复现，并遵守每个组件的许可证。

服务器的大量内容来自 **[Mechanomania（MoePus）](https://www.curseforge.com/minecraft/modpacks/mechanomania)**。上游整合包、自带修改和 Motiquies 新增补丁分别追溯，不能因文件位于服务器或本仓库就认定为 Motiquies 原创。[上游归属与许可边界](docs/UPSTREAM-MECHANOMANIA.md)记录当前复核范围。

**[3.4.0-RC3 与 RC2 的区别、19 个新增公开组件及复编记录](modules/rc3/)**　[官网](https://motiquies.yuchan.moe/) · [安装与更新](https://motiquies.yuchan.moe/server-download.html) · [网站源码](https://github.com/YU322142/Motiquies-web) · [组件登记](registry/components.json)

**[从 Mechanomania 原包开始重建，不需要旧版 Motiquies](rebuild/from-upstream/)**　目前可生成部分文件，文档列出了实际验证结果与尚缺内容。

**[已有 RC2 时重建 RC3 标准包、便携包和服务端升级包](rebuild/rc3/)**　[电脑实测对照](rebuild/rc3/desktop.md)

三个发行文件已通过完整 SHA-256 比对。另核对了隔离环境的 258 个模组与 3,746 个玩法文件。完整开服仍有外部依赖与授权缺口。

完整范围与逐项验收条件见[全部定制复现标准](docs/COMPLETE-REPRODUCTION.md)，当前不足见[缺口清单](docs/REPRODUCTION-GAPS.md)。

[Motiquies Krypton Android](modules/krypton-android/) 提供 Zalith 渲染器插件的补丁、依赖锁和构建指引。签名 APK 在 [渲染器发布页](https://github.com/YU322142/Motiquies-OpenSource/releases/tag/krypton-android-v1.0.0) 提供。

## 2026-12-21 新增源码模块

- [Hydraulic Basin Fix](modules/server-guards/dnd-basin-fix/) 与 [motiquies_steady](modules/server-guards/steady/)：3.4.1 服务端发布 JAR 的可编辑源码、依赖锁和构建入口；已用 JDK 21 复编并核对整包 SHA-256 与发布件一致。上游 Create、DnDesires、Create Connected、Sable、Simulated 和 Offroad 的 JAR 不入库，由使用者按锁文件提供。
- [Android Low Memory](modules/rc4/android-lowmemory/)、[Android DH Native Zstd](modules/rc4/dh-android-native/) 与 [Sable Android QA](modules/rc4/sable-android-qa/)：客户端 Android 兼容模块的可编辑 Java/资源源码，由 3.4.1 发布 JAR 反编译恢复并修正到可由 JDK 21 编译；原生 `.so` 库作为外部锁定输入，不入库。
- [JEI List Renderer Texture Fix](modules/rc3/jei-list-renderer-texture-fix/)：仅包含本项目的模组声明、构建脚本和纹理 SHA-256 锁；三条来自上游模组的 PNG 纹理未入库，由使用者从合法取得的模组文件提供，避免在授权未核实时再分发第三方素材。

**关于反编译恢复的 3 个 Android 模块**（`android-lowmemory`、`dh-android-native`、`sable-android-qa`）：它们反编译的是 Motiquies 自己发布的 QA 包装 JAR（类包名均为 `org.motiquies.*`），不是其他闭源项目的 JAR；仓库不含任何第三方类文件、纹理或原生库。为避免误认，每个模块都附有 `PROVENANCE.md`，并在 `registry/components.json` 标记为“反编译一手 JAR，维护者已复核并保留（A 方案）”。如后续找回原始作者源码，应优先替换反编译重建版本；这些恢复源码不参与 3.4.1 重建（其发布 JAR 从正式客户端包按清单哈希恢复）。

Nostalgia 相关的私有兼容源码仍按授权边界留在库外；所有新增模块各自的许可证、上游署名和未验证范围见模块 README 与 `registry/components.json`。

## 3.4.1 双端完整重建

[3.4.1 双端重建入口](rebuild/stable-3.4.1/) 提供客户端与服务端完整重建步骤、全部锁定清单和构建脚本入口：

- 客户端目标 `registry/release-3.4.1-client-manifest.json`：**4,870 / 4,870** 逐字节一致；包括文本/默认配置覆盖、3.4.1 客户端覆盖层（22 份归档文本 + 2 张 PNG 与 4 个资源包/光影 ZIP 外部输入）、稳定组件和全部模组文件来源。
- 服务端目标 `registry/release-3.4.1-server-manifest.json`：**3,897 / 3,902** 逐字节一致；余下 5 项为盘点后推进的运行态数据或临时文件，非源码/部署配置缺口。
- `registry/release-3.4.1-mod-source-index.csv` 覆盖全部 331 个模组文件名，330 项可追溯到本仓库可编辑源码、补丁配方或锁定上游原件；`registry/release-3.4.1-gap-closure.csv` 逐项登记 890 项基线缺口的处置。
- 仓库仍不存放第三方 JAR、ZIP、PNG、`.so`、世界、玩家数据或密钥；所有第三方/上游输入由使用者在仓库外按 README 和锁文件提供。Mechanomania KubeJS 文本不重新分发，由 `apply_stable_client_text.py --upstream-cache` 从合法上游包按 SHA-256 读取。
- `rebuild/from-upstream/` 及其 `modules/rc3/` 源模块仍是 3.4.1 重建引擎的一部分，因此保留；已整理并移除不参与 3.4.1 重建的重复模块副本、旧 Tom 移植快照、RC3 审计快照和迁移归档里未引用的配置副本。
- 逐文件说明与辅助模块地图见 [rebuild/from-upstream/MODULES.md](rebuild/from-upstream/MODULES.md)；服务端 TrueUUID 补丁归档在 `archive/rc4c-handoff/next52/auth.patch`，分端构建摘要见 `registry/release-3.4.1-split-builds.json`。

## 构建

每个模块有自己的 README、许可证、依赖锁与构建入口。原始 Minecraft、NeoForge 和第三方模组由使用者从合法来源获得；本仓库不托管游戏、整合包、第三方 JAR、世界或玩家数据。

通常的独立编译入口：

```text
python modules/<module>/build.py --sdk-root <existing-sdk> --java-home <jdk21> --output <outside-this-repository>
```

具体模块可能还需要固定版本的原始模组或上游源码，必须按该模块 README 提供，不能用同名文件代替锁定的输入。构建脚本应在依赖不匹配时停止。当前 SDK 获取与历史组件覆盖仍有缺口，详见覆盖清单；这里没有承诺一个命令从空电脑重建整服。

## 项目结构

完整目录地图、3.4.1 数据流、模块分类、注释约定和修改清单见
**[docs/PROJECT-STRUCTURE.md](docs/PROJECT-STRUCTURE.md)**。各目录入口：

```text
modules/    按组件拆分的可编辑源码、补丁、许可证、依赖锁与构建脚本（modules/README.md）
rebuild/    双端重建引擎与步骤（rebuild/README.md）
tools/      3.4.1 主流程脚本、发布工具、复核与检查（tools/README.md）
registry/   组件登记、3.4.1 双端目标清单、缺口处置与来源索引（registry/README.md）
archive/    冻结文本、基线清单、覆盖层与历史材料（archive/README.md）
tests/      不启动游戏的公开测试（tests/README.md）
docs/       复现标准、缺口、版本记录、项目结构与来源说明
```

- `modules/`：按组件分开的源码、配置、构建脚本、测试和原许可。
- `modules/server-mods/`：运行源码重现；部分组件仅编译完整代码，素材与完整模组打包另列缺口。
- `modules/legacy/`：历史诊断与迁移工具；其中一些会写 NBT、创建实体或执行其他测试操作，**不是生产默认安装项**。
- `registry/`：公开来源、构建状态与未闭合项，区分当前生产、候选和历史工具。
- `tools/publication_check.py`：逐文件指纹、未审文件、二进制及明显隐私内容检查。

源码注释与文档约定：Python 文件顶部保留职责、输入、输出与边界说明，复杂步骤加行内
注释；面向读者的说明以中文为主。与发布件逐字节对照的 Java 模块受 `javac` 调试行号
表影响，说明写在模块 README 或文件末尾注释中，不在代码前部插行；反编译恢复的
Android 模块不承诺整包字节一致，可正常补注释与排版说明。

Nostalgia 修改版及其重建配方没有取得作者的分发授权，因此不在此仓库中；这部分仍是完整公开复现目标的授权缺口。其他组件保持自己的 MIT、BSD、GPL 等许可，不能以根目录的说明替代其条款。

旧仓库只有在源码、全部 Git 引用、发布物和外部链接均经过核对后才归档。原 Release 下载链接、历史和必要回滚资料需要保留。

## 检查源码快照

```text
python -B -m unittest discover -s tests -v
python -B tools/publication_check.py
```

CI 的仓库检查不下载游戏、不启动服务器，也不自动部署。
