# 3.4.1 双端构建入口

[六项发布摘要和成员差异](../../../registry/release-3.4.1-split-builds.json)来自正式客户端 ZIP 和实际部署的游戏容器。两端同名的 JAR 按各自摘要放入构建目录。

| 模组 | 客户端来源 | 服务端构建入口 |
| --- | --- | --- |
| Create Dragons Plus | 锁定的 1.11.4 作者原件 | [六项数据映射调整](../../../mirrors/Motiquies-OpenSource/modules/server-overlays/create-dragons-plus-server-resources/README.md) |
| Kaleidoscope Nether | 锁定的 1.1.2 作者原件 | [可选掉落注册表调整](../../../mirrors/Motiquies-OpenSource/modules/server-overlays/kaleidoscope-nether-server-resources/README.md) |
| Yuushya | 先做 Patchouli 兼容，再运行公开复建器的 `--yuushya-winrar` 语言步骤 | [Patchouli 资源构建](../../../mirrors/Motiquies-OpenSource/modules/server-overlays/yuushya-patchouli-safe/README.md)，保留作者原版中英文声明 |
| Tom Storage | 锁定的 3.4.1 客户端基线和[规范性能源码](../../../modules/neoforge-1.21.1/tom-storage-performance-runtime-source/README.md) | `build-tom-341-server.py` 应用 `tom-production-cache.patch`，仅重编 `PlatformInventoryAccess` 及其内部类 |
| TrueUUID | [公开复建入口](../../../mirrors/Motiquies-OpenSource/rebuild/from-upstream/README.md)的 `--protocol-jdk` 及 `--uuid-sdk` | `build-trueuuid-341-server.py` 应用私库已有的 `archive/rc4c-handoff/next52/auth.patch` |
| XiyusLogin | 锁定的迁移版客户端基线和[原移植源码](../../../archive/migration-baseline/projects/ports/xiyuslogin-migration) | [登录提醒构建](../../../archive/rc4c-handoff/premium-reminder/build.py)，`--jdk` 传 JDK 的 bin 目录 |

Tom 的 `--source` 指向规范性能源码里的 `src/main/java/com/tom/storagemod/inventory/PlatformInventoryAccess.java`。`--sdk` 使用 NeoForge 21.1.248 的平铺编译依赖，加载已应用 NeoForge 的 `neoforge-21.1.248-client.jar`，SHA-256 为 `01ba27020f208050884661ff393be3c392e02853d91825f9d5f1bb694282e83b`。用 `--patch tom-production-cache.patch` 和 Temurin 21.0.10+7 的 `javac` 构建。

TrueUUID 的 `--source` 指向 `archive/migration-baseline/projects/ports/trueuuid-login-proxy-fix/platform/neoforge/common/src/main/java/cn/alini/trueuuid`。`--base` 和 `--login` 使用正式客户端基线，`--netty` 指向锁定的 `netty-transport-4.1.97.Final.jar`。此构建只处理源码和 JAR，不读取登录数据库、会话或玩家文件。

使用 `verify-341-split-builds.py --lock <锁文件> --client-mods <客户端 mods> --server-mods <服务端 mods>` 对照整个 ZIP 和归档成员。三个资源型构建都达到整包 SHA-256 一致。Tom、TrueUUID、XiyusLogin 的服务端分别有 516、111、32 个非目录成员与生产 JAR 一致，归档容器元数据仍有差异。
