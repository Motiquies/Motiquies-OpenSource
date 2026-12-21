# Synaxis 面板归属 0.2.0

独立的 Motiquies 兼容模块，运行时 ID 为 `motiquies_synaxis_panel_owner`。使用 Minecraft 1.21.1、NeoForge 21.1.248、Synaxis 1.2.1。读取 Synaxis 的设备归属，保持实际设置面板的权限与归属一致。提供服务器管理员批量登记及选择性核对功能。

2026-12-06 已随服务端正常重启上线。隔离验证覆盖了两名玩家的面板权限、旧设备登记、Sable 组装及液压行程。之后上线的 [控制线缆 0.2.0](../synaxis-survival-wiring/README.md) 继续依赖此版本。

源代码来自已验生产件的原操作工作区。MIT 声明保留，原 Synaxis、Create、Sable 及其依赖均由操作员从仓库外提供。

```sh
python build.py --sdk <NeoForge服务端SDK> --javac <Java21的javac> --output <仓库外路径>/motiquies-synaxis-panel-owner-0.2.0.jar
```

生产 JAR 的 SHA-256 为 `b975570ad020a11fb778c1a88ff42ac168dac9194313fda24bb5bc8feb745c6b`。原构建使用 ZIP 文件时间戳，请用各条目字节对照复编产物。回滚此模块前要一起规划控制线缆、设备归属和世界数据，以任务备份或新的已验证恢复点为准。
