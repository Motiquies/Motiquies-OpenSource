# modules/server-guards/

服务端与双端保护/修复组件。每个组件目录带有 README、`dependencies.lock.json`
（或 `module.json`/`PROVENANCE.json` 等锁）、源码和 `build.py`，输出必须在仓库外。

| 目录 | 作用 |
| --- | --- |
| `cctweaked-startup-shutdown-guard/` | CC:Tweaked 启动/关闭边界保护 |
| `create-carriage-orientation-guard/` | Create 车厢朝向保护 |
| `create-chute-unload-guard/` | Create 溜槽卸载保护 |
| `deferred-content-protection/` | 延迟内容保护（含可选本地原版资源 carrier） |
| `dummy-damage-log-fix/` | Powerful Dummy 伤害日志降噪，由 `rebuild/from-upstream/build.py --dummy-sdk` 调用 |
| `heightmap-384-to-544-compat/` | 高度图 384→544 兼容 |
| `kaleidoscope-cookery-scarecrow-compat/` | Kaleidoscope Cookery 稻草人兼容 |
| `waypoint-fire-equivalence/` | 路标火焰等价保护 |
| `dnd-basin-fix/` | Create 流体盆/水槽修复（3.4.1 服务端源码，整包 SHA-256 与发布件一致） |
| `steady/` | `motiquies_steady`（3.4.1 服务端源码，整包 SHA-256 与发布件一致） |

`rebuild/from-upstream/guards.py` 负责复现五个 RC3 共享保护 JAR；3.4.1 新增的
`dnd-basin-fix` 与 `steady` 可单独构建并与发布 JAR 核对。上游模组（Create、
DnDesires、Create Connected、Sable、Simulated、Offroad、CC:Tweaked 等）的 JAR
不入库，按各模块锁文件由使用者提供。

返回[modules 索引](../README.md)。
