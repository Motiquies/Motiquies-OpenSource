# Motiquies 3.5.1

Minecraft 1.21.1 · NeoForge 21.1.248 · Java 21

## 选一个安装包

- Windows 第一次安装，下载 **PCL2-portable.zip**，解压到新目录，双击 `Start-Motiquies.cmd`。
- 安卓或已有兼容启动器，下载 **CurseForge.zip**，保留 ZIP 原样导入。首次安装保持联网，启动器会从作者渠道下载梦想与欲望和森罗玩偶。
- 新包的实例默认名为 **Motiquies**。原实例不会改名，实际版本看游戏主菜单左下角。

## 这次更新

- C 保留缩放。原先同时触发的 TaCZ 趴下改到右 Ctrl，修复松开 C 时左侧闪过一只手。
- X 打开穿戴中的机械动力背包，V 打开语音菜单。按键通话模式下按住 F1 说话。首次启动会调整有冲突的默认键位。已有语音模式和另设的组合键会保留。
- 线路选择页的「直接连接」改为「直接输入地址」。普通进服请选一条线路，点「加入服务器」。
- 修复森罗下界食物读取品质时的兼容问题。
- 自动更新失败时显示反馈指南。出现回退保护后，先排查原因，再主动选择「重新尝试自动更新」。正常状态隐藏重试入口。新增本地启动检查记录，便于区分故障阶段。

## 已有客户端

开启自动更新的玩家正常退出，再启动原实例。过渡版请等下载、校验完成，按屏幕提示退出并再开同一个实例。不要删除旧实例或 `.motiquies-update`。另装时可从新实例的「选项 → Motiquies 数据迁移」预览和导入个人资料，确认无误再清理多余下载件。

下方还有两个独立工具，正常安装无需下载。

- **Update-Recovery** 供已回退且找不到重试入口的 3.4.3 至 3.5.0 客户端使用。先保存日志，按包内说明操作。3.5.1 已内置，请勿重复安装。
- **Updater** 只供能正常进入 3.5.1 主菜单的玩家修复原版更新器。不要用它强行跳过回退。
- 各 ZIP 对应同名 SHA-256 校验文件。[下载与帮助](https://motiquies.yuchan.moe/server-download.html)

## English

Import the standard **CurseForge.zip** using Prism Launcher or a compatible launcher. The **PCL2-portable.zip** package is for Windows. Keep the original instance and check the in-game title screen for the installed version. New instances default to **Motiquies**.

This update separates zoom (C) and prone (Right Ctrl), fixes a hand flashing on zoom release, moves the equipped backpack to X and voice settings to V, and retains F1 for push-to-talk. It also clarifies manual address entry, fixes food quality compatibility, and adds recovery guidance after an update fails.

Restart the same instance as directed. If you install separately, use the data migration option before removing obsolete downloads. The optional recovery add-on is only for rolled-back 3.4.3 through 3.5.0 installations without Retry. The updater repair archive is for working 3.5.1 installations. Read the included instructions before use.
