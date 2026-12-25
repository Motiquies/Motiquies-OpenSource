# Motiquies 3.4.3 构建与验收

3.4.3 沿用 Minecraft 1.21.1、NeoForge 21.1.248、Java 21。以 3.4.2 正式双包为基线，只更新 Gamma Zone 至 1.2.0（客户端与服务端同步），Simple Voice Chat 保持 2.6.21；菜单 0.2.11 同步 3.4.3 版本标识和更新确认映射。服务端只替换 Gamma Zone JAR，保留现有 Simple Voice Chat 服务端配置与语音端口。Gamma Zone 1.2.0 使用网络协议 10，服务端与客户端需同时更新才能获得完整功能，旧客户端仍可按模组的夜视/动作栏回退进服。

| 文件 | SHA-256 | 大小（bytes） |
| --- | --- | ---: |
| `Motiquies-3.4.3-CurseForge.zip` | `53095f67e5a9f7f101bbc8047ab83e10c5436390d9adbfad65c78b18e31840b2` | 725,113,109 |
| `Motiquies-3.4.3-PCL2-portable.zip` | `73e2917525e13e6a5b2fa9857ca62129fb858f1c6bbe4f219f89eb986dd5aa6a` | 754,252,265 |
| `Motiquies-Updater-3.4.3.zip` | `bd4b280257efaeb0fa1cd50072c2339e334f47df450383102112f46c526a6814` | 23,856 |

标准包与便携包以 3.4.2 正式双包及对应 SHA-256 为基线。构建入口是 [tools/releases/build-motiquies-3.4.3.py](../../tools/releases/build-motiquies-3.4.3.py)，更新载体和签名清单入口是 [tools/releases/build-delta-3.4.3.py](../../tools/releases/build-delta-3.4.3.py)。完整上游文件摘要见 [3.4.3 双端文件与源码核对](RELEASE-3.4.3-SOURCES.md)。

## 客户端

- 标准 ZIP 移除 Gamma Zone 1.0.1 JAR 与旧许可证，加入 Gamma Zone 1.2.0 JAR 及新许可证；Simple Voice Chat 2.6.21 与署名说明保持不变。
- 菜单 `motiquies-menus-0.2.11.jar` 从 3.4.2 基线重新编译，更新菜单与整合包版本标识、窗口标题，以及更新确认中的 `gammazone=1.2.0` 与 `voicechat=1.21.1-2.6.21` 校验；发布 JAR SHA-256 为 `dd8fbdbb9923fe0d55a8c480efa43dbfa228266b51cb8c0908829da197ab109b`。
- 标准 ZIP 同步更新 `.motiquies-update/current`、`manifest.json`、`kubejs/config/client.json` 和安装说明为 3.4.3；默认配置和键位沿用 3.4.2。
- 便携包内嵌同一份标准 ZIP；`install_recovery.py` 的版本、摘要、大小、下载源与实例标记同步到 3.4.3，`rc4b-sizes.json`、便携包说明与署名文件同步更新。
- 独立更新器 ZIP 沿用已发布的 3.4.x 兼容更新器 JAR（SHA-256 `4a6fabcbbc91c1292cfe5c42e63edb2028c222eaf78dd93a569bb8181d257be9`），仅更新包内 README，供需要手动恢复的旧实例使用。

## 更新器链路

- 新增 `Motiquies-3.4.3-CurseForge.zip` 增量载体（5,150,568 bytes，SHA-256 `cf5b2eca25d73cae9d41fa3f99a4f646a34924ff127a79ec53c744b79f54d27c`），承载 3.4.3 变动所需的 5 个文件：`gammazone-1.2.0.jar`、`gammazone-1.2.0-LICENSE.txt`、`motiquies-menus-0.2.11.jar`、`voicechat-neoforge-1.21.1-2.6.21.jar` 与 `Simple-Voice-Chat-NOTICE.txt`。
- `Motiquies-3.4.0-RC10-update.txt` 改为 `3.4.0-RC10 -> 3.4.3` 增量计划（SHA-256 `11d13d24d5956bb77d7e71dfd505ef899e12ff041d407a08144d4095e46f3a38`），`Motiquies-3.4.2-update.txt` 改为 `3.4.2 -> 3.4.3`（SHA-256 `18b794d4e0b82ac5fc5606af51b5b95d8db8be26375742ed963c29df0aee5be9`），新增 `Motiquies-3.4.3-update.txt` 终端清单（SHA-256 `131a661522d20571cdedcc8d19d8d042022f34574e1bd9612fbe84ab6fa6e33b`）。
- RC3 至 RC9 清单不变，仍先取得 RC10（3.4.1 兼容载体）；3.4.1 共用 RC10 清单继续升级到 3.4.3，3.4.2 直接取得 3.4.2 清单升级到 3.4.3。

隔离更新验收已用原版更新器与正式签名验证：3.4.0-RC10 与 3.4.2 两个状态应用增量后均出现 `pending=3.4.3`，旧 Gamma Zone 1.0.0/1.0.1 JAR 与许可证被移除，新文件摘要、个人 `options.txt`、JEI 收藏、自加模组与更新器 JAR 保持符合预期；新菜单确认对 `gammazone=1.0.1` 或缺少 `voicechat` 会拒绝，正确状态确认成功后结算为 3.4.3；终端清单后续启动不再改动，全新 3.4.3 状态也保持为 3.4.3。

## 服务端与发布回执

服务端部署与上线回执见 [服务端部署记录](RELEASE-3.4.3-SERVER.md)。
