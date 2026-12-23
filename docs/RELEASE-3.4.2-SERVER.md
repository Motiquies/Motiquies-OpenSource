# 3.4.2 服务端部署记录

- 生产主机：`minecraft`（Debian 13，systemd 原生 Java 服务，非 Docker）。
- 服务：`motiquies.service` 与 `motiquies-frpc-1/2/3/4/voice/alioth` 全部 active。
- 维护脚本统一放在 `/home/opencode/scripts/`：`motiquies-status.sh`、`motiquies-health.sh`、`motiquies-backup.sh`、`motiquies-deploy-mod.sh`、`motiquies-rollback-mod.sh` 和公共 `motiquies-common.sh`。

## 上线步骤

1. RCON `list` 确认 0 人在线，执行 `save-all flush` 后正常停服。
2. 用 `motiquies-backup.sh` 在停机状态完成完整备份：
   - 目录：`/srv/motiquies/backups/release-20261223T064710Z`
   - 世界：48,649 个文件，40,063,806,582 bytes；`world.tar.zst` 19,112,702,079 bytes。
   - 服务文件：`server-files.tar.zst` 887,366,263 bytes。
   - 备份同时保留 `changed-mods/gammazone-1.0.0.jar`、`manifest.txt`（含两个归档的 SHA-256）与 `deployed.txt`。
3. 替换 `mods/gammazone-1.0.0.jar` 为 `gammazone-1.0.1.jar`（`minecraft:minecraft`、`0644`），保留 `voicechat-neoforge-1.21.1-2.6.21.jar` 及现有语音配置。
4. 启动 `motiquies.service`，显式启动全部 FRP 单元，等待 RCON、端口和启动完成，再运行健康检查。
5. 首次自动部署因脚本未显式拉起 FRP 单元而回退，已修正脚本并重新完成上述流程；回退期间生产服务恢复正常，未改动世界。

## 验收结果

- `motiquies-health.sh` 返回 `HEALTH OK`。
- RCON 响应正常；TCP 25565、TCP 25575、UDP 26341 均监听。
- `motiquies.service` 及六个 FRP 单元全部 active。
- 日志确认加载 `Gamma Zone 1.0.1` 与 `Simple Voice Chat 1.21.1-2.6.21`；语音服务启动于 `0.0.0.0:26341`，`Voice host is 'frp-web.com:62822'`。
- 服务端 `mods/gammazone-1.0.1.jar` 与 `mods/voicechat-neoforge-1.21.1-2.6.21.jar` 的 SHA-256 分别与发布输入一致。
- 3.4.2 客户端独立启动验收通过：配置生成 `onboarding_finished=false`、`microphone_activation_type=VOICE`，默认键位为 F9/F1/F12/F6/keypad 6/keypad 7；客户端成功连接生产入口并在绑定提示处断开（未绑定测试名）。
- 隔离服务端与 3.4.2 客户端联机验收见[来源与验收记录](RELEASE-3.4.2-SOURCES.md#隔离联机验收)。

## 回滚

1. `printf 'list\n' | sudo -u mcconsole /home/mcconsole/rcon-connect.sh` 确认无人。
2. `sudo /home/opencode/scripts/motiquies-rollback-mod.sh --backup /srv/motiquies/backups/release-20261223T064710Z`（或当前 `latest`）。
3. 脚本会恢复 `changed-mods/gammazone-1.0.0.jar`、移除新 JAR、启动服务并校验 RCON、FRP 与端口。

## 发布核对

- GitHub Release [`v3.4.2`](https://github.com/Motiquies/Motiquies-web/releases/tag/v3.4.2) 的 6 个资产（标准包、便携包、更新器包及各自 SHA-256）已发布，API 摘要与本地一致。
- 中国线路镜像 `/对外/独家资源/MC服务器客户端/` 已补充两个 ZIP 与校验文件；从公开 `322142.xyz` 链接完整下载两个 ZIP，SHA-256 分别与发布值一致。
- 官网提交 `578c7d3188ba3c6982f4b2c5f9cc3d7ae344ba10` 已由 GitHub Actions 部署成功；`motiquies.yuchan.moe` 与 `mc.yzstu.top` 均返回该提交的 `deploy-version.txt`，下载页、首页统计、页脚版本、模组目录和语音问答均已核对为 3.4.2。
- 官网 `/downloads/` 的 `Motiquies-3.4.2-CurseForge.zip`（增量载体）与两份 3.4.2 更新清单已在两个域名完成字节范围或全文回读。
