# E36：Tom 搜索焦点阻挡 JEI 聚焦快捷键

当前状态：离线候选，须由操作员安装到隔离 QA 客户端后执行真实输入验收。此工作没有启动/连接游戏、安装 JAR、修改实例、原模组、注册表或来源锁。原 E31 独立兼容层版本提升到 `1.0.2-e36`，替换旧兼容层时只保留一个版本。保留未安装的 `1.0.1-e36` 及其评审失败证据，不应安装该旧候选。

## 已证实的根因

操作员的 `qa-run/history/e36-gameplay/ctrl-f-native-diagnostic.json` 记录：GLFW 左 Ctrl 持续为 1，实际原生 F 按下/释放使用 mods=2；Tom 搜索聚焦时 JEI 无焦点，点击空白使两者失焦后，同一事件能令 JEI 聚焦。最后 Ctrl 已释放为 0。该证据排除了仅发送回调修饰位、过早松键、坐标或等待时长造成的假失败。

固定版本原字节码的事件链：

1. `ClientInputHandler.onKeyboardKeyPressedPre` 检测到任一 active/focused `EditBox` 时跳过 JEI 路由，留给 Post。
2. `AbstractStorageTerminalScreen.keyPressed` 先处理 popup、Escape 和 Tab，再调用搜索框。即使 `EditBox.keyPressed` 返回 false，只要 `canConsumeInput()` 为 true，Tom 仍返回 true。
3. NeoForge `KeyboardHandler.lambda$keyPress$5` 仅在 Pre 和 screen.keyPressed 都未消费时调用 Post。Tom 的返回值使 JEI Post 根本没有收到快捷键。
4. JEI `TextFieldInputHandler.handleSetFocused` 可以原生转移焦点；此问题发生在它之前。`UserInput.is` 委托 `IJeiKeyMapping.isActiveAndMatches`，修饰键由原生 KeyMapping 判断，不能以回调 mods 位冒充。

## 有界修改

在 Tom `keyPressed(III)Z` 唯一 `EditBox.keyPressed` 调用前注入，保留 popup/Escape/Tab 的既有优先级。仅当 Tom 的搜索框 active、focused、可消费输入，Tom 原有 JEI runtime 已可用，公共 `runtime.getIngredientListOverlay().isListDisplayed()` 为真，且 runtime 当前的 focus-search mapping 已绑定并 `isActiveAndMatches(InputConstants.getKey(key,scan))` 时返回 false。随后原 NeoForge Post 和原 JEI 处理器完成一次聚焦。兼容层没有转发、重放、复制事件，也没有调用 JEI 聚焦动作或注册新键位。

JEI `IJeiKeyMappings` 公共 API 仅含 showRecipe/showUses，没有聚焦映射。固定 `19.44.0.403` 的公开内部接口 `mezz.jei.common.input.IInternalKeyMappings` 提供 `getFocusSearch()`；本补丁对当前 runtime 的映射做 instanceof 检查，逐次读取，因此保留用户重绑及扫描码。没有硬编码 Ctrl-F、原始键位名称或反射访问私有字段。运行时不存在、映射不支持该接口、未绑定或原生上下文不匹配时，保留 Tom 的消费路径。异常直接传播，不吞掉未知故障。

原 Tom 插件只实现 `onRuntimeAvailable`，继承的 `IModPlugin.onRuntimeUnavailable` 为 no-op，会留下过期静态 runtime。向这个既有插件混入 `onRuntimeUnavailable(){jeiRuntime=null;}`；原 available 方法保持原指令。没有注册第二个插件、监听器或生命周期所有者。JEI `IngredientListOverlay.lambda$createInputHandler$11` 只有列表显示时才选择搜索输入路由，隐藏时选择配置按钮或 Null 路由，所以必须在 Tom 让出编辑键前检查显示状态。隐藏状态和停止状态都保留 Tom 的原编辑路径。

