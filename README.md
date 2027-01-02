# Motiquies Open Source

> **独立维护 / Independently maintained:** 本仓库是 Motiquies 的公开源码单仓，继续作为独立项目维护。其他 Motiquies 相关仓库的去向（独立维护或已归档）见[仓库总览与归档说明](docs/LEGACY-REPOSITORIES.md)。  
> This is the public Motiquies source monorepo and continues to be maintained independently. See the [repository overview and archive index](docs/LEGACY-REPOSITORIES.md) for related repositories.

Motiquies 的定制修复、兼容层、数据迁移和构建工具。目标是让服务器的全部定制修改可以从公开源码和明确的上游依赖复现，并遵守每个组件的许可证。

- **上游来源**：服务器的大量内容来自 **[Mechanomania（MoePus）](https://www.curseforge.com/minecraft/modpacks/mechanomania)**。上游整合包、自带修改和 Motiquies 新增补丁分别追溯，不能因文件位于服务器或本仓库就认定为 Motiquies 原创。详见[上游归属与许可边界](docs/UPSTREAM-MECHANOMANIA.md)。
- **仓库边界**：本仓库不托管游戏、整合包、第三方 JAR/ZIP/PNG/`.so`、世界、玩家数据、密钥或运行日志；Nostalgia 私有兼容源码按授权边界留在库外。

## 从这里开始

当前客户端是 **Motiquies 3.5.2**，基于 Minecraft 1.21.1、NeoForge 21.1.248 和 Java 21。安装包、增量更新和双端重建各有不同的输入与验收范围。[3.5.2 版本说明](docs/RELEASE-3.5.2-CANDIDATE.md)汇总文件校验、源码位置和验证范围。

| 我想… | 入口 |
| --- | --- |
| 第一次了解项目、版本状态和全部文档 | [文档中心](docs/README.md) |
| 修改视频或导出教程字幕 | [视频工作室](tools/video-studio/README.md) · [素材与授权边界](tools/video-studio/PROVENANCE.md) |
| 了解目录地图与阅读顺序 | [项目结构](docs/PROJECT-STRUCTURE.md) |
| 核对 3.5.2 正式版 | [改动、构建输入与实测范围](docs/RELEASE-3.5.2-CANDIDATE.md) · [服务端施法补丁](tools/releases/release-352/spell/README.md) |
| 构建 3.5.1 客户端和增量 | [构建步骤与版本锁](tools/releases/release-351/README.md) · [升级与恢复](tools/releases/retry-350/README.md) |
| 查看沿用的聊天翻译和独立项目 | [MineAstr 对接说明](docs/RELEASE-3.5.1.md#聊天翻译) · [MineAstr](https://github.com/Motiquies/MineAstr) |
| 重建历史 3.4.3 客户端与服务端 | [3.4.3 双端重建入口](rebuild/stable-3.4.3/README.md) |
| 查找组件源码、许可和构建方法 | [组件索引](modules/README.md) · [组件登记](registry/components.json) |
| 查看当前缺口与验收标准 | [缺口清单](docs/REPRODUCTION-GAPS.md) · [全部定制复现标准](docs/COMPLETE-REPRODUCTION.md) |
| 查工具、清单、归档和测试 | [tools](tools/README.md) · [registry](registry/README.md) · [archive](archive/README.md) · [tests](tests/README.md) |
| 查看 3.4.3 发布记录、来源核对与部署记录 | [构建与验收](docs/RELEASE-3.4.3.md) · [来源核对](docs/RELEASE-3.4.3-SOURCES.md) · [服务端部署](docs/RELEASE-3.4.3-SERVER.md) |
| 查历史 RC3/RC2、RC4 与 Android 组件 | [RC3 组件与复编](modules/rc3/README.md) · [从上游重建 RC3](rebuild/from-upstream/README.md) · [RC4 经典机械](modules/rc4/dnd-legacy-core/) · [RC4 性能实验版](modules/rc4/performance/) · [Krypton Android](modules/krypton-android/) |

## 当前状态（摘要）

| 项目 | 状态 | 详情 |
| --- | --- | --- |
| 3.5.1 客户端 | 标准包与 PCL2 便携包已从锁定的外部输入复编核对。安装后清单含 313 个模组文件。 | [来源和验证范围](docs/RELEASE-3.5.1.md) |
| 3.4.1 客户端重建 | **4,870 / 4,870** 逐字节一致 | [目标清单](registry/release-3.4.1-client-manifest.json) · [重建入口](rebuild/stable-3.4.1/README.md) |
| 3.4.1 服务端重建 | **3,897 / 3,902** 逐字节一致；余 5 项为运行态文件或已移除临时文件 | [目标清单](registry/release-3.4.1-server-manifest.json) · [缺口清单](docs/REPRODUCTION-GAPS.md) |
| 3.4.1 模组来源 | 331 个模组文件名；330 项可追溯到源码、补丁配方或锁定上游原件 | [来源索引](registry/release-3.4.1-mod-source-index.csv) · [缺口处置](registry/release-3.4.1-gap-closure.csv) |
| 上游与私有边界 | Mechanomania、第三方模组及 Nostalgia 按各自边界处理；组件保持各自许可 | [上游归属](docs/UPSTREAM-MECHANOMANIA.md) · [组件登记](registry/components.json) |

## 项目结构

```text
modules/    按组件拆分的可编辑源码、补丁、许可证、依赖锁与构建脚本
rebuild/    双端重建引擎与步骤
tools/      主流程脚本、发布工具、复核与检查脚本
registry/   组件登记、3.4.1 双端目标清单、缺口处置与来源索引
archive/    冻结文本、基线清单、覆盖层与历史材料
tests/      不启动游戏的公开测试
docs/       复现标准、版本记录、来源说明与文档中心
```

完整目录地图、3.4.1 数据流、模块分类、注释约定和修改清单见 [docs/PROJECT-STRUCTURE.md](docs/PROJECT-STRUCTURE.md)。通常的独立编译入口：

```text
python modules/<module>/build.py --sdk-root <existing-sdk> --java-home <jdk21> --output <outside-this-repository>
```

外部输入必须符合各模块锁文件；具体说明见[文档中心](docs/README.md)的“构建与运行”和[模块索引](modules/README.md)。

## 检查源码快照

```text
python -B -m unittest discover -s tests -v
python -B tools/publication_check.py
```

CI 的仓库检查不下载游戏、不启动服务器，也不自动部署。详细发布记录、新增源码模块、许可与历史归档原则见[文档中心](docs/README.md)。
