# 发布与分端构建工具

本目录保存各版本发布工具。当前客户端使用 release-351。3.4.x 的双端构建、MapSyncer 修复和更新器迁移脚本保留在相应目录，复现历史版本时使用。构建产物写到仓库外。

## 3.5.1 客户端和更新工具

[构建与验收](release-351/README.md) · [键位和升级说明](release-351/CHANGELOG.md) · [恢复组件](retry-350/README.md)。先看版本锁和原始输入，再按说明构建标准包、便携包和增量。

## 顶层脚本

| 脚本 | 作用 |
| --- | --- |
| `build-motiquies-3.4.1.py` | 从锁定的 3.4.0 标准包与便携包构建 3.4.1 发布包：更新版本字段（`.motiquies-update/current`、客户端配置、说明/manifest 等）、用 `archive/rc4c-handoff/next54/src` 重编菜单 0.2.11、用 `modules/rc3/updater/src/.../Boot.java` 更新 updater 的 `Boot`/`Boot$Module`、加入 Karin Tea 与 Gamma Zone 及许可证，生成 `.sha256` |
| `audit-motiquies-3.4.1-jars.py` | 对比正式客户端 ZIP 与服务端只读清单，输出每个模组的双端 SHA-256、关系分类及已知复核来源 |

## `mapsync-server-directory-scan/`

从锁定 MapSyncer 1.0.4beta2 基线源码应用目录扫描修复（跳过发布过程中消失的临时
文件，保留根目录错误与权限错误），编译 `RegionFiles` 并核对输出类。输入基线
JAR/SDK 由维护者在仓库外准备；GPL-3.0 许可与说明见该目录 README。

## `side-builds-3.4.1/`

| 文件 | 作用 |
| --- | --- |
| `compare-341-staging.py` | 将 staging 与 3.4.1 客户端/服务端清单或客户端 ZIP、服务端只读盘点逐文件对比，输出 CSV |
| `verify-341-split-builds.py` | 校验六项双端分端 JAR 与 `registry/release-3.4.1-split-builds.json` 的成员/整包摘要 |
| `build-tom-341-server.py` | 用 `tom-production-cache.patch` 重编 Tom Storage `PlatformInventoryAccess` 及内部类 |
| `build-trueuuid-341-server.py` | 在锁定客户端基线源码上应用 `archive/rc4c-handoff/next52/auth.patch`，编译服务端登录兼容类 |
| `tom-production-cache.patch` | Tom Storage 服务端缓存覆盖补丁 |

## `bridge-350/`

[3.5.0 自动更新过渡版](bridge-350/README.md) 提供进度显示、退出后替换引导程序、失败重试和回退检查。只用两份已发布的标准客户端加平铺 SDK 即可在仓库外复现玩家文件。签名计划验收另需受控的外部输入。

## `motion-350/`

[3.5.0 行走测试](motion-350/README.md)保存客户端候选源码、两项地图改动、依赖锁、
离线重建与打包工具、[测量结果](motion-350/MEASUREMENTS.md)。
[离线对比页](motion-350/movement.html)可单独下载，读取正式客户端内置诊断产生的两份 CSV。
候选默认只在独立实例使用，不参与正式客户端打包或更新签发。

## `cookery-quality-350/`

[森罗下界的旧品质兼容](cookery-quality-350/README.md)包含六处受影响的调用、独立构建脚本与双端回归用例。
补丁仅面向 3.5.0 的隔离验证，不参与发布、自动更新或行走测试包组装。

## `updater-bootstrap-migration/`

3.4.1 更新器启动组件从旧版迁移到 `3.4.0-RC10` 的构建、发布计划与验证工具；
目录内 [README](updater-bootstrap-migration/README.md) 说明每个脚本。

使用前请阅读各目录说明并准备外部输入。修改脚本时遵循
[Tools 说明](../README.md)和[项目结构](../../docs/PROJECT-STRUCTURE.md)的边界约定。
