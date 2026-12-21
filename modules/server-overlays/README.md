# modules/server-overlays/

对第三方模组 JAR 做可审查的资源/类覆盖或重建的工具组件。仓库不保存第三方 JAR，
只保存本项目的补丁规则、脚本、资源与锁；脚本会验证外部原件的 SHA-256 后再修改，
并把对应许可证/声明留在产物旁边。

| 目录 | 目标与说明 |
| --- | --- |
| `backport-cat-serializer/` | Content Backport 1.5 的猫序列化兼容（含上游原件声明与锁） |
| `create-dragons-plus-server-resources/` | Create Dragons Plus 1.11.4 六项数据映射调整 |
| `hotbath-registry-fix/` | Hot Bath 3.0.0 注册表修复；需要外部原件与指定提交的 `ExtraEventsRegister.java` |
| `kaleidoscope-nether-server-resources/` | Kaleidoscope Nether 1.1.2 可选掉落注册表调整 |
| `tracks-block-tag-fix/` | Create Tracks 1.0.1 方块标签修复（原许可/声明保留） |
| `worldedit-direction/` | WorldEdit 7.3.8 方向属性修复（GPL 边界另见目录内许可/说明） |
| `yuushya-patchouli-safe/` | Yuushya Townscape 2.3.0 Patchouli 安全修订；资源条款为 CC BY-NC-SA 4.0 |
| `zstdnet-production-frame-fix/` | ZstdNet 1.4.9 生产帧修复的独立容器工具与旧 producer 对照 |

`rebuild/from-upstream/build.py` 可自动调用前三个资源覆盖（`overlay_specs`），
其余通过 `shared_fixes.py` 或独立脚本构建。具体输入、整包/成员摘要和已验证范围
见各目录 README 与 `dependencies.lock.json`。

返回[modules 索引](../README.md)。
