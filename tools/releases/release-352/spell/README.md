# 受击事件中的施法计次

本补丁只用于 NeoForge 独立服务端，适用于 [inputs.lock.json](inputs.lock.json) 锁定的 C6C 及其 TriggerSpell 类。C6C、Curios、Irons Lib、Iron’s Spells ’n Spellbooks 和 SDK 由维护者自行准备。未包含上述依赖、游戏数据和生产配置。

## 发生了什么

旧逻辑在检查施法条件前写入一个全局游戏刻。火焰伤害或另一个玩家先出手，都可能占用这一刻的触发机会。[SpellTickMixin](src/moe/motiquies/spellguard/mixin/SpellTickMixin.java) 只重定向一次读取和一次写入。[SpellTicks](src/moe/motiquies/spellguard/SpellTicks.java) 让每名玩家保留自己的上次触发刻。非玩家伤害不占玩家次数。同一玩家在同一刻连续命中，仍只触发一次。原来的目标判定、法力门槛、消耗、冷却和伤害公式保持原样。

## 构建和验收

在仓库外的干净副本执行。使用 Temurin 21.0.10，JAVA_HOME 指向 JDK 根目录，CPython 3.12.7。SDK 目录为平铺的 94 个文件，模组目录需包含锁表所列的 4 个文件，输出选空目录。

~~~powershell
py -3.12 -B -X utf8 build.py --sdk "$sdk" --mods "$mods" --out "$out"
~~~

目标文件为 motiquies-spell-guard-0.1.0.jar，大小 3,617 字节，SHA-256 为 `6c8f6b9e2d2f5c17ea5a4f3ab29c02ccaea3ea621f244affb3f08d083c74808f`。构建器同时校验 C6C 整包和监听类。依赖版本变化时先核对调用与字段，再重新测试。仅安装这一个补丁时，将它放在服务端 mods 目录。

另加 `--qa` 会在 qa-only 下构建受限测试模组。该模组只允许在独立的空白离线世界中启动，要求 JVM 属性 `-Dmotiquies.offlineSpellLab=true` 和工作目录标记 `mq-spell-fixture-only`。它创建模拟玩家并拦截弹射物，不能放进正常游玩的实例。测试应先记录无补丁基线，再分别做补丁单独加载和与下界品质组件共同加载的对照。

本轮三组各 36 个用例中，有 15 个用例在两组补丁条件下均得到修正，另外 21 个维持基线。双客户端另验证同刻互换先后顺序、同人连续命中和火焰伤害先发生。弹射物入场数量与归属不能代表最终命中伤害。若目标在事件派发前已从世界移除，上游仍可能扣除法力却没有弹射物。一次玩家反馈不足以确定全部漏发的原因。

[补丁授权](LICENSE) · [下界食物兼容的来源](../../cookery-quality-350/README.md) · [构建正式品质组件](../../release-351/README.md)
