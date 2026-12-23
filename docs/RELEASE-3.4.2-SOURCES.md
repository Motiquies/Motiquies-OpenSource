# 3.4.2 双端文件与源码核对

3.4.2 在 3.4.1 基础上更新 Gamma Zone 并加入 Simple Voice Chat。客户端标准包内置 307 个 JAR，启动器按清单另取 DnDesires 1 项；服务器保留现有 Simple Voice Chat 2.6.21，仅替换 Gamma Zone。两份新增/更新的模组 JAR 在客户端与服务端逐字节相同。

| 文件 | 固定来源 | 大小（bytes） | SHA-256 | 许可 |
| --- | --- | ---: | --- | --- |
| `gammazone-1.0.1.jar` | [Gamma Zone 固定提交 `5cae4ec0d3381fd630374686a5e2977a59469d84d228db572c93040448ab249c` 的 dist](https://github.com/zfwear/Gamma-Zone-Minecraft/tree/5cae4ec0d3381fd630374686a5e2977a59469d84d228db572c93040448ab249c/dist) | 183,696 | `60581f2c6b24b81833aa25e4d6cdbb6a47c01d5eeb3a15f8493a01f5bd22da17` | MIT + NO CLAUDE License（`LicenseRef-MITNC-1.0`） |
| `voicechat-neoforge-1.21.1-2.6.21.jar` | [Simple Voice Chat 官方 Modrinth 版本 `dbzBkplC`](https://modrinth.com/plugin/simple-voice-chat/version/dbzBkplC) | 4,913,870 | `901c4917960ce975cecc9a39c15d32c22beabc23ed3c36f0ce75df5a6cdd9366` | 随 JAR 的 `neoforge.mods.toml` 声明 All rights reserved |

## 固定输入

- Gamma Zone 许可证文件取自上固定提交根目录的 `LICENSE`（5,254 bytes，SHA-256 `29aceb38c73720ba29e6320c509d3941986bb2a33943cf04cd15c4d43e77cceb`），包内命名为 `licenses/gammazone-1.0.1-LICENSE.txt`。
- Simple Voice Chat 官方 Modrinth 版本整包 SHA-512 为 `85b39efaab7f9b8aabd78d8a5eb80bd6964c4a3f737f6e1327d7864726e4ad1319ce51f121fb6fe2be5b3b761c51af2591b66348c4404610dc03fc458a8ea007`，SHA-1 为 `f72eff26b1156fdce12ef18c5792c48a54340142`，与本包及现服使用的文件一致。未修改 JAR 随包，署名见 `licenses/Simple-Voice-Chat-NOTICE.txt`。
- 菜单 JAR 仍为 `motiquies-menus-0.2.11.jar`，由 RC10 菜单基线重新编译 3.4.2 的版本标识、更新确认映射和 Voice Chat 默认键位修复。更新器 JAR 沿用 3.4.1 已发布的 3.4.x 兼容版本（SHA-256 `4a6fabcbbc91c1292cfe5c42e63edb2028c222eaf78dd93a569bb8181d257be9`）。
- 3.4.2 标准包 SHA-256 为 `8ce297fa6065e1b69946ab7cd6280e5b6585aa7070c159c4145f73e00a29db19`（725,088,778 bytes）；便携包 SHA-256 为 `91721029a63797e3936e3e75c9df8468eaa169a4462d53eed067d709027ce139`（754,227,918 bytes）。

## 更新器与默认配置

- 3.4.1 客户端已使用支持 `3.4.x` 的更新器。RC10 更新清单现在指向 `3.4.2`，只传输 Gamma Zone、菜单、Simple Voice Chat 和许可证变动；`Motiquies-3.4.2-update.txt` 为终端清单。
- RC3 至 RC9 的清单保持指向 `3.4.0-RC10`（3.4.1 兼容载体），随后由 RC10 清单继续升级到 3.4.2。旧启动组件和文件白名单不变。
- 新装客户端默认 `onboarding_finished=false`、`microphone_activation_type=VOICE`，并在 `configureddefaults/options.txt` 中固定无冲突键位：语音菜单 F9、按住说话 F1、静音 F12、语音组 F6、关闭语音 keypad 6、隐藏图标 keypad 7。
- 升级实例由菜单运行时的冲突修复逻辑处理；需要时可按 `source` 字段复核。

## 隔离联机验收

- 在隔离目录使用 269 个服务端 JAR（含 Gamma Zone 1.0.1 与 Simple Voice Chat 2.6.21）启动新建世界，服务器日志确认两个模组加载并达到 `Done`。
- 3.4.2 标准客户端连接本机隔离服，玩家 `MQJoinQA342` 成功加入世界；日志记录 `joined the game`，随后语音模组记录 `successfully connected to voice chat`。断开后服务器正常保存并退出，退出码为 0。
- 生产世界、生产玩家数据和绑定库未参与本项隔离验收。生产客户端启动另已验证生成 3.4.2 默认配置与键位并可连接生产入口。
