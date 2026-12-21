# RC4C → 3.4.0 / 3.4.1 交接归档

本目录保存 3.4.1 重建直接使用的冻结文本、清单与少量源码。不包含第三方 JAR/ZIP/PNG；
这些外部输入由使用者从正式客户端包或合法缓存提供。

| 路径 | 内容 |
| --- | --- |
| `rebuild-baseline/stable-3.4.0-client.json` | 3.4.0 客户端 4,866 项覆盖路径与逐文件 SHA-256、模组摘要引用与发布 ZIP 摘要 |
| `rebuild-baseline/stable-client-text/` | `apply_stable_client_text.py` 使用的归档稳定文本与默认配置 |
| `rebuild-baseline/stable-client-text-plan.json` | 稳定文本的路径映射计划 |
| `rebuild-baseline/stable-client-tracked-config.json` | 跟踪的默认配置锁（63 份上游 KubeJS 文本按长度/SHA-256 外部定位） |
| `rebuild-baseline/release-3.4.1-client-overlay/` | 3.4.1 客户端覆盖层 manifest 与归档文本（22 份文本在库内，2 张 PNG + 4 个 ZIP 外部提供） |
| `next54/` | 3.4.0 正式发布记录与菜单 0.2.11 三个 Java 源（`build-motiquies-3.4.1.py --menu-source` 输入） |
| `next52/` | TrueUUID 3.4.1 服务端登录兼容补丁 `auth.patch`（`build-trueuuid-341-server.py --patch` 输入） |
| `premium-reminder/` | XiyusLogin 服务端登录提醒组件源码与构建脚本 |

`next54/src`、`premium-reminder` 的 Java 源参与字节级重建；请保持源码行号，不要
插入注释行。模块说明放在本目录或 [archive/README](../README.md)。
