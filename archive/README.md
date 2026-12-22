# 归档材料

`archive/` 保存历史发布记录、重建所需的冻结文本与资源路径清单。这里的文件
都是文本（清单、配置、覆盖层文本、少量源码和证明记录）；第三方 JAR/ZIP/PNG
不在此列。归档内容默认不参与安装，但其中若干目录是 3.4.1 重建流程的直接输入。

## 子目录

### `rc4c-handoff/`

从 RC4C 到 3.4.0/3.4.1 交接时保留的可审计材料：

| 路径 | 内容 |
| --- | --- |
| `rebuild-baseline/` | 3.4.0 客户端基线清单 `stable-3.4.0-client.json`、归档稳定文本 `stable-client-text/`（40 个文件）及 `stable-client-text-plan.json`/`stable-client-tracked-config.json`、3.4.1 客户端覆盖层清单 `release-3.4.1-client-overlay/manifest.json`（22 份归档文本 + 外部 PNG/ZIP 摘要） |
| `next54/` | 3.4.0 正式发布记录与菜单 0.2.11 源码（`src/MenuTheme.java`、`PackUpdate.java`、`WindowTitle.java`），由 `tools/releases/build-motiquies-3.4.1.py --menu-source` 使用 |
| `premium-reminder/` | XiyusLogin 服务端登录提醒组件源码与构建脚本 `build.py` |
| `next52/` | TrueUUID 3.4.1 服务端登录兼容补丁 `auth.patch`（由 `tools/releases/side-builds-3.4.1/build-trueuuid-341-server.py --patch` 使用） |

`tools/apply_stable_client_text.py`、`apply_341_client_overlay.py` 和
`build_stable_client_components.py` 默认从这里读取清单与归档文本。

### `migration-baseline/`

原 `migration-collab-repo` 固定提交 `354bf6af8d186d7b154c8423cbafa3e9a28a7349`
的公开整合子集，包含 3.4.1 重建锁定的文本源文件、相关端口许可证/说明、迁移文档、
工具、补丁、制品索引和资源错误覆盖层。4 个锁定 PNG 由
`rebuild/from-upstream/migration-assets.json` 登记并从组织资产仓库
`Motiquies/release-assets` 的 `migration-354bf6af` Release 获取；完整历史快照见
同一 Release 的 `migration-collab-repo-354bf6af.zip` 或闭源仓库
`Motiquies-Customizations/archive/migration-baseline/`。

完整说明与历史配置查找方式见 [迁移仓库整合说明](../docs/MIGRATION-REPO-INTEGRATION.md)
和[本目录 README](migration-baseline/README.md)。

## 维护说明

- 归档文件用于保持历史字节与重建输入，不要为了“更新”而修改已有归档文本；
  需要新版本时新增文件并在清单中登记。
- `archive/rc4c-handoff/next54/src` 的 Java 源用于重建 3.4.1 菜单类，请保持源码
  行号不变（`javac` 调试行号表会影响类字节）；说明写在 README 而非插入注释行。
- 归档中的路径若指向未随公库分发的材料（例如某些迁移端口目录），README 会注明
  获取位置；不要复制第三方二进制来补齐链接。

返回[项目结构](../docs/PROJECT-STRUCTURE.md)。
