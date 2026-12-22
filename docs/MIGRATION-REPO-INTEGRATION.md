# 迁移协作仓库整合说明

原 `YU322142/migration-collab-repo` 是 Minecraft 1.21.11 → NeoForge 1.21.1 迁移阶段的协作总汇仓库；它保存了迁移脚本、端口源码、数据包/资源包、配置模板、OTA 工具、审计记录和架构文档。该仓库现在已转入 `Motiquies` 组织并归档，固定提交为：

```text
354bf6af8d186d7b154c8423cbafa3e9a28a7349
```

本仓库不再需要从 GitHub 克隆旧迁移仓库就能完成 3.4.1 重建。

## 已整合到什么位置

### 公开仓库（本仓库，方案 A）

`archive/migration-baseline/` 保存当前公开重建和查阅所需的内容：

- `projects/ports/`：`migration-inputs.json` 与 `trueuuid.lock.json` 锁定的全部 **382 个文本源文件**，覆盖：
  - `respawn-pitch-compat`
  - `create-nerfad-1.21.1-neoforge`
  - `potted-farms-1.21.1-equivalence-full`
  - `happy-ghast-1.21.1-equivalence`
  - `kaleidoscope-nether-1.21.1-equivalence`
  - `trueuuid-login-proxy-fix`
  - `xiyuslogin-migration`
- 上述端口的 `README`、`LICENSE`、`NOTICE` 等归属文件
- 迁移仓库的 `docs/`、`tools/`、`projects/patches/`、`artifacts/`、`data/`、`outputs/` 纯文本资料
- 原有 `pack/` 中重建引用的 3 份配置文本，以及 `outputs/projects/resource-error-overlay-1.21.1/` 资源错误覆盖层
- 迁移仓库原始根 README 保存在 `UPSTREAM-README.md`

### 锁定 PNG 与完整历史快照（外部 Release 资产）

公开仓库不提交 PNG 等二进制文件。4 个锁定 PNG 由 `rebuild/from-upstream/migration-assets.json` 登记，镜像在组织资产仓库：

- 资产仓库：<https://github.com/Motiquies/release-assets>
- Release：<https://github.com/Motiquies/release-assets/releases/tag/migration-354bf6af>

| 公开归档内的锁路径 | Release 资产 | 用途 |
| --- | --- | --- |
| `projects/ports/create-nerfad-1.21.1-neoforge/icon.png` | `create-nerfad-icon.png` | Create Nerfad 模组图标 |
| `projects/ports/potted-farms-1.21.1-equivalence-full/unpacked/pack.png` | `potted-farms-pack.png` | Potted Farms 资源包图标 |
| `projects/ports/potted-farms-1.21.1-equivalence-full/unpacked/potted-farms_pack.png` | `potted-farms_pack.png` | Potted Farms 资源包图标 |
| `projects/ports/trueuuid-login-proxy-fix/platform/neoforge/1.21.1/src/main/resources/trueuuid-banner.png` | `trueuuid-banner.png` | TrueUUID 复建资源条目（上游源布局中的 46 字节路径占位文件） |

该 Release 同时提供完整文件快照压缩包：

```text
migration-collab-repo-354bf6af.zip
https://github.com/Motiquies/release-assets/releases/download/migration-354bf6af/migration-collab-repo-354bf6af.zip
```

### 闭源仓库

闭源 `Motiquies-Customizations` 的 `archive/migration-baseline/` 保存固定提交的完整文件快照（包含历史 `pack/`、`projects/upstream-reference/`、其余端口、报告和全部素材）。闭源仓库的源码锁已同步刷新。

## 如何查找方案 B 文件与历史配置

方案 A 没有复制进公开 Git 仓库的大量历史文本（例如完整 `pack/` 配置、`projects/upstream-reference/` 参考源码、未参与本次构建的端口、`reports/`、`repository-manifest.json`）可通过以下任一方式取得：

1. 下载上面的 `migration-collab-repo-354bf6af.zip` 完整快照（不含 `.git` 历史）；
2. 查看归档仓库 `Motiquies/migration-collab-repo` 的固定提交树：
   `https://github.com/Motiquies/migration-collab-repo/tree/354bf6af8d186d7b154c8423cbafa3e9a28a7349`；
3. 在闭源仓库 `Motiquies-Customizations` 的 `archive/migration-baseline/` 中查找。

公开仓库已经复制的文档、工具、补丁和审计资料可直接在 `archive/migration-baseline/docs/`、`tools/`、`projects/patches/`、`artifacts/`、`outputs/` 中查阅。原始仓库的许可边界仍以各端口/资源目录自带的 `LICENSE`、`NOTICE` 和 `THIRD_PARTY.md` 为准，根目录 MIT 不覆盖第三方快照。

## 构建时如何使用

推荐先下载缓存的锁文件原件与 4 个迁移 PNG：

```sh
python -B rebuild/from-upstream/fetch.py <external-cache-dir>
```

然后在仓库根目录执行构建（使用库内迁移快照，不再克隆旧仓库）：

```sh
python -B rebuild/from-upstream/build.py \
  ... \
  --migration-sources archive/migration-baseline \
  --cache <external-cache-dir> \
  --output <new-stage-dir>
```

`migration_inputs.source()` 会优先读取 `archive/migration-baseline/projects/ports/`；遇到 4 个 PNG 时在 `--cache` 目录按 SHA-256 查找。缺少素材时会给出明确错误，不会静默使用不匹配文件。

## 相关文件

- [归档目录说明](../archive/migration-baseline/README.md)
- [构建器模块地图](../rebuild/from-upstream/MODULES.md)
- [3.4.1 双端重建入口](../rebuild/stable-3.4.1/README.md)
- [全部定制复现标准](COMPLETE-REPRODUCTION.md)
