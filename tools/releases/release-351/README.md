# Motiquies 3.5.1

[下载与更新说明](CHANGELOG.md) · [版本锁](inputs.lock.json) · [升级恢复](../retry-350/README.md) · [过渡版](../bridge-350/README.md)

目标环境为 Minecraft 1.21.1、NeoForge 21.1.248、Java 21。3.5.1 的构建从 3.5.0 的标准包和便携包开始，重新编译我们改动的部分。保留未变动的第三方模组与资源。能复现这个补丁版的前提是拥有下列经校验的输入。

## 准备输入

在仓库外新建工作目录。将 JDK 的 bin、平铺 SDK、旧包和输出目录作为绝对路径传给脚本。构建时使用 Windows、Temurin 21.0.10、CPython 3.14.6 和 zlib-ng 2.2.4。换用其他压缩实现可能出现字节差异，遇到差异先查工具链。

| 输入 | 用途 |
| --- | --- |
| [3.5.0 官方发布](https://github.com/Motiquies/Motiquies-web/releases/tag/v3.5.0) 的标准 ZIP 与 PCL2 便携 ZIP | 两个完整文件分别对应锁里的 standard350 与 portable350 |
| 从标准包提取的 overrides 目录 | 用其中的菜单、更新器、森罗厨房、森罗下界和餐厅兼容桥作为编译输入。只读取 JAR，保留原路径 |
| [3.4.3 发布](https://github.com/Motiquies/Motiquies-web/releases/tag/v3.4.3) 标准包的 overrides/mods/motiquies-menus-0.2.11.jar | 检查恢复工具对已回退实例的兼容性 |
| [平铺 SDK 锁](../bridge-350/inputs.lock.json) | 按名称和摘要提供 NeoForge 与游戏本地开发依赖 |
| 梦想与欲望 和森罗玩偶 | 安装测试需要这两个作者发布的原始文件。按 external 中的项目 ID、文件 ID、长度和 SHA-256 核验。正式包通过 manifest 引用 |
| 受信任的发布清单与引擎文件 | 仅签名路径测试需要。清单带有效时间，历史快照可能过期。密钥只留在维护者的签发环境 |

## 构建和验收

从这个目录执行。示例使用 PowerShell，变量先指向上述输入。每次输出到新目录，避免覆盖已经通过校验的产物。

```powershell
python -E -B -X utf8 compile_release.py $jdkBin $sdk $overrides350 $menu343 "$work/built"
python -E -B -X utf8 package_release.py $standard350 $portable350 "$work/built" "$work/packs"
python -E -B -X utf8 rescue.py "$work/built" "$work/tools"
$standard = "$work/packs/Motiquies-3.5.1-CurseForge.zip"
$portable = "$work/packs/Motiquies-3.5.1-PCL2-portable.zip"
python -E -B -X utf8 prepare_feed.py $standard350 $standard "$work/feed"
python -E -B -X utf8 test_portable.py $standard $portable $extras "$work/install-qa"
python -E -B -X utf8 test_feed.py $jdkBin $standard350 $standard $extras $signed $engine "$work/update-qa"
```

- 编译脚本复用过渡版引导源码、菜单的原始 JAR 和本目录的修改源码。更新恢复和下界兼容使用相邻目录中的维护源码。产物按锁内 SHA-256 核对。菜单模块内部版本保持 0.2.11，比较它时务必使用文件摘要。
- 安装测试中的 extras 指向含两个外部文件的目录。测试只执行经过核对的便携版安装检查入口，覆盖同名实例、中断恢复、已有配置和自加文件。它不操作用户的启动器。
- feed 下的 ZIP 是供更新器按范围读取的增量载荷，文件名与标准包相同。两者放在不同目录。**只把 packs 里的两个 ZIP 和两个校验文件放到公开整包下载线路。**
- 签发后，signed 目录应有 3.5.0 和 3.5.1 的两个 update.txt 与增量 ZIP，engine 单独指向对应的 Motiquies-engine 文件。签名测试用隔离实例验证故障、回退、重试、手动加恢复组件、自定义更新器、镜像与停用状态。发布时先验证引擎和载荷，再切换旧版入口。撤回时先恢复旧入口，保留已发载荷，供已开始的更新完成。
- 两个独立工具用途不同。旧版已回退且缺少重试按钮，按恢复工具说明处理。原版更新器的替换包只用于可以进入 3.5.1 的同名文件修复。个人目录、日志与备份不随公开资产分发。

## 变更位置与验证边界

- `menus/ControlPlan.java` 处理原始单键冲突，`ClientControls.java` 应用一次性迁移。C 保留缩放，TaCZ 同键趴下优先改成右 Ctrl。X 打开已穿戴的背包，V 打开语音菜单，F1 继续用于按住说话。原来占用 V 或 X 的默认动作优先改用空闲键，组合键和其他已自定义的绑定保留。修改记录写入实例的 `.motiquies-update/controls-351.tsv`。
- `menus/UpdateConfirmation.java` 在主菜单稳定后校验关键模块。更新器在再次启动确认升级后、正常退出时换入。遇到未确认或回退时保留原目录，按 [恢复说明](../retry-350/README.md) 排查。
- `package_release.py` 将新实例名固定为 Motiquies，将游戏版本、包名和更新标记保留为 3.5.1。已有实例不改名。桌面与安卓共用同一标准包。
- 客户端 313 个模组含两个启动器补齐的上游文件。相对 3.5.0，新增下界食物兼容和恢复组件，更新引导与菜单。服务端只需增加 `motiquies-nether-quality-0.1.0.jar`，不向服务端复制客户端菜单、输入或更新器。
- 回归使用临时实例。检查首次进入世界、C 松键连续帧、右 Ctrl 趴下、X 背包、V 语音、手动地址文案，再测试未确认回退后从失败页重试。桌面游戏操作、更新器测试和 Android 启动器实测分别记录。服务端实际切换前确认无人在线，保留变更前的模组清单，正常保存并停服。需要撤回时仅移出这个新增的兼容模组。

## 来源与发布

这里维护 Motiquies 自有修改。菜单使用仓库原模块的授权条款。恢复和下界兼容组件分别保留自己的许可。原游戏、加载器、其他模组、资源和启动器适用各自条款。此目录不包含安装包、游戏依赖、签发材料或玩家记录。
