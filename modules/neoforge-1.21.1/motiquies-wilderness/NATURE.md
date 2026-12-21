# 斑斓森林与植物回移

NeoForge 21.1.248 上，`motiquies_wilderness` 用独立注册号提供斑斓森林、横卧杨木、红灌木、架形蘑菇和三色飘叶。渲染资源来自项目内生成的像素图和现版客户端已有纹理。植物、食谱、粒子和生物群系数据由 [`tools/generate_nature.py`](tools/generate_nature.py) 生成。

TerraBlender 4.1.0.8 存在时，通过低权重主世界区域把该区域的针叶林气候点映射到斑斓森林，因此无需替换原版整套主世界定义。既有区块沿用原保存的生物群系。客户端与服务端对联机世界使用同一注册内容，现有存档边界及全服模组组合的兼容性仍需验收。旧 Content Backport 提供的落叶、冷型鸡猪等由现有注册或标签衔接。

隔离世界种子 `827226319` 在 `(-1728, 73, 384)` 定位到自然主世界的斑斓森林。附近 121 个区块的落盘记录中，33 个含群系 ID，30 个含杨木原木，三色树叶各出现在 28 个区块，架形蘑菇 18、红灌木 2。人工放置平台在 4096 格外。该证据来自 原版地图区域统计（隔离测试档案 `wilderness-nature-20261208-231309/natural-palette.json`），可用 工作区隔离测试工具 `tools/smoke_nature.py` 重跑。

隔离存档副本又确认红灌木可以被发射器施骨粉扩繁，架形蘑菇可以从小长大，大型蘑菇掉两个物品。用原版合成器输入两枚架形蘑菇、碗和虞美人，实际得到带 100 tick 夜视的可疑炖菜。保存重启后读回植物位置和蘑菇大小，移除支撑时架形蘑菇脱落。 两轮行为测试与自然区块记录（隔离测试档案 `wilderness-nature-20261208-232406/result.json`）

现版 Content Backport 1.5 原先把可选注入写在牛类没有声明的存档方法上，导致外观及声音缺少持久化。本项目只在匹配的旧模组版本上补齐牛的读写方法，通过旧代码使用原存档字段 `variant` 与 `sound_variant`。从斑斓森林的实际落盘区块读到冷型牛。另一只按旧字段改为 `warm` 与 `moody` 后重启，外观、声音及原版年龄和 `NoAI` 均读回。不含旧模组的实例也能正常启动和生成原版牛。猪、鸡和已有注册项沿用现版 Content Backport。 [兼容实现](src/main/java/moe/yuchan/motiquies/wilderness/mixin/CowVariantPersistence.java) · 四阶段隔离记录（隔离测试档案 `wilderness-cow-20261209-004053/result.json`）

在 NeoForge 21.1.248，堆肥改为读取 `compostables` 数据映射，分别提供 30% 红灌木与 65% 架形蘑菇。两者通过实际漏斗堆肥试验。普通蘑菇煲和兔肉煲用原版合成器制出，流浪商人抽样实地读回三种交易。盔甲架落到架形蘑菇时，垂直速度从 −0.5810 变为 +0.3977，包含模拟重力与阻力，碰撞回弹系数为 75%。声音使用独立字幕和 1.21.1 现有音频。 实际游戏规则回执（隔离测试档案 `wilderness-nature-rules-20261209-003908/result.json`） · [Java 交易参考](https://minecraft.wiki/w/Wandering_Trader) · [Java 架形蘑菇规则](https://minecraft.wiki/w/Shelf_Mushroom)

本轮采用 Java 26.3 数据中的群系配色、动物权重和树种比例。每区块平均尝试六次生成，以站立的三色杨木为主，穿插倒木和少量云杉。站立杨木可沿树干长出架形蘑菇，倒木包含直立树桩和 4–7 节横卧树干。 [Java 26.3 正式群系数据](https://raw.githubusercontent.com/misode/mcmeta/26.3-data/data/minecraft/worldgen/biome/dappled_forest.json) · [树种权重](https://raw.githubusercontent.com/misode/mcmeta/26.3-data/data/minecraft/worldgen/feature/trees_dappled_forest.json)

最终生态候选 `d6d71543eb053211344489dd672358a7c4b4b1846cb6caaa066a17b8b774f1bc` 从空世界重跑。33 个区块含斑斓森林，30 个含杨木，红、橙、黄叶分别出现在 28、28、21 个区块，红灌木 22、架形蘑菇 20。落盘找到三处由树桩、断开一格和 4–6 节横卧树干组成的结构。重跑了施骨粉、掉落、炖菜和重启回读。 最终生态记录（隔离测试档案 `wilderness-nature-20261209-004254/result.json`） · 自然倒木坐标（隔离测试档案 `wilderness-nature-20261209-004254/fallen-poplar-readback.json`）

群系气候分布采用 TerraBlender 的 1.21.1 等效配置。树冠、植物外观和架形蘑菇音色以现版渲染和资源近似。完整生产模组组合、新旧区块接缝和生产服环境验证有各自记录。

[Minecraft Java 26.3 官方说明](https://www.minecraft.net/en-us/article/minecraft-java-edition-26-3)
