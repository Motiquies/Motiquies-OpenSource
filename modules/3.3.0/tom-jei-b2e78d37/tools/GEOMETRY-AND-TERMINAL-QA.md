# 外部只读几何探针与原Tom按钮路径

本轮只更新外部 `RuntimeTomJeiProbe.java` 并编译到 `build/probe`。没有连接游戏，没有改候选mod源码/JAR。候选SHA256仍为 `fcbe627ddcea3c4ba9ebb3b5dd41870d4a7d991d0589c2d0eb8c00aac12d68bb`。

root执行：

```powershell
& 'C:/Program Files/Eclipse Adoptium/jdk-21.0.10.7-hotspot/bin/java.exe' --add-modules jdk.jdi -cp work/release-3.3.0/fixes-e31/tom-jei/build/probe RuntimeTomJeiProbe <QA端口> geometry
```

不带geometry仍保留原快照接口。geometry模式在tick事件暂停时**只读JDI字段，不invoke任何目标方法**；也不设字段、焦点或输入。

## 输出与坐标选择

- `window.width/height`：GLFW window screen尺寸；`framebufferWidth/Height`：截图/帧缓冲尺寸；`guiScaledWidth/Height`、`guiScale`：Minecraft实际GUI尺寸/比例。不要先假定640×480到底是哪种尺寸。
- `tomSearch`：原EditBox的x/y/width/height（与其getX/getY/getWidth/getHeight返回字段一致）、focus/visible/active/value，及GUI、windowScreen、framebuffer的矩形和中心。
- `jeiSearch`：从**真实** Tom JEIHandler.jeiRuntime → ingredientListOverlay → searchField取得对象；`actualClickableArea`读GuiTextFieldFilter.area。原JEI `isMouseOver`正是`area.contains`，真实点击优先取该area的中心。另输出EditBox和backgroundBounds，避免把背景误当点击框。
- `tomSearchModeButton`：真实按钮中心；`tomSearchModePopup`：当前popup锚点、open、selected及四行中心。`rowsWhenOpen`只在open=true时使用。
- `tomButtonSearchType` / `tomMenu.searchType`：分别是当前按钮和menu的原始bit值；不能只看其中一个就假定持久化。

`Screen.mouseClicked`类GUI入口使用`guiCenter`；GLFW/原始鼠标客户区坐标用`windowScreenCenter`；root保存的客户区截图上定位用`framebufferCenter`。换算分别以screen/framebuffer维度除以GUI维度，处理HiDPI及GUI取整，不能无条件乘guiScale。桌面绝对坐标还需正确的客户区原点；这里所有中心均是客户区相对坐标。

原Tom普通终端在init里搜索框为`(leftPos+82,topPos+6,89,9)`；搜索模式按钮为`(leftPos-18,topPos+41)`。合成终端会通过setButtonsPos重新排位置，因此切屏后重新读几何；不要复用普通终端截图坐标。

## 用真实按钮设置bit1/2/4

1. 用实际鼠标左键点击 `tomSearchModeButton.windowScreenCenter`（或所用输入层对应坐标）。再读geometry，确认popup.open=true。
2. popup四行从上到下为：

| 行/bit值 | 原中文选项 | 点击中心（GUI） |
|---|---|---|
| 第1行 / 1 | 自动选择搜索 | `(popup.x+50,popup.y+4)` |
| 第2行 / 2 | 保持搜索 | `(popup.x+50,popup.y+14)` |
| 第3行 / 4 | 以JEI同步搜索 | `(popup.x+50,popup.y+24)` |
| 第4行 / 8 | 以JEI智能搜索 | `(popup.x+50,popup.y+34)` |

这些行实际命中矩形是`(x,y+10*i,100,8)`；由 `PopupMenuManager.mouseClick`直接确认。`TerminalSearchModeButton`对应callback只flip相应bit，再调用原sendUpdate；所以一行只点一次，读回raw bit确认，避免toggle两次回到原值。四行菜单不是“模式枚举”。bit8含义反相，0表示智能搜索开，1表示关。

3. 验证想开启的bit为1时才保持，想关闭的bit为1时点一次关闭。只改1/2/4时保留8和未知位；数值操作等价`newS=(oldS & ~7)|desiredMask`，其中desiredMask为0..7。
4. popup可能继续保持打开，点菜单外关闭；先读popup.open=false再输入文字，防止菜单捕获按键。不要用Esc直接推定终端仍开。

该真实UI路径的服务器包为`{c:{s:<排序整型>,st:<searchType>,m:<modes>}}`；外层字符串查询包单独是`{s:<查询字符串>}`，二者不能混淆。兼容候选只是隔离JEI桥，bit4图标仍保留，即使bit4开JEI也应独立。

## NBT与持久化的边界

`StorageTerminalBlockEntity.saveAdditional`保存现代三个整型：`sorting`、`modes`、`searchType`。`CraftingTerminalBlockEntity`继承这个BE，所以两种方块使用相同的偏好键。

root若仅需在QA设置明确初值，可关闭menu后读取当前方块NBT，再只改`searchType`为已计算的S，然后重新打开。例如 `{searchType:7}` 代表bit1/2/4全开且bit8=0；若原S有其他位不能直接覆盖为7。`loadAdditional`若存在旧legacy键`sort`会优先解包其bit并忽略现代searchType，所以不要添加legacy sort键。

**静态审计发现：当前perf5.2的StorageTerminalMenu.receive只给menu.searchType/search赋值；该JAR中BE.setSearchType没有menu调用者，BE.getLastSearch/setLastSearch也没有外部调用者；saveAdditional没有保存lastSearch。** 因此按钮同步到当前menu不等于写回方块NBT；不能事先保证原Tom的设置/搜索文本跨关闭或重启正常。root须对照按钮raw值、menu值、服务器/data读回和重开值实测。这是原魔改JAR自身已有路径的观察，兼容候选没有改这些方法，本轮没有扩大修复。

## 切换真实CraftingTerminal

原存储方块 `toms_storage:storage_terminal` 创建StorageTerminalBlockEntity → StorageTerminalMenu → StorageTerminalScreen；合成方块 `toms_storage:crafting_terminal` 创建CraftingTerminalBlockEntity → CraftingTerminalMenu → CraftingTerminalScreen。没有普通终端UI按钮可切成合成终端；仅替换客户端Screen类也不是真实合成终端测试。

优先在同一QA存储网络上**另放合成终端**，保留(130,91,0)原普通终端，以便回归和保留原运行内存状态。读取原方块`searchType/sorting/modes`，给新合成终端设置同样的三键或用原按钮逐项设置；只有menu当前值与BE持久值确实一致时才能称“复制相同偏好”。

若root选择替换同一QA位置，先关闭menu、保存原blockstate及完整NBT，再替换为crafting_terminal；保留`facing`、`pos`、`waterlogged`三个方块属性并复制现代偏好三键。应让新方块自动建立正确Crafting BE的id，不把旧Storage BE的id整体写回新方块。实际替换/命令/摆放均由root负责，本代理未执行。

搜索历史lastSearch属于原BE内存字段，既不在原NBT保存路径内，也没有可用的数据键能保证把它从旧BE迁给新BE。测试两种物理终端时分别通过真实输入种下各自sentinel，确认互不覆盖；不能把物理换块造成的原有内存状态丢失归因于本兼容候选。