已有 E31 的 Tom→JEI 文本隔离与回包焦点守卫不变。searchType 的 bit1/2/4/8、搜索内容、方块实体默认值、收藏和持久化路径均未写入。普通按键、S、Esc、Tab、popup 仍执行原指令路径。perf5.2 的每菜单搜索/偏好生命周期保持原样；没有恢复上游共享方块实体写入。

## 输入固定与测试

| 输入 | SHA-256 |
| --- | --- |
| Tom 2.4.1-perf5.2 | `35851f83707f11afa52113f8424e3c99c1d67ebc1e2f76b8ea938dc7be6ab740` |
| JEI 19.44.0.403 | `31890ccbaf93cf90e2816b8f7cfb5a1340fe20bd8a1680a84e0050f7e07769bd` |
| NeoForge 21.1.241 patched client (event test) | `8e3563a078289f0f07ee6f87f1c8651294387639c8355983ee207cb753f08b7f` |
| Prior E31 QA shim (rollback) | `fcbe627ddcea3c4ba9ebb3b5dd41870d4a7d991d0589c2d0eb8c00aac12d68bb` |

从规范仓库根目录构建，参数引用仓库外 QA 依赖和新输出目录；全程离线，每次使用新的编译子目录，避免残留 class 影响结果，不删除旧证据：

```powershell
python -X utf8 modules/3.3.0/tom-jei-b2e78d37/build_focus.py --qa-root <release-root>/qa-client330 --output <audit-root>/red --baseline
python -X utf8 modules/3.3.0/tom-jei-b2e78d37/build.py candidate --release-root <release-root> --output <audit-root>/green
```

RED 在生产修改前执行：原 Tom 的真实 keyPressed 指令经原 NeoForge dispatch 和 JEI Pre/Post 指令链后失败，断言为“Focused Tom swallowed current JEI focus binding before native Post”。GREEN 用真实 Mixin 0.8.7 变换原 Tom 类，执行变换后的同一指令链，覆盖当前/旧重绑、扫描码、未绑定、错误上下文、原生修饰位与回调位不同、runtime 不可用、不支持内部接口、普通输入/S/编辑键/Enter、Esc/Tab/popup 优先级、无 Tom 焦点时 Pre 原生对照、异常透传和恰好一次焦点动作。原 E31 的 15 项隔离契约也必须通过。

测试真实性边界：事件 dispatch、Tom keyPressed、JEI Pre/Post/焦点字段谓词、handleSetFocused 及 display-route selector 的指令来自真实固定 JAR。为避免启动 MC 注册表/窗口，将这些方法提取到无 GUI 初始化的类壳，仅重映射显式边界类型；EditBox、popup、父屏幕、反射结果、JEI 路由剩余部分、显示/有效屏幕查询及 GLFW 修饰状态是 headless fixture。Tom 插件使用完整原始或真实 Mixin 变换后的类字节，保留真实类初始化、available、unavailable 和 accessor；没有手动清空 fixture runtime 冒充生命周期。JEI runtime/key mapping 接口及 InputConstants 键转换使用真实依赖。此测试不能代替实际 JEI 路由、GLFW、字符输入或屏幕组合验收。真实 Mixin 变换使用原类元数据；逐方法审计只允许 E31 既有 `setSearch`、`onPacket` 和本次新增 `keyPressed` 改变，其他 63 个原方法（含 available）与所有原字段不变，另加一处 unavailable 方法。产物只包含自己的类及元数据，测试、类壳和第三方类不打包。

## 操作员实际验收门槛

隔离 QA 客户端停机后，用新 `motiquies-tom-jei-isolation-1.0.2-e36.jar` 替换旧 shim，保持原 Tom 与 JEI 不变；保留旧 shim 供回滚。重新启动后核验新版本/产物哈希，并在普通存储终端和合成终端重复执行：

