# Motiquies 3.5.1 客户端

2026-12-31 · Minecraft 1.21.1 · NeoForge 21.1.248 · Java 21

[发布文件](https://github.com/Motiquies/Motiquies-web/releases/tag/v3.5.1) · [玩家更新说明](../tools/releases/release-351/CHANGELOG.md) · [构建步骤](../tools/releases/release-351/README.md) · [输入锁](../tools/releases/release-351/inputs.lock.json)

## 下载与核对

| 文件 | 字节数 | SHA-256 |
| --- | ---: | --- |
| `Motiquies-3.5.1-CurseForge.zip` | 742611593 | `622d3f9f961adac806892b264f67ba1ada0da86141fb5982f6862d4263be90c8` |
| `Motiquies-3.5.1-PCL2-portable.zip` | 771753281 | `d228f4e47af1c91334841a7246d1324c2c8d20df7a7c31c839771518fb2e2dc8` |

标准包适用于已有兼容启动器的桌面用户和安卓用户。PCL2 便携包面向 Windows。安装后的目标清单含 313 个模组文件，其中两项由启动器从作者渠道补齐。新安装的实例名为 Motiquies。启动器会保留旧实例原名，当前版本以游戏主菜单为准。

## 修改对应的源码

| 范围 | 入口 | 验证要点 |
| --- | --- | --- |
| 键位与菜单 | [菜单改动](../tools/releases/release-351/menus) | 默认 C 缩放、右 Ctrl 趴下、X 打开已穿戴的背包、V 打开语音菜单、F1 按住说话。保留手动改键。线路列表使用「直接输入地址」。 |
| 更新与回退 | [更新器](../tools/releases/bridge-350/updater) · [重试与恢复](../tools/releases/retry-350/README.md) | 显示升级进度与剩余重启次数。失败后提供日志位置和重试入口，回退保护不会无限重启。 |
| 下界食物品质 | [兼容组件](../tools/releases/cookery-quality-350/README.md) | 检查已有食物与新食物的品质数据。客户端构建和服务端启用情况需要分开验证。 |
| 打包与验证 | [编译](../tools/releases/release-351/compile_release.py) · [打包](../tools/releases/release-351/package_release.py) · [增量检查](../tools/releases/release-351/test_feed.py) | 保留个人设置、存档、路标、JEI 记录和自装模组，并测试更新中断后的恢复。 |

## 聊天翻译

3.5.1 清单中的游戏模组是 MineAstr 0.8。独立项目的插件、模组与发行包各有自己的版本号。对接前应分别查看 [MineAstr 项目索引](https://github.com/Motiquies/MineAstr)、[AstrBot 插件](https://github.com/Motiquies/MineAstr/tree/astrbot-plugin)和 [NeoForge 模组](https://github.com/Motiquies/MineAstr/tree/minecraft-neoforge-1.21.1)。

本服的机器人优先调用 Index-Translate 在线 API 处理文字和图片，辅以 Gemma 4，可参考最近 15 条消息。模型与上下文由机器人端配置。独立插件的公开配置默认关闭游戏翻译，近期上下文为 0。自建环境需要另外配置相应的模型服务与适配，文字与图片应分开验收。客户端不包含机器人凭据。

## 验证范围

使用[受检源码](https://github.com/Motiquies/Motiquies-OpenSource/commit/26688d8d44ab16a0fd91c8c7188617ca3b685627)和版本锁指定的外部输入，从干净检出复编了菜单、更新器、恢复组件和下界食物兼容组件。两个 ZIP 与各自校验文件、恢复工具及未签名的更新资料均与发布时的构建结果一致。

桌面隔离实例覆盖了松开 C 的连续画面、背包、语音菜单、线路列表、升级、回退和恢复。安卓真机仍需单独复测。依赖中包含既有 3.5.0 发布包、历史菜单基线和 SDK。公开工具不含发布私钥。完整服务端重建和线上启用情况不在本次客户端验收范围内。

[3.4.3 历史双端重建记录](../rebuild/stable-3.4.3/README.md)保留原有基线，复现旧版本时再使用。
