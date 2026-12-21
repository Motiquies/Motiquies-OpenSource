# 项目结构与阅读指南

本文面向第一次打开本仓库的读者，说明：

- 仓库里每一类目录和文件分别做什么；
- 3.4.1 客户端、服务端是怎样从公开源码与锁定外部输入重建的；
- 各模块的 README、许可证、依赖锁和构建脚本之间是什么关系；
- 修改源码时应遵守哪些边界，哪些文件不能随意改。

更完整的逐项验收条件见[全部定制复现标准](COMPLETE-REPRODUCTION.md)，
当前未关闭事项见[缺口清单](REPRODUCTION-GAPS.md)，
上游归属边界见[Mechanomania 上游说明](UPSTREAM-MECHANOMANIA.md)。

## 快速入口

| 你想做什么 | 先读这里 |
| --- | --- |
| 先看文档总目录、版本状态和发布记录 | [文档中心](README.md) |
| 重建 3.4.1 客户端与服务端 | [rebuild/stable-3.4.1/README.md](../rebuild/stable-3.4.1/README.md) |
| 了解从 Mechanomania 原包重建 RC3 的引擎 | [rebuild/from-upstream/README.md](../rebuild/from-upstream/README.md)、[rebuild/from-upstream/MODULES.md](../rebuild/from-upstream/MODULES.md) |
| 找某个模组或补丁的源码与许可证 | [modules/README.md](../modules/README.md)、[registry/components.json](../registry/components.json) |
| 理解工具脚本 | [tools/README.md](../tools/README.md) |
| 查公开清单、锁文件和快照 | [registry/README.md](../registry/README.md) |
| 理解历史归档 | [archive/README.md](../archive/README.md) |
| 运行或新增测试 | [tests/README.md](../tests/README.md) |

## 顶层目录地图

```text
.
├─ README.md                 项目入口与当前状态
├─ AGENTS.md                 公开维护规则（修改前必读）
├─ LICENSE                   根目录说明；各模块/上游保留自己的许可
├─ docs/                     复现标准、缺口、版本记录、结构与来源说明
├─ modules/                  按组件拆分的可编辑源码、补丁、锁和构建脚本
├─ rebuild/                  从上游输入装配完整 staging 的引擎与步骤
├─ tools/                    公开流水线工具、发布打包、复核与检查脚本
├─ registry/                 组件登记、目标清单、缺口处置表和来源索引
├─ archive/                  已归档的基线、覆盖层文本和历史发布材料
├─ tests/                    不依赖游戏启动的公开检查与合同测试
├─ .github/workflows/        CI：源码检查与 SDK 复现相关工作流
└─ publication-manifest.json 公开文件指纹锁（由审核流程更新）
```

仓库只保存文本源码、补丁、锁文件、清单和说明。第三方 JAR、ZIP、PNG、`.so`、
世界、玩家数据、密钥、运行日志，以及 Mechanomania KubeJS 原文本都不入库，
由使用者在仓库外按锁文件提供。

## 数据流：3.4.1 双端重建

```text
外部合法输入（Mechanomania 压缩包、作者原件、SDK、JDK、可选迁移仓库）
        │
        ▼
rebuild/from-upstream/build.py
  读取 inputs.json / client.json / components.json / configs.json 等锁
  产出 <stage>/client/、<stage>/server/、<stage>/coverage.json
        │
        ├─► tools/apply_stable_client_text.py     应用 106 份稳定文本/默认配置
        ├─► tools/build_stable_client_components.py 复编并放入 13 个稳定 JAR
        ├─► tools/apply_341_client_overlay.py     应用 3.4.1 覆盖层（28 项）
        │
        ▼
tools/releases/side-builds-3.4.1/compare-341-staging.py
  对照 registry/release-3.4.1-client-manifest.json（4,870 项）
  与 registry/release-3.4.1-server-manifest.json（3,902 项）
        │
        ▼
客户端 4,870 / 4,870；服务端 3,897 / 3,902（其余 5 项为运行态文件）

服务端差异补充路径：
  tools/releases/mapsync-server-directory-scan/build.py
  tools/releases/side-builds-3.4.1/build-tom-341-server.py
  tools/releases/side-builds-3.4.1/build-trueuuid-341-server.py
  archive/rc4c-handoff/premium-reminder/build.py
  以及操作者自己的 3.4.1 已核验服务端基线快照
```

3.4.1 版本号字段（`.motiquies-update/current`、`kubejs/config/client.json` 等）
由 `tools/releases/build-motiquies-3.4.1.py` 在从 3.4.0 基线生成 3.4.1 发布包时更新；
该脚本也负责重建 `motiquies_updater.jar` 与菜单 0.2.11 类。

## 数据流：RC3 重建（历史路径）

历史 RC3 与 3.4.1 共享同一套组件源码，但重建入口不同：

1. [rebuild/rc3/reproduce.py](../rebuild/rc3/reproduce.py)：以 RC2 标准包/便携包为基线，
   加上锁定的上游源码、SDK 与外部模组，生成 RC3 标准包、便携包和服务端 TAR。
