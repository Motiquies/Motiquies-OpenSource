# 3.4.3 双端文件与源码核对

3.4.3 在 3.4.2 基础上只更新 Gamma Zone 到 1.2.0。客户端标准包仍内置 307 个 JAR，启动器按清单另取 DnDesires 1 项，共 308 个模组条目；服务器保留现有 Simple Voice Chat 2.6.21，只替换 Gamma Zone。更新后的 Gamma Zone JAR 在客户端与服务端逐字节相同。

| 文件 | 固定来源 | 大小（bytes） | SHA-256 | 许可 |
| --- | --- | ---: | --- | --- |
| `gammazone-1.2.0.jar` | [Gamma Zone 固定提交 `7116f6974a728618be94af96b963a4e7dbf871a4eafcb467be816ecec01791af` 的 dist](https://github.com/zfwear/Gamma-Zone-Minecraft/tree/7116f6974a728618be94af96b963a4e7dbf871a4eafcb467be816ecec01791af/dist) | 207,051 | `e37df990c2f64f4ad0923491bb286d3565a4ab2981164e33adae548804bebd28` | MIT + NO CLAUDE License（`LicenseRef-MITNC-1.0`） |
| `voicechat-neoforge-1.21.1-2.6.21.jar` | [Simple Voice Chat 官方 Modrinth 版本 `dbzBkplC`](https://modrinth.com/plugin/simple-voice-chat/version/dbzBkplC) | 4,913,870 | `901c4917960ce975cecc9a39c15d32c22beabc23ed3c36f0ce75df5a6cdd9366` | 随 JAR 的 `neoforge.mods.toml` 声明 All rights reserved |

## 固定输入

- Gamma Zone 许可证文件取自上固定提交根目录的 `LICENSE`（5,166 bytes，SHA-256 `97b2d01eb45b54980cc66ec05b31d82d83471465bcb6872249ed9fa606223495`），包内命名为 `licenses/gammazone-1.2.0-LICENSE.txt`。
- Simple Voice Chat 2.6.21 保持不变，仍为 3.4.2 使用的官方 JAR（SHA-256 `901c4917960ce975cecc9a39c15d32c22beabc23ed3c36f0ce75df5a6cdd9366`）。未修改 JAR 随包，署名见 `licenses/Simple-Voice-Chat-NOTICE.txt`。
- 菜单 JAR 为 `motiquies-menus-0.2.11.jar`，由 3.4.2 菜单基线（SHA-256 `20b1cd20c0f166223e20c2a6a38a8aa47e185a5f14d2d345c130c3d2554e51f4`）重新编译 3.4.3 版本标识、窗口标题与更新确认映射，发布 JAR SHA-256 为 `dd8fbdbb9923fe0d55a8c480efa43dbfa228266b51cb8c0908829da197ab109b`。更新器 JAR 沿用 3.4.1 已发布的 3.4.x 兼容版本（SHA-256 `4a6fabcbbc91c1292cfe5c42e63edb2028c222eaf78dd93a569bb8181d257be9`）。
- 标准包 SHA-256 为 `53095f67e5a9f7f101bbc8047ab83e10c5436390d9adbfad65c78b18e31840b2`（725,113,109 bytes）；便携包 SHA-256 为 `73e2917525e13e6a5b2fa9857ca62129fb858f1c6bbe4f219f89eb986dd5aa6a`（754,252,265 bytes）。构建基线为 3.4.2 正式双包（SHA-256 `8ce297fa6065e1b69946ab7cd6280e5b6585aa7070c159c4145f73e00a29db19` 与 `91721029a63797e3936e3e75c9df8468eaa169a4462d53eed067d709027ce139`）。

## 更新器与默认配置

- 3.4.1 客户端已使用支持 `3.4.x` 的更新器。RC10 更新清单现在指向 `3.4.3`，3.4.2 更新清单指向 `3.4.3`，`Motiquies-3.4.3-update.txt` 为终端清单；增量载体只包含 Gamma Zone、菜单、Simple Voice Chat 与许可证变动所需文件。
- RC3 至 RC9 的清单保持指向 `3.4.0-RC10`（3.4.1 兼容载体），随后由 RC10 清单继续升级到 3.4.3；3.4.1 共用 RC10 清单，3.4.2 从自己的清单直接升级到 3.4.3。旧启动组件和文件白名单不变。
- 3.4.3 发布包未新增或修改默认配置文件，沿用 3.4.2 的 Voice Chat 设置：新装客户端默认 `onboarding_finished=false`、`microphone_activation_type=VOICE`，并在 `configureddefaults/options.txt` 中固定无冲突键位：语音菜单 F9、按住说话 F1、静音 F12、语音组 F6、关闭语音 keypad 6、隐藏图标 keypad 7。升级实例保留原有个人设置与键位。

## 隔离联机验收

- 在隔离目录使用 269 个服务端 JAR（含 Gamma Zone 1.2.0 与 Simple Voice Chat 2.6.21）启动新建世界，服务器日志确认两个模组加载并达到 `Done`。
- 由 3.4.3 标准包文件组成的隔离客户端（308 个模组条目）连接本机隔离服，玩家 `MQJoinQA343` 成功加入世界；日志记录 `joined the game`，随后语音模组记录密钥请求/发送并确认 `successfully connected to voice chat`。断开后服务器正常停止，隔离世界完成保存。
- 生产世界、生产玩家数据和绑定库未参与本项隔离验收。
