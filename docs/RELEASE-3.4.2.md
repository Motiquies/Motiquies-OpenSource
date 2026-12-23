# Motiquies 3.4.2 构建与验收

3.4.2 沿用 Minecraft 1.21.1、NeoForge 21.1.248、Java 21。客户端新增 Simple Voice Chat 2.6.21，Gamma Zone 更新至 1.0.1；服务端替换 Gamma Zone JAR，保留既有 Simple Voice Chat 服务端配置。

| 文件 | SHA-256 | 大小（bytes） |
| --- | --- | ---: |
| `Motiquies-3.4.2-CurseForge.zip` | `8ce297fa6065e1b69946ab7cd6280e5b6585aa7070c159c4145f73e00a29db19` | 725,088,778 |
| `Motiquies-3.4.2-PCL2-portable.zip` | `91721029a63797e3936e3e75c9df8468eaa169a4462d53eed067d709027ce139` | 754,227,918 |
| `Motiquies-Updater-3.4.2.zip` | `b0e6c97ccdd498da4a636d87c52844ffd955d4f2558a1acd12e42408215d842e` | 23,915 |

标准包与便携包以 3.4.1 正式双包及对应 SHA-256 为基线。构建入口是 [tools/releases/build-motiquies-3.4.2.py](../../tools/releases/build-motiquies-3.4.2.py)，更新载体和签名清单入口是 [tools/releases/build-delta-3.4.2.py](../../tools/releases/build-delta-3.4.2.py)。完整上游文件摘要见 [3.4.2 双端文件与源码核对](RELEASE-3.4.2-SOURCES.md)。

## 客户端

- 标准 ZIP 替换 Gamma Zone 1.0.1 及新许可证，加入 Simple Voice Chat 2.6.21 与署名说明，更新菜单 0.2.11、`manifest.json`、窗口标题、版本标记和说明文件。
- 默认 Voice Chat 配置改为首次引导加语音激活，并在 `configureddefaults/options.txt` 中固定 F9/F1/F12/F6/keypad 6/keypad 7 键位。菜单运行时修复旧实例的默认键位冲突；旧实例若仍使用按键说话且 PTT 未绑定，会自动绑定 F1。
- 便携包内嵌同一份标准 ZIP；`install_recovery.py` 的版本、摘要、大小、下载源和实例标记同步到 3.4.2。
- 独立更新器 ZIP 包沿用已发布的 3.4.x 兼容更新器 JAR，供需要手动恢复的旧实例使用。

## 更新器链路

RC10 清单由终端清单改为 `3.4.0-RC10 -> 3.4.2` 增量计划，新增 `Motiquies-3.4.2-CurseForge.zip` 增量载体（5,127,394 bytes）和 `Motiquies-3.4.2-update.txt` 终端清单。RC3 至 RC9 清单不变，仍先取得 RC10（3.4.1 兼容载体），再在后续启动取得 3.4.2。

隔离更新验收已用原版更新器与正式签名验证：RC10 状态应用增量后，文件摘要、个人设置、自加模组和更新器 JAR 保持符合预期，新菜单确认成功后结算为 3.4.2，终端清单不再改动；缺少 `gammazone=1.0.1` 或 `voicechat=1.21.1-2.6.21` 时确认会拒绝。

## 服务端与发布回执

服务端部署与上线回执见 [服务端部署记录](RELEASE-3.4.2-SERVER.md)。
