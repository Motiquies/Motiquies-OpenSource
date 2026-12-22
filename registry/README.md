# registry/：登记与锁清单

本目录保存公开的组件登记、目标清单、缺口处置表和来源索引。所有文件都是文本，
不含 JAR、图片或生产密钥。清单中的 SHA-256 是构建验收目标；生成或改动它们需要
走审核流程，不应为了“对账通过”而手工改摘要。

## 文件说明

| 文件 | 内容与用途 |
| --- | --- |
| `components.json` | 96 个组件的机器可读登记：路径、角色、许可、来源状态、构建状态、比较结论和已知缺口；`serverReproductionComplete` 目前为 `false` |
| `legacy-repositories.json` | Motiquies 组织下 43 个相关仓库的去向：独立维护/归档、规范公开路径与 Homepage；说明见 [docs/LEGACY-REPOSITORIES.md](../docs/LEGACY-REPOSITORIES.md) |
| `release-3.4.1-client-manifest.json` | 3.4.1 客户端 `overrides/` 4,870 项目标：每个路径的字节数、SHA-256 与生成约束 |
| `release-3.4.1-server-manifest.json` | 3.4.1 服务端 3,902 项目标（3,897 项可逐字节核对；5 项为盘点后推进的运行态/已移除临时文件） |
| `release-3.4.1-gap-closure.csv` | 890 项 3.4.1 基线缺口的逐项处置：类别、来源、是否可用源码/外部输入/发布归档补齐、构建配方 |
| `release-3.4.1-mod-source-index.csv` | 331 个模组文件名的来源索引：关系、双端 SHA-256、来源类别、规范源码/配方与状态 |
| `release-3.4.1-jar-crosscheck.csv` | 发布客户端 ZIP 与服务端只读清单的逐模组双端摘要、关系分类和已知复核来源 |
| `release-3.4.1-legacy-resource-audit.csv` | 历史资源与旧资源包来源审计 |
| `release-3.4.1-split-builds.json` | 六项双端分端构建（资源覆盖、Tom Storage、TrueUUID、XiyusLogin）的客户端/服务端整包与成员差异摘要 |
| `public-snapshot.json`（仅私库镜像出现） | 公库最近一次审核同步的 commit、文件数、公开清单摘要和旧→新路径映射 |

## 如何阅读这些清单

- **按文件找来源**：先在 `release-3.4.1-mod-source-index.csv` 按 `file` 查模组，
  或在 `release-3.4.1-gap-closure.csv` 按相对路径查找；`canonicalSource` 给出库内
  可编辑源码、补丁配方或外部锁位置，`buildRecipe` 给出构建/获取方式。
- **按组件看状态**：在 `components.json` 中按 `path` 查找；`role` 区分正式源码、
  候选源码、服务端覆盖、历史工具等，`sourceStatus` 与 `buildStatus` 说明证据级别。
- **按字节核对**：`release-3.4.1-client-manifest.json` 与
  `release-3.4.1-server-manifest.json` 是 `compare-341-staging.py` 的默认目标。
- **按缺口判断**：`REPRODUCTION-GAPS.md` 是叙述版缺口表，CSV 是逐项机器可读版。

## 清单的生成与更新

- **公开文件锁**：仓库根 `publication-manifest.json` 记录除自身外所有公开文件的
  SHA-256；`tools/publication_check.py` 只校验、不自动刷新。修改公开文件后，按
  私库同步流程审核并刷新清单，再更新公库提交。
- **3.4.1 目标清单**：来自正式客户端 3.4.1 发布包与服务端只读盘点（2026-12-20
  基线）。新增/修正目标时需重新生成清单，并同步更新对应的缺口处置、来源索引
  与 `docs/RELEASE-3.4.1*.md`。
- **组件登记**：新增或修改组件时同步更新 `components.json` 的路径、许可、状态、
  比较结论与缺口；`modules/README.md` 的索引表也由该登记生成。

返回[项目结构](../docs/PROJECT-STRUCTURE.md)。
