# modules/rc4/

RC4 及后续 3.4.1 产线的组件源码。这里混合了正式发布的稳定组件、性能实验版和
从自研 QA 包装 JAR 反编译恢复的 Android 兼容模块，请按各组件 README 区分状态。

| 目录 | 内容 | 构建入口 |
| --- | --- | --- |
| `dnd-legacy-core/` | 经典机械核心 0.1.1：双端物品、配方、应力/储罐等兼容逻辑 | `build.py`（由 `tools/build_stable_client_components.py` 调用） |
| `performance/` | 性能优化自选实验版 0.3.7-lab（与 `modules/rc3/mobile-lite/` 不同，不要同时加载） | `build.py --sdk <sdk> --javac <javac> --output <dir>` |
| `android-lowmemory/` | Android 低内存门控与 DH/WorldEdit Mixin 包装（反编译恢复，A 方案保留） | `build.py --sdk-root ... --java-home ... --output ...` |
| `dh-android-native/` | Android DH 原生 Zstd 加载与 Krypton 淡入淡出门控（反编译恢复） | `build.py`；原生 `.so` 由 `--native-dir` 外部提供 |
| `sable-android-qa/` | Sable Android QA 原生库加载与渲染门控（反编译恢复） | `build.py`；原生 `.so` 外部提供 |

`android-lowmemory`、`dh-android-native`、`sable-android-qa` 的源码来自 Motiquies
自研 QA JAR 的 Fernflower 反编译与最小可编译修正；每个目录的 `PROVENANCE.md`
说明反编译对象、未复制内容、限制和 A 方案保留决定。它们重新编译后的 JAR 不保证
与历史 JAR 逐字节一致；3.4.1 重建中这三个 JAR 由正式客户端发布包按清单哈希恢复，
不依赖这些恢复源码。

`modules/dnd-zh/` 是 DnDesires 汉化资源包组件，单独位于 `modules/` 根下，由稳定
组件构建脚本使用。

各目录的依赖锁、类/产物摘要和具体命令见各自 README。
返回[modules 索引](../README.md)或[项目结构](../../docs/PROJECT-STRUCTURE.md)。