1. Tom 聚焦、JEI 失焦且有独立查询时，确认实际 Ctrl 轮询值，原生发送当前 JEI 聚焦快捷键，JEI 聚焦、Tom 失焦，双方查询不变，焦点动作一次。
2. 点击空白后的原生 Pre 对照仍通过。重绑焦点键，确认新键有效、旧键不触发，完成后恢复原键位；临时未绑定时 Tom 原消费路径不变。
3. Tom 普通输入、退格、选择、Unicode 粘贴、S/ghost item 行为保持不变；JEI 输入只出现一次。Esc 关闭、Tab 导航和 popup 优先级保持原样。
4. bit1/2/4/8 的原菜单行为、查询隔离、回包焦点、关闭重开、重连、原生日志/收藏/历史保护门槛继续执行。重开按 perf5.2 的原方块实体默认值初始化，不要求新增跨菜单保存。
5. 临时将 JEI 聚焦键绑定为 Backspace：显示列表时只聚焦一次；隐藏列表时 Tom 删除操作正常，查询不丢字符。通过原生 JEI runtime 停止/重建生命周期复核停止期间 Tom 编辑正常、重建后快捷键恢复；不以手动改字段代替。恢复原键位和列表状态。

实际游戏验收由操作员独占执行；本模块离线结果不作游戏通过或生产可发布声明。回滚只移除新 shim 并恢复上述旧 E31 shim，原 Tom/JEI 和用户数据不需要迁移。

## 本次离线交付回执

产物位于仓库外 `work/release-3.3.0/tom-jei-focus-audit/final/motiquies-tom-jei-isolation-1.0.1-e36.jar`，SHA-256 为 `2902cd844b1d726be2b90161bf5059196c0db0c51d99e3899486b043194b7437`。`final/manifest.json` 标记 `releaseEligible=false`、`actualGameExecuted=false`、`instanceChanged=false`。最终成功运行目录 `final/run-5_2oxkxr/` 保留编译日志、真实 Mixin 变换字节、`method-diff.tsv`、15 项隔离契约和 `focus/focus-candidate.log`；`red-final/focus-baseline.log` 保留原始失败。每次构建都保留自己的目录；前一次增加 Tab 对照时发现测试预期错误的失败运行也保留：父屏幕未消费 Tab 时原生 Post 本来可以处理，修正为分别验证父屏幕消费和未消费两条原生路径，没有修改产品实现或取消真实性检查。

### 评审追加：停止与隐藏边界

上段 `1.0.1-e36` 是保留的初次候选，不作当前安装目标。对其完整织入 Tom 插件执行真实 available→unavailable，再将 Backspace 绑定为聚焦键，`review-lifecycle-red/focus-candidate.log` 留下“Actual Tom plugin unavailable callback left stale runtime”失败；该回归并非手动赋 null。补入真实 JEI 显示路由 selector 后，`review-hidden-red/focus-candidate.log` 留下“Hidden overlay stole rebound editing key”失败。两项均在本轮生产代码修改前确认。旧产物、原失败和测试夹具修正前运行均保留。

修订版的完整原方法审计仍为 63 个原方法不变、3 个既定原方法改变，另添加 Tom 插件 unavailable 清理。扩展契约覆盖初始未就绪、实际 available→unavailable→重复 unavailable→替换 available、显示与隐藏列表、有效和无效屏幕、重绑 Backspace 的原 EditBox 编辑恢复及显示时单次 Post；原有输入/隔离门槛不减少。

当前交付：`work/release-3.3.0/tom-jei-focus-audit/review-final/motiquies-tom-jei-isolation-1.0.2-e36.jar`，SHA-256 `8c27f6ae3b2b93964314714b101a9672fdaddd211d0547c58652be79c0234ae4`；最终完整 GREEN 目录 `review-final/run-wkdxgpf_/`。`review-final/manifest.json` 继续明确未执行游戏、未改实例、不可发布。产物含 9 个自有类和元数据，没有第三方类或测试夹具。