2. [rebuild/from-upstream/build.py](../rebuild/from-upstream/build.py)：不依赖旧版
   Motiquies 发行件，直接从 Mechanomania 1.1.13.1 与锁定上游输入装配 staging。
3. [rebuild/stable-3.4.1/README.md](../rebuild/stable-3.4.1/README.md)：在第二步结果上
   应用稳定文本、稳定组件、3.4.1 覆盖层与发布包更新。

三条路径都依赖 `modules/` 中的组件源码、`archive/` 中的归档文本/清单，以及仓库外的
合法输入；它们不是互斥产品，而是不同版本与不同验收范围的构建入口。

## modules/ 的组织方式

`modules/` 按功能域和产线分层，每个组件目录通常包含：

```text
<component>/
├─ README.md                 组件用途、构建方法、验收范围和已知缺口
├─ LICENSE                   该组件自己的许可（若与根说明不同）
├─ PROVENANCE.md             仅在来源需要额外说明时存在（如反编译恢复）
├─ dependencies.lock.json    锁定编译依赖、类指纹、参考 JAR 摘要或产物摘要
├─ build.py / build_*.py     单一构建入口；输出必须在仓库外
├─ src/                      可编辑源码
├─ resources/                打包进 JAR 的元数据与资源文本
├─ tests/ 或 test_*.py       组件自测（能在无游戏环境下运行）
└─ patches/                  补丁配方或差异文件（部分组件）
```

功能域说明：

| 路径 | 内容 | 典型入口 |
| --- | --- | --- |
| `modules/rc3/` | 3.4.0-RC3 时期公开的组件源码（菜单、移动端轻量、更新器、画框、荒野、兼容组件等） | `tools/rebuild_rc3.py <module> --sdk ...` |
| `modules/rc4/` | RC4 经典机械核心、性能实验版、Android 恢复模块与汉化 | 各目录 `build.py` 或 `tools/build_stable_client_components.py` |
| `modules/neoforge-1.21.1/` | 1.21.1 / NeoForge 21.1.248 组件；包含旧目录名 `--main` 快照和现行规范模块 | 各目录 `build.py`；旧快照与规范模块的对应关系见 `registry/components.json` |
| `modules/server-guards/` | 服务端/双端保护与修复组件（Create、CC:Tweaked、占位伤害、高度图等） | `modules/<module>/build.py --sdk ... --java-home ...` |
| `modules/server-overlays/` | 对第三方模组 JAR 做资源或类覆盖的原样工具（Create Dragons Plus、Kaleidoscope、Yuushya、Tracks、WorldEdit、ZstdNet、Hot Bath 等） | 各自 `build.py`；常由 `rebuild/from-upstream` 调用 |
| `modules/server-mods/` | 运行源码重建类组件（Tom Storage 等），当前仅源码/类复现，不产出完整资源模组 | 各自 `build.py` 与 `derive_compiler_inputs.py` |
| `modules/3.3.0/` | 3.3.0 时期的客户端迁移源码、女仆餐厅元数据兼容等历史与现行输入 | 由 `build_stable_client_components.py` 或单独构建脚本调用 |
| `modules/client-data-migration/` | 客户端个人数据迁移与共享地图下载组件 | `modules/client-data-migration/build.py` |
| `modules/mapsync-hybrid-server/` | GPL MapSyncer 混合快照/下载覆盖层源码与补丁工具 | `build.py`、`build_mapsync.py`、`build_production.py` |
| `modules/krypton-android/` | Krypton 渲染器 Android 兼容补丁与打包 | `build.py`、`pack.py` |
| `modules/legacy/` | 历史诊断与迁移工具；可能写 NBT 或执行动作，**不是生产默认安装项** | 各目录 `build.py` |
| `modules/patchouli-*`、`modules/dnd-zh`、`modules/wand-toms-null-guard`、`modules/restaurant-workpoint`、`modules/common-compat`、`modules/dh-iris-pass-compat`、`modules/tom-jei-isolation` 等 | 根级别的独立工具/兼容模块 | 各自 `build.py` |

模块全表（路径、角色、许可、来源状态）见 [modules/README.md](../modules/README.md)；
机器可读登记见 [registry/components.json](../registry/components.json)。

### 许可与来源边界

- 根目录 `LICENSE` 是仓库说明，**不能**覆盖上游组件各自的许可证。
- 引用 Minecraft、NeoForge、第三方模组 API 或 Mixin 目标不等于复制其实现；
  但上游 JAR、纹理、原生库仍遵守各自条款。
- `modules/rc4/android-lowmemory`、`dh-android-native`、`sable-android-qa` 的 Java
  是从 Motiquies 自己发布的 QA 包装 JAR 反编译恢复的。维护者已复核并决定保留
  （A 方案）；每个模块的 `PROVENANCE.md` 记录了来源、限制和重建影响。
- Nostalgia 私有兼容源码及生产运营配置值不随公库分发。

## registry/：公开状态与目标

`registry/` 只保存路径、摘要和审核状态，不含二进制和私密值：

