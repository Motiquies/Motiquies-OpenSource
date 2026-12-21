# Tom / JEI 搜索隔离候选 E31

> 本文保留 E31 历史记录。E36 的当前候选、Ctrl-F 根因、离线测试和实际游戏验收门槛见 [FOCUS-SEARCH-E36.md](FOCUS-SEARCH-E36.md)。E31 下文对 bit2 跨菜单恢复的验收预期已经原版 perf5.2 代码和实际 QA 证伪；该定制版本的搜索/模式属于当前菜单，重开按方块实体默认值重新初始化，不新增持久化行为。

状态：**离线候选已通过，真实游戏验收尚未执行**。本目录只增加独立客户端兼容模组和测试资料，没有修改原 Tom 魔改 JAR、现有 client-project、QA 实例、迁移源码或已交付 ZIP。未启动游戏、未安装到生产。

## 产物与集成

- `build/motiquies-tom-jei-isolation-1.0.0-e31.jar`：独立客户端附加 JAR，保留原 Tom JAR。
- `build/manifest.json`：原 Tom、JEI、候选的 SHA256，以该文件为最终校验值。
- `src/main`：全部集成源码和元数据；root 可选独立 JAR，或将三个混入、辅助类及 mixin 配置合入现有客户端模组。**两种方式只选一种，避免重复注入。**
- `evidence/original/toms_storage-neoforge-1.21.1-2.4.1-perf5.2.jar`：原件备份；SHA256 `35851f83707f11afa52113f8424e3c99c1d67ebc1e2f76b8ea938dc7be6ab740`。
- `evidence/source-diff.patch`：相对空兼容工程的全部源码、资源、测试、工具和构建脚本新增差异。原 JAR 无二进制差异。
- `build/method-diff.tsv`：对原目标类每个方法的指令差异审计，忽略调试信息、栈帧表示和编译器 maxStack/maxLocals 的非语义变化；变换后 `.class` 位于 `build/transformed`，仅为审计材料，**不是替换原 Tom 的产物**。

适配范围固定 Minecraft 1.21.1、NeoForge 21.1.241、Tom `2.4.1-perf5.2`、JEI `19.44.0.403`。构建对原 Tom SHA256 设硬检查；依赖元数据精确锁定 Tom 魔改版本和 JEI 版本区间。

## 根因及最小修改

1. 原 `AbstractStorageTerminalScreen.updateSearch` 在 `searchType & 4` 时调用 `IAutoFillTerminal.sync`。其 Tom 专用 JEI 适配器 `JEIHandler$3.setSearch` 直接调用 `IIngredientFilter.setFilterText`，所以 Tom 查询会覆盖 JEI 查询。
2. 原 `onPacket` 在 `searchType & 1` 且 Tom 搜索框未聚焦时调用 `searchField.setFocused(true)`。这是服务端状态回包处理，并非每 tick；回包可在 JEI 已获得焦点后再次让 Tom 聚焦。
3. JEI 本身通过 `GuiTextFieldFilter.setFocused` 和 `ScreenFocusHandler` 解除、恢复容器的焦点。上述回包自动聚焦可打破该流程，构成反向互扰的可证实风险。原 Tom 此处没有订阅 JEI 查询改变的反向文本同步路径；没有把未观察到的“JEI 自动写回 Tom 文本”当作已证实事实。

候选只做两处行为修改：

- 在 Tom **专用** `JEIHandler$3.setSearch` 的 HEAD 取消该次同步。`getSearch`、`getName`、其他模组的 JEI 插件、JEI 全局过滤器、Tom 的其他搜索适配器保持原行为。
- 将 Tom `onPacket` 唯一一处 `EditBox.setFocused` 重定向到守卫；JEI `IIngredientListOverlay.hasKeyboardFocus()` 为真时使 Tom 搜索框保持失焦，否则原样执行。清除已有双焦点状态也仅发生在该原回包聚焦边界。

另有只读 accessor 读取 Tom 已持有的 `IJeiRuntime`；无新增生命周期监听，无新增持久状态。所有注入 `require/expect/allow = 1`，不采用可静默跳过的软注入。

**原 `searchType` 整数不变。** bit1 自动聚焦、bit2 保留搜索、bit4 同步偏好、bit8 智能搜索及未知位均不写入、不重置。历史 NBT 写入与恢复路径、收藏和其他终端偏好未触及。原 bit4 菜单和图标保留；附加模组生效期间 JEI 被强制隔离，即使该位仍显示启用。移除此附加 JAR 可恢复原桥行为而不迁移偏好。

**没有注册、复制、转发或重放 keyPressed / charTyped / mouseClicked 事件。** 原 Tom 键盘、粘贴、退格、光标和快捷键实现保持原指令。这样避免以额外键盘转发制造重复字符；真实事件优先级仍须游戏验收。

## 已执行的验证与边界

