# Motiquies 性能优化 · 0.3.7-lab

这个客户端实验版面向 Minecraft 1.21.1、NeoForge 21.1.248 和锁定的 Sodium、Iris、DH 及 Motiquies 菜单。使用已有模组 ID motiquies_mobile_lite。它和 [RC3 的 0.2.2](../../../rc3/mobile-lite/) 是两份不同的构建。不要在同一实例中同时加载两版。源码按 [MIT](LICENSE) 发布，第三方依赖由使用者取得。

在主菜单进入 **选项 → 视频设置 → Motiquies → 性能优化 → 自选**，按下想改的选项，然后应用。若 Sodium 有待保存的改动，先应用或撤销。已连接世界时不能套用。没有注册视频页时回退到选项里的性能按钮。

| 选项 | 选中后的行为 |
| --- | --- |
| 视距 | 电脑最多 8 区块，安卓最多 4 区块。不会调高更小的视距 |
| 群系混合 | 电脑至多 1，安卓为 0 |
| 粒子 | 电脑减少，安卓最少 |
| 云、实体阴影、光影 | 三项各自关闭 |
| DH 绘制 | 关闭远景绘制，阻止自动重开 |
| 暂停远景同步 | 停止 DH 远景生成、实时更新及加载时同步 |
| 地图合并刷新 | 将被动通知的最短间隔从 3 秒调到 30 秒。保留首次、手动和定期地图下载 |

安卓可独立保留当前帧率上限，或选 30、40、60、90、120。帧率上限不会保证设备的实际帧率。新安卓实例在 Java 可用堆上限不超过 3584 MiB 时首次自动尝试流畅优先。手动自选会覆盖自动决策。电脑不会自动降画质。恢复原设置只撤回仍符合预设的改动，独立手调的帧率上限会保留。升级前备份实例，回退旧版前先恢复原设置并保留备份。旧版无法解析 custom-v3。

## 构建和验收

SDK 是 [菜单](../../../rc3/menus/dependencies.lock.json) 的 classpath 和 [旧轻量组件](../../../rc3/mobile-lite/dependencies.lock.json) 的 classpath 去掉最后三项后的并集，按文件名平铺。另备后者列明的 DH 和 [上游依赖](../../../../rebuild/from-upstream/inputs.json) 中的 Iris 文件 8242804、Sodium 文件 8756580。菜单接口直接由源码编译，Sodium 的内层 API 也会校验。使用 Python 3.14 和 Temurin 21.0.10+7，在仓库根目录执行，指定全新的仓库外目录。

~~~sh
python -B modules/neoforge-1.21.1/mobile-lite/candidate-0.3.7/build.py --sdk ../sdk --dh ../DistantHorizons-3.2.0-b-1.21.1-fabric-neoforge.jar --iris ../iris-neoforge-1.8.14-beta.1+mc1.21.1.jar --sodium ../sodium-neoforge-0.8.13+mc1.21.1.jar --java-home ../jdk21 --output ../performance-build
~~~

[可复现构建锁](dependencies.lock.json)包含每个类和最终 JAR 的 SHA-256。两次空目录构建结果一致。策略测试覆盖 511 种非空组合、手动修改后的恢复、异常记录和旧版限帧。测试目录里的地形内存实验不会进入 JAR。隔离桌面客户端通过视频页入口、单项粒子变更、还原、未保存改动保护、模拟安卓布局与 60 帧上限保存。尚未完成 Android 设备上的同版验证，也未随游戏发布。
