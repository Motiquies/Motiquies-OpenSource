# 迁移基线归档（公开整合子集）

本目录是原 `YU322142/migration-collab-repo`（已转入 `Motiquies/migration-collab-repo` 并归档）固定提交 `354bf6af8d186d7b154c8423cbafa3e9a28a7349` 的公开文本整合子集。

公开重建所需的文本源码、许可和必要文档都在这里；4 个锁定 PNG 由 `rebuild/from-upstream/migration-assets.json` 登记并从 `Motiquies/release-assets` 的 `migration-354bf6af` Release 下载。完整快照（包括未复制进公开库的 `pack/`、`projects/upstream-reference/`、其余端口和报告）保存在闭源仓库及同一 Release 的 `migration-collab-repo-354bf6af.zip` 中。

## 目录内容

| 路径 | 内容 |
| --- | --- |
| `projects/ports/` | 3.4.1 迁移构建锁定的 382 个文本源文件及 7 个相关端口的 README/LICENSE/NOTICE |
| `docs/`、`tools/`、`projects/patches/`、`artifacts/`、`data/`、`outputs/` | 迁移仓库的文档、工具、补丁、制品索引和纯文本输出 |
| `UPSTREAM-README.md` | 迁移仓库原始 README |
| `pack/client-config/`、`pack/server-kubejs/` | 公开重建引用的少量配置文本 |
| `outputs/projects/resource-error-overlay-1.21.1/` | 资源错误覆盖层构建脚本、说明和纯文本资源 |

锁定文件见 `rebuild/from-upstream/migration-inputs.json`、`trueuuid.lock.json` 和 `migration-assets.json`。

## 历史配置与其他方案 B 文件在哪里查

完整历史快照中未复制到本目录的内容（例如完整 `pack/`、`projects/upstream-reference/`、未参与本次构建的端口、`reports/`）：

1. 下载 [migration-collab-repo-354bf6af.zip](https://github.com/Motiquies/release-assets/releases/download/migration-354bf6af/migration-collab-repo-354bf6af.zip)
2. 查看归档仓库 `Motiquies/migration-collab-repo` 的固定提交目录树
3. 在闭源仓库 `Motiquies-Customizations/archive/migration-baseline/` 中直接查找

完整说明见 [docs/MIGRATION-REPO-INTEGRATION.md](../../docs/MIGRATION-REPO-INTEGRATION.md)。

## 构建使用

```sh
python -B rebuild/from-upstream/fetch.py <external-cache-dir>
# 构建时传入：
--migration-sources archive/migration-baseline --cache <external-cache-dir>
```

`migration_inputs.py` 与 `migration_ports.py` 按锁校验文件并构建；`migration_inputs.source()` 会把缺失的 PNG 按 SHA-256 在 `--cache` 中定位。

返回[归档总览](../README.md) · [项目结构](../../docs/PROJECT-STRUCTURE.md)。
