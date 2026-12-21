# modules/legacy/

历史诊断与迁移工具，**不是生产默认安装项**。其中部分工具可能写入 NBT、创建实体、
触发配方/缓存操作或执行其他测试动作，使用前先读各目录 README 并准备隔离环境。

| 目录 | 用途 |
| --- | --- |
| `create-saveddata-probe/` | Create SavedData 探测脚本与资源 |
| `dh-cache-only/` | 仅 DH 缓存相关诊断/构建源码 |
| `poi-migration-diagnostic/` | POI 迁移诊断（历史 watchlist 与现 binary 实现差异见缺口清单） |
| `recipe-set-diagnostic/` | 配方集合诊断工具 |

这些组件保留各自的许可证与历史说明；构建入口为各自 `build.py`。

返回[modules 索引](../README.md)。
