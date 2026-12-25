# 3.4.3 服务端部署记录

- 生产主机：`minecraft`（Debian 13，systemd 原生 Java 服务，非 Docker）。
- 服务：`motiquies.service` 与 `motiquies-frpc-1/2/3/4/voice/alioth` 全部 active。
- 维护脚本统一放在 `/home/opencode/scripts/`：`motiquies-status.sh`、`motiquies-health.sh`、`motiquies-backup.sh`、`motiquies-deploy-mod.sh`、`motiquies-rollback-mod.sh` 和公共 `motiquies-common.sh`。本次同步更新了脚本副本：健康检查与状态检查改为核对 `gammazone-1.2.0.jar`，并确认 `gammazone-1.0.1.jar`、`gammazone-1.0.0.jar` 不再存在；部署脚本的示例参数同步为 3.4.3 升级。

## 上线步骤

1. 按 `motiquies-deploy-mod.sh` 流程执行：RCON `list` 确认 0 人在线，执行 `save-all flush` 后正常停服。
2. 在停机状态完成完整备份：
   - 目录：`/srv/motiquies/backups/release-3.4.3-20261225T0346Z`（约 19G；备份后磁盘 101G 已用、231G 可用，共 345G）。
   - 世界：48,708 个文件，40,186,345,494 bytes；`world.tar.zst` 19,233,379,091 bytes，SHA-256 `a36731087023d2c5f7a4a3b5b920a8323b5f4d047264ccc00c26e42d3507c572`。
   - 服务文件：`server-files.tar.zst` 890,394,917 bytes，SHA-256 `0e3509b1c161079cc256427c2abdac3154ff4134bce7fd3e1f240ae604aa15fa`。
   - 备份保留 `changed-mods/gammazone-1.0.1.jar`（183,696 bytes）、`manifest.txt`（含两个归档的 SHA-256、`world_files=48708`、`mods_jars=269`）与 `deployed.txt`。
3. 移除 `mods/gammazone-1.0.1.jar`，安装 `mods/gammazone-1.2.0.jar`（`minecraft:minecraft`、`0644`，207,051 bytes，SHA-256 `e37df990c2f64f4ad0923491bb286d3565a4ab2981164e33adae548804bebd28`），保留 `voicechat-neoforge-1.21.1-2.6.21.jar` 及现有语音配置。
4. 启动 `motiquies.service`，显式启动全部六个 FRP 单元，等待 RCON、端口和启动完成，再运行健康检查；部署脚本输出 `DEPLOY OK`。

## 验收结果

- `motiquies-health.sh` 返回 `HEALTH OK`。
- RCON 响应正常，`0 of a max of 20 players online`；TCP 25565、TCP 25575、UDP 26341 均监听。
- `motiquies.service` 与六个 FRP 单元全部 active；`motiquies.service` 于 2026-12-25 11:48:40 CST 启动（MainPID 159702）。
- 日志确认加载 `Gamma Zone 1.2.0` 与 `Simple Voice Chat 1.21.1-2.6.21`，并记录 `Done (7.931s)`。
- 服务端 `mods/gammazone-1.2.0.jar` 的 SHA-256 与发布输入一致；`mods/gammazone-1.0.1.jar` 与 `mods/gammazone-1.0.0.jar` 均不存在。
- 隔离服务端与 3.4.3 客户端联机验收见[来源与验收记录](RELEASE-3.4.3-SOURCES.md#隔离联机验收)。

## 回滚

1. `printf 'list\n' | sudo -u mcconsole /home/mcconsole/rcon-connect.sh` 确认无人。
2. `sudo /home/opencode/scripts/motiquies-rollback-mod.sh --backup /srv/motiquies/backups/release-3.4.3-20261225T0346Z`（或当前 `latest`）。
3. 脚本会读取 `deployed.txt`，移除 `mods/gammazone-1.2.0.jar`，恢复 `changed-mods/gammazone-1.0.1.jar`，启动服务并校验 RCON、FRP 与端口。

## 发布核对

- GitHub Release [`v3.4.3`](https://github.com/Motiquies/Motiquies-web/releases/tag/v3.4.3) 的 6 个资产（标准包、便携包、更新器包及各自 SHA-256）已发布，API 摘要与本地一致。
- 中国线路 OpenList `/对外/独家资源/MC服务器客户端/` 已补齐 3.4.3 的两个 ZIP 与两个 `.sha256`；从公开 `322142.xyz` 链接完整下载两个 ZIP 与校验文件，SHA-256 分别与发布值一致。
- 官网提交 `6335b68882d7c1aaa553feb49d14af4c8a64d5f1` 已由 GitHub Actions 部署成功（首次部署因官网主机临时空间不足失败，清理本次 OpenList 下载临时副本后重跑通过）；`motiquies.yuchan.moe` 与 `mc.yzstu.top` 均返回该提交的 `deploy-version.txt`，下载页、首页统计、页脚/说明脚本版本、模组目录与帮助页均已核对为 3.4.3。
- 官网 `/downloads/` 的 `Motiquies-3.4.3-CurseForge.zip` 增量载体与三份 3.4.3 相关更新清单已在两个域名完成全文回读校验，3.4.2 载体保持未动。
