# from-upstream Python 模块地图

`build.py` 是按 `client.json` 装配 staging 的总入口。其余模块各负责一个可选的
构建步骤或一个输入转换规则，避免把全部逻辑堆在单个文件中。所有模块只读取仓库内
锁文件和操作者在命令行提供的外部输入；第三方二进制不进入仓库。

## 总入口与基础工具

| 文件 | 职责 |
| --- | --- |
| `build.py` | 解析参数、校验上游压缩包、发现缓存、调用各可选构建器、生成 `client/` 与 `server/`、写 `coverage.json` 并返回缺口状态 |
| `fetch.py` | 可选下载固定 URL 的公开原件到本地缓存；按大小与 SHA-256/SHA-512 校验 |
| `adjust.py` | 对特定上游 JSON/数据文件执行可审查的本地规则变换 |
| `terrain.py` | 从上游输入 JSON 生成地形/维度相关文件 |
| `overlays.py` | 处理 Mechanomania 自有输入与本地编辑的关系 |
| `client_settings.py` | 重建选定客户端初始设置、默认资源和历史 C2ME 配置，不读取玩家实例 |
| `pack_settings.py` | 生成 RC3 安装默认配置并本地转换上游配置 |
| `community_defaults.py` | 生成公开 RC3 玩法覆盖与客户端默认配置 |
| `animation_settings.py` | 生成历史客户端动画相关偏好值 |
| `profile_templates.py` | 以本地合法原件校验模组说明字符串并拼装发行设置 |
| `local_metadata`（在 `build.py` 内） | 汇总本地配置默认值、`options.txt`、示例脚本、许可声明与资源包默认值 |

## 历史资料与输入锁

| 文件 | 职责 |
| --- | --- |
| `history_inputs.py` | 从独立提供的旧上游压缩包按允许清单读取历史成员，并准备编译器 SDK |
| `history_settings.py` | 把旧上游配置模板转换为目标配置，不接触玩家配置 |
| `archived_menu.py` | 重建仅作展示/设置用的历史菜单配置，不加载旧浏览器 |
| `migration_inputs.py` | 从固定提交的公开迁移仓库构建历史兼容组件与客户端模板 |
| `migration_ports.py` | 用锁定外部源码重建其他 1.21.1 迁移产物 |
| `core_profiles.py` | 从锁定上游压缩包生成 C6C 两组 Mixin 选择 |
| `scarecrow.py` | 通过上游 Cookery 导出的类重建历史稻草人保护组件 |
| `map_chain.py` | 重建两个 RC3 MapSyncer 目标和可选迁移组件 |
| `map-zip/` | 地图压缩/合并相关的单个 Java 工具与说明 |

## 可选组件构建器

这些模块只在对应命令行开关或外部输入可用时运行；缺失时在 `coverage.json` 中
留下可审计的缺口，而不是悄悄生成替代文件。

| 文件 | 触发条件与产物 |
| --- | --- |
| `cardboard.py` | 提供 Fluid Logistics 1.2.0 原件时恢复旧纸板兼容 |
| `codec_rebuild.py` | 有 `--codec-sdk` 时重建 ZstdNet 历史容器并生成 E31 兼容组件 |
| `courier.py` | 缓存中有原始 Create More Package Couriers 2.3.0 时重建条件配方 |
| `dh_budget.py` | 可选桌面测试辅助：调整/还原 DH 预算配置（独立工具） |
| `dh_pass.py` | 提供 `--pass-sdk` 与 0.0.8 历史输入时复编 DH/Iris B10 兼容层 |
| `draw_map_markers.py` | 编码本项目三枚原创方向标记为原版地图 sprite |
| `guards.py` | 用 `--guard-sdk` 重建五个共享保护 JAR 与可选 carrier |
| `menu_assets.py` | 提供 `--menu-art` 时用 12 张授权原图重建历史菜单 JAR |
| `menu_themes.py` | 用外部 FancyMenu 原件和 SDK 导出历史主题默认值 |
| `painting.py` | 用固定的 ImmersivePaintings 源码与 SDK 构建画框客户端/服务端 |
| `search_isolation.py` | 从七个公开 Java 源重建历史客户端搜索隔离组件 |
| `shared_fixes.py` | 从外部原件构建四个双端共享覆盖并保留声明 |
| `storage_defaults.py` | 从公开 MIT 模块渲染 RC3 存储默认配置 |
| `townscape_client.py` | 用锁定 WinRAR 处理 Yuushya 客户端语言流的本地重建 |
| `trueuuid_build.py` | 用 JDK 17 协议层与锁定 SDK 编译外部 TrueUUID 1.2.1 源 |
| `verified_overlays.py` | 对锁定输入做本地归档变换并保留对应 notice |
| `workpoint.py` | 复现共享 1.1.0 餐厅工作点兼容组件 |
| `guards.py`、`build.py` 内的 `build_optional` 函数 | `build_dummy`、`build_books`、`build_extra`、`build_mobile`、`build_server_resources` 等把外部构建结果回填到 `available` 摘要表 |

## Java 辅助源码

`ExportThemes.java`、`GuardDeflate.java`、`LocalPng.java` 和 `map-zip/` 中的 Java
文件是构建期临时工具（导出 FancyMenu 主题、压缩保护 JAR、编码 PNG、合成地图 ZIP），
不是游戏运行时模组。其编译与调用均只针对仓库外的临时目录。

## 阅读顺序建议

1. `build.py` 顶部的 `build()` 与 `assemble()`，理解总体流程；
2. 与你的目标相关的可选模块（例如客户端文本/覆盖见 `tools/`，服务端覆盖见
   `server-overlays` 对应的构建器）；
3. 需要追溯某个文件时，查 `client.json` 中该路径对应的配方，再查上表对应的模块。

返回[重建总览](../README.md)或[项目结构](../../docs/PROJECT-STRUCTURE.md)。
