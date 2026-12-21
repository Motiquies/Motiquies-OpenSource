# Motiquies 控制线缆生存配方

一个独立服务端模组，适用于 Minecraft 1.21.1、NeoForge 21.1.248、本服 Synaxis 1.2.1、Drive-By-Wire 0.2.9 和现有面板归属补丁 0.2.0。玩家客户端沿用同版本的游戏模组。上游 Synaxis JAR 没有重打包。

## 配方与游戏规则

工作台将两张黄铜板、一条 Drive-By-Wire 线缆、一个电子管合成为一条 Synaxis 控制线缆。玩家取得基础线缆后解锁配方。基础线缆原有的红石元件和末影之眼成本仍包含在制作链中。

| 第 1 格 | 第 2 格 | 第 3 格 |
| --- | --- | --- |
| 黄铜板 | Drive-By-Wire 线缆 | 黄铜板 |
| | 电子管 | |

接线两端须由控制椅主人登记。现阶段登记活塞、黏性活塞、红石灯、发射器和投掷器。旧控制椅沿用面板补丁的登记记录，旧接收器可重新放置以登记。主人或有接线权的玩家主手持线缆，在接收器附近操作。两端须在同一结构且间距不超过 32 格。普通拆除、替换接收器和只移动一端时，原线路断开。常规机械动力和 Drive-By-Wire 仍按各自的规则操作。

Sable 装拆时，接收器归属跟随实际移动的方块。两端均迁移并归同一主人的线路更新端点及方向。保存格式兼容 0.1.0 的接收器归属文件。控制椅的授权名单跟随原有方块数据保存和迁移。管理员重新指定控制椅归属时，旧授权撤销，原线路断开。

## 授权驾驶与接线

主人站在正常交互距离内，对准自己的控制椅，在游戏聊天框执行命令。玩家名需要目标在线，离线玩家可使用其游戏 UUID。

```text
/motiquies-wire grant <玩家名或UUID> drive
/motiquies-wire grant <玩家名或UUID> wire
/motiquies-wire grant <玩家名或UUID> all
/motiquies-wire revoke <玩家名或UUID> drive
/motiquies-wire revoke <玩家名或UUID> wire
/motiquies-wire revoke <玩家名或UUID> all
/motiquies-wire list
```

`drive` 能驾驶并触发已有线路，`wire` 能给该控制椅接线和拆线，`all` 同时授予两项。授权名单仍由主人管理。没有驾驶权的玩家可以坐在椅子上，Synaxis 线控输出保持为零。撤销当前驾驶员的驾驶权时立即清除线控信号。授权仅作用于当前这张控制椅，不覆盖其他机器。

## 构建与回滚

使用 Java 21 和仓库外的同版 NeoForge 服务端 SDK。模块只包含本服原创配方和兼容代码，第三方 JAR 仅用作本地编译依赖。

```text
python build.py --sdk <同版服务器SDK> --javac <Java21的javac> --output <输出目录>/motiquies-synaxis-survival-wiring-0.2.0.jar
python -m unittest discover -s tests -v
```

构建使用 Synaxis `3cc00f2aa6d59a230467198b33b68db9b0b6ada4855998231485299bfceafa9c` 及现有面板归属补丁 0.2.0。部署需备份世界与模组，再把新 JAR 加入服务端 `mods` 并正常重启。回滚前应盘点已创建的生存控制线路，保留新存档及世界备份。如果已在实际世界开放过配方，须先处理新线路或按备份回滚，再移除守卫 JAR，避免留下仍可运作的线路失去权限检查。
