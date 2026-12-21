# 沉浸画框 0.7.15 原色导入

独立客户端源码补丁。目标为 Minecraft 1.21.1、NeoForge 21.1.248。基线源码为 [本仓画框模块](../immersivepaintings--1.21.1-neoforge)，原导入提交 `0d407af721a4ebbe1beb115c594ac0709741fa51`。以 GPL-3.0-only 及基线中的第三方许可和归属为准。

`original-colors.patch` 按仓库根目录的基线路径书写。它可在独立源码目录使用 `git apply --check --ignore-space-change` 先校验。本模块独立留档，不覆盖现用源码基线。构建环境使用原 JAR、匹配的 NeoForge 及其运行 SDK。按补丁重编相关类，合并 `translations.json` 的两个语言资源，并确认其它 JAR 条目及许可文件的字节保持一致。

| 工件 | SHA-256 |
| --- | --- |
| 原客户端及服务端 JAR | `85f150180f5d8b8a08e5e076d328db3e8a0d275571172d8531d9db16e061506b` |
| 验过的客户端隔离 JAR | `f0bd9e6eb3ee53cc64aed43a0fbf0a4c863ba9312e904d1c6b6664a1b957636d` |

296 模组客户端上的中文导入、第二玩家空缓存同步和专用服重启后新实例重连均逐 RGBA 像素通过。服务端仍使用原画框 JAR，保存的 PNG 重启前后均为 109,053 字节，SHA-256 相同。默认导入和涂鸦沿用既有玩法。隔离验收的画框客户端是供后续组合的候选，现用包仍使用原 JAR。
