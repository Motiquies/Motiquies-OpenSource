# Motiquies 3.4.1 构建与验收

3.4.1 沿用 Minecraft 1.21.1、NeoForge 21.1.248、Java 21。Karin Tea 与 Gamma Zone 同时加入服务端及 Motiquies 客户端。两者保留上游仓库和许可证。

| 文件 | 固定来源 | SHA-256 |
| --- | --- | --- |
| `karintea-1.21.1-1.0.0.jar` | [Karin Tea v1.0.0 的发布附件](https://github.com/Karuha-4B6172/karintea/releases/tag/v1.0.0) | `388621308786eaaf9fa9e6236842224997cba668c10408fe0318577fd2b2759f` |
| `gammazone-1.0.0.jar` | [Gamma Zone 固定提交的 dist 目录](https://github.com/zfwear/Gamma-Zone-Minecraft/tree/182a081f26fae080207b0aacf4fe6d0dc18c4ea56df2f998e7d04fb3e7321004/dist) | `b60b7e8080774a524c3f64ec439783f5e4817a43cce25bfe553e928713a610c8` |

从两个来源获取许可证，在输入目录分别命名为 `karintea-1.21.1-1.0.0-LICENSE.txt` 和 `gammazone-1.0.0-LICENSE.txt`，与 JAR 同放。标准包和便携包以 3.4.0 现行双包及对应的 SHA-256 文件为基线。构建入口是 `tools/releases/build-motiquies-3.4.1.py`。用 `--help` 查看参数。主菜单源路径为 `archive/rc4c-handoff/next54/src`，更新器源路径为 `modules/rc3/updater/src/org/motiquies/update/Boot.java`。SDK 和 JDK 21 在仓库外按 [3.4.1 双端重建入口](../rebuild/stable-3.4.1/README.md) 准备，发布输出同样放在仓库外。

玩家看到 3.4.1，旧更新器兼容通道使用 `3.4.0-RC9`。在新装包中，更新器启动组件接受 `3.4.x` 和同一维护线内的 `RC` 版本，沿用原签名公钥、文件白名单和回退事务。旧启动组件保护自己的文件，不通过旧增量事务替换。3.4.0 用户走增量可取得 3.4.1 游戏内容，取得新版启动组件需使用新版整合包或在退出游戏后由可信的安装器更新。

隔离服务端以当前 267 个 JAR 加入两项新模组完成启动与正常退出。基础两模组组合亦已独立启停。客户端两种 ZIP 的结构、版本及内嵌标准包 SHA-256 已核对。回环升级验收覆盖原版和新版启动组件、拒绝损坏签名、更新开关、失败回退、重试确认及自定义模组配置留存。生产切换和下载发布状态以运维回执为准。

[服务端容量基线](SERVER-HARDWARE-3.4.1.md)

## 上线回执

生产游戏容器在无人时正常停服，核对世界恢复点的 48,404 个文件及关键文件 SHA-256 后，加入两个与客户端逐字节相同的模组。重启后服务响应在线查询，原重启策略恢复。3.4.1 正式包、校验文件和独立更新器包已发布。现行 3.4.0 更新器对正式签名清单的实际升级已通过。

[3.4.1 正式发布（官网）](https://github.com/Motiquies/Motiquies-web/releases/tag/v3.4.1) · [3.4.1 客户端包镜像（公开源码仓库 Release）](https://github.com/Motiquies/Motiquies-OpenSource/releases/tag/modpack-3.4.1)

## 历史客户端的更新器迁移

RC3、RC4、RC4A、RC4B、RC4C、3.4.0 和已增量升级的 3.4.1 共用迁移目标 `3.4.0-RC10`，玩家仍看到 3.4.1。增量更新器的原签名和文件白名单保持不变。更新器 JAR 不在增量事务操作表中。事务包内含已发布的 3.4.1 更新器，由主菜单确认更新并在后续启动结算成功后安排迁移。Windows 在正常退出后由独立 Java 进程替换，其他平台在退出阶段原子替换。迁移核对两个官方旧构建和新版 SHA-256，共用更新锁，备份原件，并遵守自动更新开关和失败回退保护。个性化文件、附加模组和历史更新记录均保留。

维护、验收和发布入口位于 `tools/releases/updater-bootstrap-migration`。使用 `build.py` 从正式 3.4.1 包、已发布菜单来源和 Java 21 SDK 构建；`plans.py` 接受每条历史线的正式标准包与已锁定依赖；`verify_worker.py` 和 `verify_plans.py` 分别检查关闭后替换和增量事务。`verify_plans.py --live` 改用原版更新器及正式 HTTPS 下载线。发布工具默认仅预置载体，开启 `--activate` 后才切换已签名清单并备份旧清单。私钥及运维连接配置位于仓库外。发布制品及绝对工作路径不进入本仓库。

迁移构建的 `--menu-source` 可直接使用 `archive/rc4c-handoff/next54/src`。已用 GitHub 干净检出复编，编译类、独立更新器和工作进程内的文件内容与线上载体相同。归档时间戳会改变 JAR 的整体摘要。

[3.4.1 双端文件与源码核对](RELEASE-3.4.1-SOURCES.md)

MuMu Android 12 测试机已用系统内 Java 21、Zalith 实例文件系统及线上签名完成 RC4C 隔离夹具回归。验证真实远端增量、客户端回执代码、退出时替换 JAR、原件备份，以及合成存档、JEI、地图和选项字节保持。测试调用客户端组件与退出钩子。
