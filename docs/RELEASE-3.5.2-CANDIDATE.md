# Motiquies 3.5.2 正式版

[3.5.2 正式发布](https://github.com/Motiquies/Motiquies-web/releases/tag/v3.5.2) · [官网下载](https://motiquies.yuchan.moe/server-download.html#release) · [图文帮助](https://motiquies.yuchan.moe/server-help.html) · [视频教程](https://motiquies.yuchan.moe/server-guide.html) · [发布校验记录](../tools/releases/release-352/audit/release-13.json)

3.5.2 于 2027 年 1 月 2 日发布，使用构建 13。适用于 Minecraft 1.21.1、NeoForge 21.1.248 和 Java 21。中国线路的两个整包及两份校验文件均与 GitHub 备用线路一致。独立更新器及其校验文件另存于 GitHub。两条签名升级路径已在隔离实例验证，覆盖从 3.5.0 经 3.5.1 升级和从 3.5.1 直接升级。构建脚本只生成离线材料，签发和线上核对单独完成，离线回执中的 published 和 signed 仍为 false。

**为什么重启后仍显示上一版**　从旧版本升级时，引导程序可能先在一次启动中确认上一段安装。出现 confirmed 3.5.1 且没有新的 pending 时，正常退出，重开同一实例才会检查下一段。旧启动器名称或原有窗口标题可能保留。看游戏主菜单和同一实例的更新记录。若出现失败提示，先看[第 13 集](https://motiquies.yuchan.moe/server-guide.html#13)留存并脱敏日志，再按提示重试。勿清空游戏目录或删除回退资料。

**界面**　[DH 按钮](../tools/releases/release-352/overlays/DhOptionsIconMixin.java)沿用原点击回调，图标跟随菜单明暗主题，窄屏切换到右上角。[八组布局](../tools/releases/release-352/audit/dh-13.json)覆盖临界宽度、多个界面比例及主题切换。Jade Liquid 默认关闭，可以手动开启。


## 从哪里改

| 范围 | 维护入口 | 核对重点 |
| --- | --- | --- |
| 标准包、便携版和差分 | [打包工程](../tools/releases/release-352/README.md) · [输入锁](../tools/releases/release-352/inputs.lock.json) | 以已发布的 3.5.1 为基础。安装后 314 个模组，312 个随标准包提供，另 2 个由启动器从作者处取得。 |
| 界面与语音 | [菜单补丁](../tools/releases/release-352/overlays) · [变动清单](../tools/releases/release-352/audit/changes.txt) | 「直接输入地址」回到中间。V 打开语音菜单，F1 按住说话。保留用户的按键、音量和设备选择。 |
| Jade Liquid | [上游与本服补丁](../tools/releases/release-352/jade/README.md) · [上游许可](../tools/releases/release-352/jade/LICENSE) | 默认关闭，保留 Jade 原有提示和血量样式。玩家从 Jade 设置手动开关。保留 zfwear 署名。 |
| 更新与恢复 | [等待时间](../tools/releases/release-352/timeouts) · [旧暂停判定](../tools/releases/release-352/repair) · [独立更新器](../tools/releases/release-352/updater-only/README.md) | 连接 8 秒，单次读取 15 秒，整批下载共用 180 秒。第一次获取新版本仍由旧程序执行。主动关闭、未完成和无法证明已过期的暂停全部保留。 |
| 服务端 | [按玩家计次](../tools/releases/release-352/spell/README.md) · [食物品质正式版](../tools/releases/release-351/README.md) | 两项独立。品质组件沿用 3.5.1 正式产物。施法补丁仅在服务端加载。 |

## 验证边界

[构建清单](../tools/releases/release-352/audit/client.json) 和 [复编对照](../tools/releases/release-352/audit/rebuild-13.json) 分开记录构建输出与复编结果。构建需要历史包、锁定的作者依赖、JDK、SDK 与历史索引。源码仓库不提供这些外部原件、游戏目录、密钥、完整存档和私人数据。

| 文件 | SHA-256 |
| --- | --- |
| Motiquies-3.5.2-CurseForge.zip | `eb92458b5cbe22c3d1975e850cff94d49b6da56bd73325efddf9bbf92ffd4df3` |
| Motiquies-3.5.2-PCL2-portable.zip | `3853299a5f434ac9689b15984d406daeec81d4f1bc84b4a3822c5144c2a2312f` |
| 从 3.5.1 升级的差分 ZIP | `76afe5a3b65b116b98d7ea9b9900100a83371fc495855789292f1b94724c833b` |

构建 13 通过标准包、便携包、独立更新器、更新事务和服务端双客户端联机核对。增量包与完整标准包同名，大小和哈希不同。HMCL、Zalith 模拟器内的 Jade 开关、PCL 便携版脚本及恢复流程的早期实测采用[构建 12](../tools/releases/release-352/audit/client-12.json)。[历史复编](../tools/releases/release-352/audit/rebuild-12.json)留作比对。未在实体 ARM 手机上复测构建 13。语音验证使用合成信号。公库收录已审阅的代码和构建输入说明，完整服务端的运行环境与受限资料仍由团队维护。

[返回维护索引](../README.md) · [上一版说明](RELEASE-3.5.1.md)