| 文件 | 用途 |
| --- | --- |
| `components.json` | 组件登记：角色、许可证、来源状态、构建状态、比较结果、已知缺口 |
| `release-3.4.1-client-manifest.json` | 3.4.1 客户端 4,870 项目标（路径、字节数、SHA-256） |
| `release-3.4.1-server-manifest.json` | 3.4.1 服务端 3,902 项目标（路径、字节数、SHA-256） |
| `release-3.4.1-gap-closure.csv` | 890 项基线缺口的逐项处置 |
| `release-3.4.1-mod-source-index.csv` | 331 个模组文件名的来源类别、规范源码/配方与状态 |
| `release-3.4.1-jar-crosscheck.csv` | 发布客户端与服务端清单的逐模组双端摘要交叉核对 |
| `release-3.4.1-legacy-resource-audit.csv` | 历史资源来源审计 |
| `release-3.4.1-split-builds.json` | 六项双端分端构建（资源覆盖、Tom Storage、TrueUUID、XiyusLogin）的成员差异与摘要 |
| `public-snapshot.json`（仅私库镜像使用） | 公库同步 commit 与清单摘要 |

## tools/：工具脚本

- 顶层脚本是 3.4.1 主流程的四个步骤与检查工具：
  `apply_stable_client_text.py`、`build_stable_client_components.py`、
  `apply_341_client_overlay.py`、`verify_341_baseline.py`，以及
  `rebuild_rc3.py`、`publication_check.py`。
- `tools/releases/`：发布打包、分端构建、MapSyncer 目录扫描修复、
  updater bootstrap 迁移与 Android/worker 验证。
- `tools/sdk-reproduction/`：在两台全新 Windows 上复现 SDK 的独立配方与测试。

逐文件说明见 [tools/README.md](../tools/README.md)。

## archive/：归档材料

`archive/` 保存重建所需的冻结文本、3.4.0 客户端基线清单、3.4.1 覆盖层文本、
菜单源和迁移资源。它不参与自动安装，但其中若干文件是 3.4.1 重建流程的输入。
详见 [archive/README.md](../archive/README.md)。

## 测试与检查

```text
python -B -m unittest discover -s tests -v
python -B tools/publication_check.py
```

测试不启动 Minecraft、不访问生产、不下载第三方文件。`publication_check.py`
验证公开文件与 `publication-manifest.json` 一致，并拒绝二进制、机器绝对路径、
疑似凭证和超过 4MB 的单文件。修改公开文件后，应走审核同步流程更新清单，
而不是随手手改指纹。

修改流程建议：

1. 读 `AGENTS.md` 和对应模块的 README、LICENSE、锁文件。
2. 只改必要的文本源码/锁/文档；不要把仓库外输入复制进库。
3. 跑相关组件构建（输出在仓库外）和公开测试。
4. 跑 `publication_check.py`，按审核流程刷新清单并提交。
5. 私库镜像通过 `tools/sync_public_review.py --reviewed <checkout> <commit>` 同步。

## 注释与可读性约定

- **Python**：每个文件顶部用简短英文 docstring 说明职责、输入、输出和边界；
  复杂函数写清参数、校验与副作用；非显然的步骤（摘要校验、归档顺序与时间戳、
  外部输入定位、路径越界检查）加行内注释。只改注释/docstring 时不应改变行为。
- **文档与 README**：面向读者的说明以中文为主；清单、锁和脚本参数保持原文。
  每个组件 README 至少回答“做什么、怎么构建、需要什么外部输入、验证到什么程度、
  还缺什么、许可证是什么”。
- **Java 与字节精确重建**：`rebuild_rc3.py` 等脚本默认让 `javac` 生成调试行号表
  （`LineNumberTable`），类的字节会受源码行号影响。对于要求与发布件字节一致的
  Java 模块，请勿在源码前部插入/删除行或重排代码；模块说明放在 README 中，
  必要时只在文件末尾追加注释（不改变已有代码的行号）。反编译恢复的 Android
  模块不承诺整包字节一致，可以正常展开注释和排版说明。
- **JSON/CSV 清单**：`registry/` 中的清单和 `publication-manifest.json` 是审核锁，
  修改前先确认生成脚本或审核流程；不要手工改摘要来“通过”检查。

## 常见问题

**为什么有的模块同时出现在 `modules/neoforge-1.21.1/<name>--main/` 和规范位置？**
旧路径是早期按分支名保存的快照；规范位置是当前维护入口。二者映射与角色见
`registry/components.json`；不要擅自删除旧快照，除非确认没有构建或历史引用。
（历史清理已在提交 `35db30b` 中移除不参与 3.4.1 重建的重复副本。）

**为什么仓库里没有 JAR，却能声称逐字节重建？**
因为所有外部输入都按长度和 SHA-256 锁定在 `inputs.json`、`dependencies.lock.json`
或模块锁中；构建时由使用者从合法来源提供，脚本拒绝不匹配的输入，并在输出后
对比目标清单。

**哪些文件不应手改？**
`publication-manifest.json`（审核锁）、各 `dependencies.lock.json` / `*.lock.json`
（输入锁）、`registry/release-3.4.1-*.json|csv`（目标清单，除非重新生成并复核）、
第三方上游源码快照（保留原许可与原始行号）。
