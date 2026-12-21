# 原JAR注册ID、无线绑定与最小QA场景

静态只读检查原Tom perf5.2（SHA35851f…）与 `constructionwand-kots-1.21.1-2.16.9-toms-null-guard.1.jar`（SHA256 `7f6221825488dad9146bdb4ff1bc2b37bdcaf98917562c8603a92a474df78255`）。未运行或连接游戏，以下操作由root搭建QA场景。

## 真实ID：本JAR没有ts.前缀

`Content`给GameRegistry传入原名；GameRegistry使用`DeferredRegister.create(...,"toms_storage")`，register直接接收原名，不追加`ts.`。物品配方及remote_activate标签再次交叉确认：

| 对象 | block | item |
|---|---|---|
| 普通终端 | `toms_storage:storage_terminal` | 同左 |
| 合成终端 | `toms_storage:crafting_terminal` | 同左 |
| 库存连接器 | `toms_storage:inventory_connector` | 同左 |
| 普通无线 | 无 | `toms_storage:wireless_terminal` |
| 高级无线 | 无 | `toms_storage:adv_wireless_terminal` |

## 无线绑定

Wand集成只匹配 `AdvWirelessTerminalItem`。高级无线对`isSecondaryUseActive`（通常Shift）+右键的终端进行绑定，服务端检查`#toms_storage:remote_activate`标签，原标签仅含普通/合成终端；**绑定终端，不绑定connector或箱子**。

数据是1.21组件，不是旧custom_data随意NBT：

```snbt
"toms_storage:bound_pos":{bound_dim:"minecraft:overworld",bounds_pos:[I;130,91,0]}
```

`bounds_pos`确实有s；由WorldPos.CODEC两个fieldOf字符串核验。真实Shift右键绑定最稳妥；QA直接give的组件形式可写为：

```text
/give @s toms_storage:adv_wireless_terminal[toms_storage:bound_pos={bound_dim:"minecraft:overworld",bounds_pos:[I;130,91,0]}] 1
```

root应以实际维度替换overworld，检查物品tooltip的绑定坐标/维度，或读取物品components核验；本代理没有执行该命令。

Wand handler在服务端解析该组件，拒绝未知维度/未加载区块/非StorageTerminalBlockEntity；合成BE继承Storage BE，可以绑定。随后检查维度、距离与beacon。最小QA同维度、终端区块已加载、玩家距离<6格即可避开全部远距/beacon分支；不需要建beacon。当前本地Tom server配置advWirelessRange=64，但不能据此省略实际范围验证。

## 三方块测试网络与真实onPacket

在root确认可覆盖的QA位置，静态连接方向可设：

- `(130,91,0)`普通或合成终端，`facing=east,pos=center,waterlogged=false`；现代NBT `searchType`按想验bit设置，保留sorting/modes。
- `(131,91,0)` `toms_storage:inventory_connector`。
- `(132,91,0)`普通 `minecraft:chest`，放普通无额外组件的stone堆。

StorageTerminalBlockEntity.onLoad明确从`worldPosition.relative(FACING)`寻找库存/网络（pos=up/down时改为竖直方向），所以east对应connector在x+1。先等终端实际显示箱内stone，再测试；如果显示不正确，网络尚未成立，不把该次当焦点/取料验证。

真实回包测试：让bit1=1（bit4可同时为1），用鼠标聚焦JEI并输入sentinel；不关GUI，在服务端改变箱内库存，例如：

```text
/item replace block 132 91 0 container.0 with minecraft:stone 64
/item replace block 132 91 0 container.0 with minecraft:stone 63
```

每次确认实际库存变化已反映在Tom，然后检查JEI仍聚焦、Tom未抢焦点。数据链：server `StorageTerminalMenu.broadcastChanges` → TerminalSyncManager.update → client `StorageTerminalMenu.receiveClientNBTPacket`结尾`onPacket.run()`，Screen构造已绑定该Runnable。仅点击窗口、改客户端文本或重开menu不能替代这个回包。

## Wand取料的最小合法场景

1. root先让网络箱里有64个普通stone，终端能显示。玩家**Survival**；creative会跳过takeItemStack扣料，不能作为Tom取料通过证据。
2. 主手新给的 `constructionwand:stone_wand`（或iron_wand），无需升级核心；高级无线放玩家普通hotbar另一格或offhand。不要拿stone当offhand样本；SupplierInventory会优先用offhand BlockItem覆盖目标选择。
3. 玩家背包、hotbar、offhand及其他可供料容器中没有stone；仅网络箱拥有stone。避免另一背包/无线系统或创造模式供料造成假通过。
4. 世界里放单个stone作为Wand目标，目标所点面外有空气、无实体碰撞，玩家在正常触及距离且有放置权限。普通模式对这个独立块的顶面右键应形成一个可放置目标；先看实际预览，若不符，不宣称最小单块场景已建立。
5. 记录箱内64和玩家无stone，真实Wand放置一次；核世界新增块数、箱内对应减少数、玩家库存未凭空增加。handler.useItems调用绑定终端pullStack，并以“请求数-实际取出数”返回欠料；只有真实减少与放置匹配才证明取料。
6. 可补一只**未绑定**高级无线作负例：签名返回-1，resolveTerminal返回null，countItems=0、useItems返回全部欠料；不应崩溃或凭空放块。它是原null-guard分支，应单独记录实际结果。

该场景可同时验证Tom魔改JAR没有被兼容补丁替换，但Wand执行时普通Tom GUI会关闭，**不能同时替代“JEI聚焦期间服务端回包”的焦点门槛**；两组测试分别进行。

字节码证据在`evidence/RegistryWireless.javap.txt`、`WirelessPlatform.javap.txt`、`WandTom.javap.txt`、`WandSupplier.javap.txt`、`Connector.javap.txt`。以上是静态契约与搭场景说明，尚无本代理游戏运行通过声明。
