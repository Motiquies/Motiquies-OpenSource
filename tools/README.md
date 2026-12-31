# 工具脚本

本目录包含公开重建流程的入口脚本、发布工具和检查工具。所有脚本都不启动
Minecraft、不访问生产服务器、不自动下载第三方输入；需要的外部文件由操作者
在命令行中提供，输出目录应位于仓库之外。

运行环境：Python 3.14（Windows/Linux 均可），涉及 Java 的步骤需要 JDK 21；
TrueUUID 协议层另需 JDK 17。部分脚本会从仓库根目录读取锁文件，建议在仓库根
目录执行 `python -B tools/<script>.py`。

## 视频制作

[视频工作室](video-studio/README.md) 包含入门教程、Never Say Goodbye V23、海滨 V8 和 Spell 剪辑程序。视频工具使用独立的 Python 3.12 环境。素材、音乐和字体由制作方在库外保管。

## 当前客户端

3.5.1 使用 [release-351](releases/release-351/README.md) 复编修改的组件并打包。按[版本说明](../docs/RELEASE-3.5.1.md)核对输入、输出和运行边界。旧包恢复与增量迁移分见 [retry-350](releases/retry-350/README.md) 和 [bridge-350](releases/bridge-350/README.md)。

## 3.4.1 历史流程

| 脚本 | 作用 |
| --- | --- |
| `apply_stable_client_text.py` | 把 3.4.0/3.4.1 的稳定文本和默认配置覆盖到客户端 staging；63 份未随库分发的 Mechanomania KubeJS 文本由 `--upstream-cache` 按字节长度和 SHA-256 定位 |
| `build_stable_client_components.py` | 用锁定的 SDK 和外部原件复编 13 个稳定客户端 JAR（含 RC3 兼容组件、DnDesires、汉化、餐厅元数据、Frame Meter/Pacing 等），校验后放入 staging |
| `apply_341_client_overlay.py` | 应用 3.4.1 客户端覆盖层：22 份归档文本，以及 2 张 UI PNG 和 4 个资源/光影 ZIP（后 6 项由 `--external-cache` 提供） |
| `verify_341_baseline.py` | 只读核对 3.4.1 生产服务端 54 项缺口文件；可用 `--tar` 导出字节一致的文件 |
| `rebuild_rc3.py` | 用扁平 SDK 目录编译 `modules/rc3/` 中单个组件，并检查类指纹与组件自测 |
| `publication_check.py` | 校验公开文件与 `publication-manifest.json` 一致，并检查二进制、机器路径、凭证模式和大文件 |

完整双端重建步骤见 [rebuild/stable-3.4.1/README.md](../rebuild/stable-3.4.1/README.md)。

## tools/releases/

| 路径 | 作用 |
| --- | --- |
| `build-motiquies-3.4.1.py` | 以 3.4.0 标准包/便携包为基线构建 3.4.1 发布包：更新版本字段、编译菜单 0.2.11、更新器 `Boot` 与 `boot$Module`，加入 Karin Tea 与 Gamma Zone 及其许可证 |
| `audit-motiquies-3.4.1-jars.py` | 对比发布客户端 ZIP 与只读服务端模组清单，输出逐文件关系与复核来源 |
| `mapsync-server-directory-scan/` | 从锁定 MapSyncer 1.0.4beta2 源码应用目录扫描修复并重编 `RegionFiles` |
| `side-builds-3.4.1/` | 双端分端构建与核对：`compare-341-staging.py`（客户端/服务端 staging 对账）、`verify-341-split-builds.py`、Tom Storage 与 TrueUUID 服务端构建脚本，以及 `tom-production-cache.patch` |
| `updater-bootstrap-migration/` | 3.4.1 更新器启动组件迁移：生成差分载体/更新计划、发布切换、计划/Worker/Android 验证脚本；每个脚本顶部有功能说明 |

## tools/sdk-reproduction/

用于在两台全新的 GitHub 托管 Windows 机器上复现 SDK 的独立配方与校验脚本。
它不是日常游戏构建的一部分；具体输入锁、运行方式与只读边界见该目录
[README.md](sdk-reproduction/README.md)。

## 修改脚本时

- 保持“输出必须在仓库外”“拒绝错误输入”“先验摘要再构建”的约束。
- 不要为了通过检查而放宽哈希比较、路径包含检查或清单校验。
- 只改注释或格式时，确认不改变校验逻辑、文件遍历顺序或 ZIP 元数据。
- 修改公开源码后运行：

```text
python -B -m unittest discover -s tests -v
python -B tools/publication_check.py
```

## 相关文档

- [项目结构](../docs/PROJECT-STRUCTURE.md)
- [重建引擎模块说明](../rebuild/from-upstream/MODULES.md)
- [3.4.1 双端重建](../rebuild/stable-3.4.1/README.md)
