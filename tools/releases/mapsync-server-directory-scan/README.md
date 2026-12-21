# 现服 MapSyncer 的目录扫描修复

适用于 3.4.1 实际运行的 `mapsyncer-motiquies-hybrid-stage6i-neoforge-1.21.1.jar`，生产 SHA-256 为 `3580c5ec517ca90ccedb59e1d984df3757e76eebe3d06b5d567df7b8202d2748`。

复用 [MapSyncer 规范上游源码](../../../mirrors/Motiquies-OpenSource/modules/mapsync-hybrid-server/README.md)、其 SDK 锁和 SHA-256 为 `494940d5a2eebb3df760d91ef7342acb708ff32dc55520b90828001839feae8d` 的已登记基线。`build.py` 从基线源码应用目录扫描和取消处理改动，编译 `RegionFiles` 并检查输出类。输入的基线 JAR 与 SDK 由维护者在仓库外按锁定来源准备。使用 `build.py --help` 查看参数。

扫描跳过发布过程中刚消失的临时条目，保留根目录缺失和权限错误。已取消或断开的同步不再报告上一次操作的中断。600 次并发文件扫描测试通过。复编后逐项核对 339 个归档成员，内容与生产件全部一致。ZIP 时间戳不同会导致整包 SHA-256 不同。没有修改运行容器。

[GPL-3.0 许可证](../../../mirrors/Motiquies-OpenSource/modules/mapsync-hybrid-server/LICENSE-GPL-3.0.txt)