构建命令（仓库根目录）：

```powershell
python -X utf8 work/release-3.3.0/fixes-e31/tom-jei/build.py baseline
python -X utf8 work/release-3.3.0/fixes-e31/tom-jei/build.py candidate
```

可用 `TOM_JEI_JAVA_HOME` 指定 JDK21。默认使用此机器 Eclipse Adoptium JDK21。完全离线、只读引用 QA 的依赖库，不启动 Minecraft。

- RED：`baseline` 返回退出码1，15项检查有12项按预期失败。真实原 `JEIHandler$3` 来自已核验的原 JAR；失败记录在 `build/baseline-contracts.log`。
- GREEN：使用真实 Sponge Mixin 0.8.7 引擎把当前配置应用到原 Tom 三个目标类；再直接执行**引擎变换后的真实原 `JEIHandler$3.setSearch`**。15项契约检查全部通过，见 `build/candidate-contracts.log`。
- 字节码审计：仅两个原方法的语义指令改变：`JEIHandler$3.setSearch` 和 `AbstractStorageTerminalScreen.onPacket`；其余64个原方法保持不变，原字段名、类型、访问级别、值保持不变；新增方法限于已声明守卫、accessor及只读探针 getter。`build/mixin-bytecode.log` 记录结果。
- 真实 Mixin 变换时从原 Minecraft、JEI、Tom JAR 读取类信息，未用 headless fixture 替代这些类的字节码元数据；通过 ASM 结构检查。
- JEI runtime / EditBox 的执行边界仍使用 headless fixture，焦点守卫测试执行实际生产守卫，但不执行完整 MC GUI。测试中的查询序列覆盖输入结果、清空、中文粘贴结果、模组前缀和恢复查询；**它们不是键盘/剪贴板/IME端到端测试**。
- 未执行整个现有 client-project 的迁移测试，因为没有改动/集成该工程；本隔离工程的全部测试已执行。root 合入后需再运行其完整工程检查。
- 未启动游戏，未对其他客户端模组的额外 Mixin 组合、JEI实际事件调度、原生剪贴板、输入法、存档或重连给出通过声明。

## 只读运行时探针

root 启动带高位 localhost JDWP 端口的现有 QA 客户端并安装候选后，可运行：

```powershell
& 'C:/Program Files/Eclipse Adoptium/jdk-21.0.10.7-hotspot/bin/java.exe' --add-modules jdk.jdi -cp work/release-3.3.0/fixes-e31/tom-jei/build/probe RuntimeTomJeiProbe <49152至65535的QA端口>
```

该命令只附加已经运行的客户端，在客户端 tick 线程调用 `org.motiquies.tomjei.TomJeiIsolationMod.probeSnapshot()`，输出 `screenClass/tomScreen/tomText/tomFocused/tomSearchType/jeiRuntimeAvailable/jeiText/jeiFocused`。不合成输入，不改配置。探针已编译，尚未连接游戏运行。现有 root JDI 探针也可直接调用同一个已加载的 `@Mod` 静态方法；或在客户端线程调用 `TomJeiProbe.snapshot()` 得到 Map。

## 游戏验收门槛（由 root 执行）

每步前后读快照，并实际观察搜索结果。普通存储终端与合成终端各跑一遍：

1. JEI先输入独特查询 `jei_seed`；Tom单击搜索框输入 `abc`，确认只出现一次 `abc`、JEI仍为 `jei_seed`。Tom中退格成 `ab`，Ctrl+A/Ctrl+V粘贴包含中文和`@minecraft`的查询，右键清空，均不能改变JEI。
2. Tom保留 `tom_seed`；单击JEI搜索框输入 `xyz`，执行退格、Ctrl+A/粘贴、清空、历史上/下切换；JEI内容与结果正确且每次只改一次，Tom保持 `tom_seed`。
3. JEI聚焦时通过真实存储变化/状态更新触发Tom服务端回包；快照必须 `jeiFocused=true` 且 `tomFocused=false`。Tom bit1自动聚焦启用和禁用都验；退出JEI搜索后原Tom焦点恢复可继续输入。
4. 使用实际JEI聚焦快捷键（含重新绑定），验证首字不吞、无双字；测试Ctrl+F对应绑定、Esc、Enter、Tab、方向键。合成终端在悬停物品时输入`s`，特别确认不会触发Tom填充物品名快捷键而改写Tom查询。
5. 关闭重开两种Tom终端；确认bit2启用时Tom按原偏好恢复，bit2禁用时按原行为，JEI历史和收藏完整。切换bit4再测试，JEI隔离仍成立而bit4数值不被清除。
6. 重连服务器，重新验证独立输入和偏好；打开一个非Tom终端，确认其历史、收藏、自动聚焦、JEI集成维持原行为。

通过实际游戏门槛后方可称为可上线；目前仅交付**可供root安装QA验证的候选**。
