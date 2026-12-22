# 从 Mechanomania 原包重建 3.4.0-RC3 的可验证部分

这条路径不读取 Motiquies RC2、RC3 压缩包或已安装的 Motiquies 实例。仓库只保存自主实现的变换、文件名、依赖定位信息和摘要。原作与第三方资源由使用者从有权访问的渠道取得。授权范围见[上游归属说明](../../docs/UPSTREAM-MECHANOMANIA.md)。

`build.py` 是总入口，其余 34 个 Python 辅助模块的分工与阅读顺序见
[模块地图](MODULES.md)；整个仓库的目录说明见
[项目结构](../../docs/PROJECT-STRUCTURE.md)，3.4.1 完整流程见
[3.4.1 双端重建入口](../stable-3.4.1/README.md)。

**当前输出仍有缺口，不能当成发布包或直接开服。** 客户端对照标准 ZIP 内的 4,874 个文件，服务端对照隔离样本的 258 个模组与 3,746 个玩法文件。完整服务端还需要加载器、运行配置与部署环境。玩家数据、生产世界和密钥不在范围内。

## 准备

1. 从 [Mechanomania 官方页面](https://www.curseforge.com/minecraft/modpacks/mechanomania)获取 1.1.13.1。使用支持 CurseForge 的启动器按原包清单取得依赖。原包 SHA-256 以及 199 个项目 ID、文件 ID 和摘要在 [inputs.json](inputs.json)。
2. 准备 Python 3.14 和 Java 21.0.10。将原包依赖放到仓库外的独立目录。文件可重命名，保留 .jar 或 .zip 后缀。另可运行下方 fetch.py 取得 Modrinth、CurseForge、FTB、Veil 和 MineAstr 官方原件，每项均检查 SHA-256 与 SHA-512。下载失败时保留已校验文件，可重复运行。[梦想与欲望](https://www.curseforge.com/minecraft/mc-mods/create-dreams-desires/files/8037481)的 2.3a-BETA 从作者的 Modrinth 入口下载，供本机服务端复建使用。客户端清单仍引用 CurseForge 项目 864781 的文件 8037481。两个入口的原件哈希一致，仓库不分发 JAR。
3. 可选参数 --vanilla 指向本机 NeoForge 安装生成的 client-1.21.1-20240808.144430-extra.jar。可选参数 --sdk 指向平铺的开发依赖目录，要求文件名和摘要同时匹配。基础集合是 [modules/rc3](../../modules/rc3/) 中 updater、synaxis-survival-wiring、synaxis-panel-owner、jewelry-guide 与 teleport-guard 五份 dependencies.lock.json 的 classpath 并集。缺少 SDK 时省略此参数，工具会保留对应缺口。
4. 补齐 [components.json](components.json) 所列八个模块的 classpath 后，工具可额外编译 GD656 在线名单、反射缓存、幻翼流体、陶罐、Railways 贴图、动态 JEI、Sable 传送门兼容和地图朝向组件。地图的三枚方向标记由本项目的 [独立绘制脚本](draw_map_markers.py) 在本机生成。十三个组件合计使用 36 个去重后的开发依赖。Railways 编译输入使用本工具从上游 JAR 修订得到的版本，可先不传 --sdk 构建一次，再从新输出的 client/overrides/mods 取用。编译器会验证每个类的摘要，打包器按历史顺序、压缩参数及元数据还原后再验证整个 JAR。历史二进制中的许可字段不改变公开源码的许可。

5. 若要同时重建两份 Patchouli 客户端兼容补丁，追加 `--book-sdk ../book-sdk` 并指定 `--java-home`。按[图标补丁](../../modules/patchouli-flagged-icons/dependencies.lock.json)和[快捷键补丁](../../modules/patchouli-jei-keys/dependencies.lock.json)的相对路径和摘要准备依赖。将上游的 Patchouli 和 JEI 放在 `book-sdk/game/mods`，将锁定的开发库放在 `book-sdk/original/.minecraft/libraries`。工具执行原模块的编译和测试，按 RC3 的 NeoForge 21.1.248 声明重新打包，并校验完整 JAR。未提供此选项时保留这两个缺口。

6. 使用可选参数 `--dummy-sdk ../dummy-sdk` 和 `--java-home` 复建 RC3 双端的训练假人依赖及服务端日志修复组件。按[依赖清单](../../modules/server-guards/dummy-damage-log-fix/dependencies.lock.json)将 [Powerful Dummy 0.0.9-hotfix](https://www.curseforge.com/minecraft/mc-mods/powerful-dummy/files/8232901) 和 Sponge Mixin 放进同一目录。工具校验官方原件和编译输出的摘要。省略这个目录时，客户端少一个文件，服务端少两个。上游包的 0.0.10 不能替代 RC3 使用的 0.0.9-hotfix。

7. 安卓轻量组件使用[公开菜单源码](../../modules/rc3/menus/)编译得到的 53 个已校验类。在基础 SDK 补入菜单依赖清单锁定的 maven-artifact 3.8.5、LWJGL 与 LWJGL GLFW 3.3.3。使用上游原包的 Iris 1.8.14-beta.1 接口和 [DH 3.2.0-b](https://modrinth.com/mod/distanthorizons/version/ZpKb4kZp) 编译。该 Iris 仅用于编译，不能用它替换 RC3 的本地光影运行库。工具核验全部十个类和完整轻量组件 JAR。完整菜单另需第 15 项的授权品牌原图。

8. 使用 `--guard-sdk ../guard-sdk`，同时提供 `--sdk` 和 `--java-home`，可从[保护组件源码](../../modules/server-guards/)重建两端共用的五个 JAR。包括 CC:Tweaked 启停保护、车厢朝向、溜槽卸载保护、高度图兼容和路标与火焰规则。按各模块的 `dependencies.lock.json` 提供编译依赖。在本轮基础 SDK 之外，补充 NeoForge 21.1.241 的 client、universal 和 error_prone_annotations 2.18.0。CC:Tweaked 1.120.0 优先复用已校验的下载缓存，也可放入补充 SDK。用 JDK 21.0.10 编译并压缩，最后逐个核对两端锁定的 SHA-256。

   `guard-builds` 保留包含许可的公开版 JAR 和编译凭据。`client/notices` 与 `server/notices` 分别保留全部署名及许可，包括 Create 原许可。历史格式文件用于本地逐字节比对，勿脱离许可文件单独分发。额外的许可文件不计入历史目标数。

9. 可选的 `--carrier-client ../minecraft-1.21.11.jar` 用于[旧内容保护组件](../../modules/server-guards/deferred-content-protection/)，需要上一步的编译环境。在补充 SDK 中加入依赖表指定的 jsr305 3.0.2 和 JetBrains annotations 24.1.0。提供你通过官方启动器取得的 [Java 版 1.21.11](https://www.minecraft.net/en-us/article/minecraft-java-edition-1-21-11) 原版客户端 JAR，SHA-256 为 `1473c9489ac50fda3c435049a76a70d61a10b8610db27f5ba9d8756b686cd3bd`。主游戏仍为 1.21.1，`--vanilla` 的输入要求不变。

   工具仅在本机按历史编码读取两项原版资源，逐项验证，再用编译所得文件核对双端的整个 JAR。仓库不包含这些资源，许可不随本项目变更。输出仅供本机比对，不要上传含有原版素材的文件。缺少该参数时跳过这一项。

10. 画框使用 `--painting-source ../ImmersivePaintings --painting-sdk ../painting-sdk`、基础 SDK 和 `--java-home`。取 [NeoForge 移植版的固定提交](https://github.com/Motiquies/ImmersivePaintings/tree/0d407af721a4ebbe1beb115c594ac0709741fa51) 并解压，将包含 `gradle.properties` 的目录交给工具。按[画框锁文件](painting.lock.json)的 sdk 节准备四份 TwelveMonkeys 3.12.0、annotations 24.1.0、lwjgl-tinyfd 3.3.3 及 Fzzy Config 0.7.6 的 NeoForge 版。校验过的缓存可直接供应 Fzzy Config。原包的 KotlinForForge 可提供额外的编译期注解。无需安装旧版动静交映客户端。

    工具从原始工程编译 90 个服务端类，用[保留原色的源码改动](../../modules/rc3/painting-key/rgb-delta.json)及 F7 交互代码生成 91 个客户端类。输出目录 `painting-build` 下的 `server-source` 和 `client-source` 是分开的工程。检查修改时请用后者。按历史字节复现的客户端 JAR 内置源码 ZIP 沿用了修改原色功能前的五个 Java 文件，单独解压这个 ZIP 会缺少改动。另见[源码补正记录和许可](../../modules/rc3/painting-key/SOURCE-NOTES.md)。

11. 使用 `--server-resources` 和 `--java-home` 可以生成三份仅在服务器端使用的资源修订。构建器先输出未经这三项修改的客户端文件，再按原件的 SHA-256 选择 [Create Dragons Plus](../../modules/server-overlays/create-dragons-plus-server-resources/)、[Kaleidoscope Nether](../../modules/server-overlays/kaleidoscope-nether-server-resources/) 和 [Yuushya](../../modules/server-overlays/yuushya-patchouli-safe/) 的输入。前两件可由本次客户端构建提供，Yuushya 原件从 `--cache` 提供。各模块校验工具版本、原件与成品，证据写入 `resource-builds`。缺少原件会留在未完成清单中。

12. 双端共用的四项修改使用 `--shared-sdk ../shared-sdk --cache ../originals --hotbath-source ../ExtraEventsRegister.java` 并提供 `--java-home`。将四个作者原件放入 originals。每个模块的 `UPSTREAM.md` 和 `dependencies.lock.json` 记录来源、依赖和适用的编译环境。

    - [Content Backport 1.5](../../modules/server-overlays/backport-cat-serializer/) 使用单独取得的 [8203022](https://www.curseforge.com/minecraft/mc-mods/content-backport/files/8203022) 和 ASM 9.7.1。保留原项目的授权争议说明。
    - [Hot Bath 3.0.0](../../modules/server-overlays/hotbath-registry-fix/) 使用原件 [7300421](https://www.curseforge.com/minecraft/mc-mods/hotbath/files/7300421) 和[指定提交的 Java 源文件](https://github.com/CrabMods/hotBath/blob/5e382931c20744b2ffe43abc26b917e59f7a21cd/src/main/java/com/crabmod/hotbath/registers/ExtraEventsRegister.java)，保留 LF 换行。单项工具核对修改内容后，组合构建再从这些内容生成与历史字节一致的容器。完整上游源码和 GPL 许可仍须保留。
    - [Tracks 1.0.1](../../modules/server-overlays/tracks-block-tag-fix/) 使用原件 [7968280](https://www.curseforge.com/minecraft/mc-mods/create-tracks/files/7968280)。双端沿用原文件名，内容按修订后的摘要核验。
    - [WorldEdit 7.3.8](../../modules/server-overlays/worldedit-direction/) 使用原件 [5830452](https://www.curseforge.com/minecraft/mc-mods/worldedit/files/5830452) 和单独取得的锁定服务端开发库。原始 GPL 代码和许可说明见组件目录。

    构建证据在 `shared-builds`，许可与来源在两端的 `notices` 下。构建工具不会联网或发布原件。校验一致不代表已获准分发成品。缺少某一原件时，只跳过依赖这份原件的修改。

13. 使用 `--codec-sdk ../codec-sdk --cache ../originals` 及 `--java-home` 复建 ZstdNet。准备[官方 1.4.9](https://www.curseforge.com/minecraft/mc-mods/zstdnet/files/8986886)，并按[编译库锁文件](../../modules/server-overlays/zstdnet-production-frame-fix/dependencies.lock.json)提供 ASM 9.8 与 Netty 4.1.97.Final 的 buffer、codec 和 common。另行提供 `--sdk` 时，加入 Netty transport 4.1.97.Final，使用下载缓存内的 [Jade 15.10.6](https://modrinth.com/mod/jade/version/eYz2YBGT) 和本次已生成的 ZstdNet 构建 E31。编译环境继续使用对应锁文件的工具版本。

    [公开补丁](../../modules/server-overlays/zstdnet-production-frame-fix/)保留其单独重建结果与许可。组合构建在 `codec-build` 中保留源码的 SPDX 声明，收起包名下的一个空行，对齐调试行号，再以作者原件的条目顺序重建历史对照 JAR。单独工具的收据描述它自己的输出。历史构建命令仍未找回。[E31 组件](../../modules/common-compat/)在 `e31-build/public` 生成源码版本。对照副本保留 RC3 的 NeoForge 21.1.248 依赖声明和打包格式。两端所需的独立许可位于 `notices`。上述操作均不启动游戏或发送网络消息。

14. 将下方列出的 TerraBlender、SMSN 1.4.3、Create More Package Couriers 与 Fluid Logistics 放入 `--cache`。提供 `--sdk` 后，工具从 Fluid Logistics 1.2.0 提取旧防水纸板方块所需的 13 个资源，与重新编译的两个类打包。也可用 `--legacy-fluid ../fluidlogistics-1.2.0.jar` 单独指定这份原件。信使模组只对一个配方补上 `create_factory_logistics` 加载条件，未改动 Java 类。TerraBlender 用于双端，SMSN 1.4.3 仅匹配客户端。服务端另需其自身版本。以上输出均须通过目标摘要校验。
15. 菜单另有可选参数 `--menu-art ../design/gui`。输入目录直接包含[锁定的 12 张设计原图](menu-assets.lock.json)，须由权利人合法提供。程序使用 `--sdk` 独立复编的 53 个类以及仓库内其余资源，核验整个菜单 JAR。未提供图像时仍可复编菜单类，完整菜单 JAR 留在缺口内。

16. 将其余六份 CurseForge 原件加入专用缓存。[Structure Compass 4.0.0](https://www.curseforge.com/minecraft/mc-mods/structure-compass/files/5439731)、[SMSN 1.4.1](https://www.curseforge.com/minecraft/mc-mods/smsn/files/8012314)、[Iron’s Gems ’n Jewelry 1.6.0](https://www.curseforge.com/minecraft/mc-mods/irons-jewelry/files/7358426)、[铁魔法书与航空学兼容 1.0.4](https://www.curseforge.com/minecraft/mc-mods/irons-spells-n-spellbooks-aeronautics/files/8284717)、[Epic Villages 1.3.0](https://www.curseforge.com/minecraft/mc-mods/epic-villages/files/7996778)、[Maidsoul Kitchen 0.2.0](https://www.curseforge.com/minecraft/mc-mods/maidsoul-kitchen-neoforge-updated/files/9415124)。其中 SMSN 1.4.1 供服务端使用，和第 14 项的客户端版本分别锁定。不能用同名近似版本代替。

17. 另外把[女仆餐厅 0.2.9](https://www.curseforge.com/minecraft/mc-mods/maid-restaurant/files/8422238) 与[建筑之杖 KOTS 2.16.9](https://www.curseforge.com/minecraft/mc-mods/construction-wand-kots/files/8317049)的原件放进缓存。女仆餐厅的实际下载文件名是 `maid_restaurant-0.2.9.jar`。只修正其模组描述中的四个版本字段，保留另外 288 个条目。
18. 建筑之杖需要 `--java-home` 和[开发依赖清单](../../modules/wand-toms-null-guard/dependencies.lock.json)内三个 ASM 9.8 库。可复用具备这些路径的 `--map-sdk` 或指定 `--wand-sdk ../wand-sdk`。工具先在 `wand-reference` 运行[公开补丁及缺货、空返回值、重复提取等独立测试](../../modules/wand-toms-null-guard/)，再只替换原件中的一个处理类并核对完整历史摘要。重建产物旁的 `notices/wand-toms-null-guard` 保留 MIT 条款、原作者版权与修改声明，须与产物一并保留。带内嵌许可的独立构建也保留在 `wand-reference`。以上测试未启动完整游戏。

19. [女仆餐厅工作点 1.1.0](../../modules/restaurant-workpoint/rc3/)的八个依赖中，六个来自 --sdk，另两个是第 17 项生成的女仆餐厅和上游 8061852 的东方女仆原件。提供 --java-home 后，工具从源码编译汤锅、炒锅与注册入口，逐个核对三个类，再比对两端完整 JAR。请同时保留 notices/restaurant-workpoint 下的许可和署名文件。旧版 1.0.0 的独立入口不变。

20. 客户端使用 [MineAstr v0.8](https://github.com/Motiquies/MineAstr/releases/tag/v0.8) 的 mineastr-neoforge-1.21.1-0.8.jar。下载器仅接受该附件的一次指定跳转。下载失败时，可从发行页手动取得原件并放进缓存。不要用其他版本或源码包替代。这项是使用公开发行件复建客户端，未验证从 MineAstr 源码重新编译。

21. 如要对照旧版的九份菜单主题，把 [FancyMenu 3.9.10 NeoForge](https://modrinth.com/mod/fancymenu/version/3.9.10-1.21.1-neoforge) 原件放在仓库外，指定 `--theme-source ../fancymenu_neoforge_3.9.10_MC_1.21.1.jar`，同时提供 `--java-home` 与 `--sdk`。由[导出程序](menu_themes.py)核对原件、MC 开发库、Brigadier、Gson 和 Log4j API 的 SHA-256，随后在临时目录调用原版主题序列化接口。缺省时保留九个缺口。只复原 RC3 旧配置，不将 FancyMenu 加入运行模组，也不分发作者主题。
22. 需要还原早期迁移组件时，使用已整合进公开仓库的迁移快照：把 `archive/migration-baseline` 传给 `--migration-sources`，配合 `--sdk`、`--guard-sdk` 和 `--java-home`。工具读取 [迁移输入锁](migration-inputs.json) 指定的文件，校验后从源码编译复活视角、快乐恶魂和万象下界兼容组件，并重建 Create Nerfad 与 Potted Farms。每个 JAR 都需同时命中两端的锁定摘要。没有 `--guard-sdk` 时跳过快乐恶魂和万象下界。4 个锁定 PNG 由 [迁移资产清单](migration-assets.json) 登记，可用 `python -B rebuild/from-upstream/fetch.py <cache-dir>` 下载，或把已有文件放进任一 `--cache` 目录；`migration_inputs.source()` 会按 SHA-256 查找。原作者及资源许可沿用对应项目，外部输入留在本机。完整快照、历史配置和其他未复制文本的查找方式见 [迁移仓库整合说明](../../docs/MIGRATION-REPO-INTEGRATION.md)。
23. 上述迁移源也用于生成三份 RC3 客户端历史默认设置。它们只用于发行件比对，不能拿来覆盖正在运行的认证配置。TaCZ 四份设置由锁定的 1.2.0-hotfix 原件和历史选项生成。两份语音设置使用 [Simple Voice Chat 2.6.21](https://modrinth.com/mod/simple-voice-chat/version/dbzBkplC) 的配置说明。该原件只作为编译输入，不会被加入成品。所有配置均逐文件核对目标 SHA-256。


[仓储设置](storage_defaults.py)从[公开的 Config.java](../../modules/server-mods/tom-storage-performance/src/main/java/com/tom/storagemod/Config.java)解析两份默认配置，输出随附 Tom 的 MIT 许可。仅生成设置，仓储 JAR 仍独立核对。DH 配置以锁定的 3.2.0-b 为说明文字来源，同时保留历史选项和旧版 LOD 注释差异。

新装配置在 `overrides/configureddefaults/options.txt` 中生成。使用版本号 3955，开启自动跳跃并将音乐音量设为 0。E 打开物品栏，V 打开机械动力背包，B 打开汤姆存储终端，新建路标点与 Iris 重载均不指定按键。工具只在新建输出目录写入预设，不读写玩家个人配置。另用程序生成输入法、聊天图片、两份画框设置、动作按键、Modern UI 启动、语音分类音量与 LibJF 文件服务设置。历史配置中的文件服务保持关闭。资源包的初始记录使用固定的 NBT 结构生成。客户端 KubeJS 的 main.js 从上游文件 8083208 内校验过的初始化模板生成，仅有启动示例，没有加入服务端配方。

在仓库根目录运行，将示例路径换成自己的输入，输出目录须尚不存在。

```sh
python -B rebuild/from-upstream/fetch.py ../modrinth
python -B rebuild/from-upstream/build.py --upstream ../Mechanomania-1.1.13.1.zip --cache ../upstream-files --cache ../modrinth --cache ../author --vanilla ../client-1.21.1-20240808.144430-extra.jar --sdk ../sdk --java-home ../jdk21 --output ../stage
```

24. [历史菜单设置](archived_menu.py)从第 21 项原件以及 [Drippy 3.1.5](https://modrinth.com/mod/drippy-loading-screen/version/MVgsDsSB)、[Rinku 3.0.1](https://modrinth.com/mod/rinku/version/fl34WaN6) 的常量表读取配置键，按历史顺序复现四份停用设置。后两项由 fetch.py 获取，放入 --cache 即可。只读这两个外部原件，不运行浏览器，不把这两个模组加入客户端。历史配置只作对照，请勿复制给在用的浏览器或激活旧版组件。
25. [TrueUUID 1.2.1](trueuuid_build.py) 使用第 22 项的外部迁移工程。给 --protocol-jdk 提供 JDK 17.0.18，--java-home 使用 JDK 21.0.10。前者编译协议层并选用 releaseHooks，后者编译 NeoForge 适配和展示层。[依赖锁](trueuuid.lock.json)列出源码、依赖与归档顺序。在 --sdk、--guard-sdk、--codec-sdk 之外用 --uuid-sdk 指向其余类库的平铺目录，包括 NightConfig core-3.8.3.jar。只读取外部源码，保留原项目许可和署名。已核对 104 个类及完整归档，没有运行登录测试。

## 从公开源码与模组原件补齐的部分

[生成器](community_defaults.py)重建两份已随客户端发布的玩法配方、八份首装偏好和三份发行说明。历史说明按当时的版本还原，不能用作当前版本的教程。服务端沿用两份配方，所有玩法文件都存在时会额外验证整个路径和摘要清单。

[配置转换](profile_templates.py)通过 [配置模板](profile-templates.json) 从校验过的模组原件读取说明文字。每个数组片段给出成员索引、字节位置和长度。配置键值、换行和注释组合后再次校验。Konkrete 的四份本地化文件只做换行规范化。此外，从锁定的 Chloride 1.8.1 内嵌的 WaterConfig 1.0.0.2 读取 7 条说明并生成默认设置。内嵌库摘要和输出配置摘要均须匹配。共 19 项，缺少输入的项目保持缺失。不会读取玩家实例。

[搜索兼容层](search_isolation.py)使用 [Tom 与 JEI 搜索隔离源码](../../modules/tom-jei-isolation/)。使用 --sdk 和 --java-home，按该模块锁提供 JEI、Mixin、Minecraft、Loader 和 Mergetool。Tom 是用类名指定的目标，客户端清单中的目标哈希必须与模块锁一致。单独复编桥接层不依赖 Tom 的实现，运行仍需对应的 Tom 模组。复现历史 JAR 时恢复当时的元数据，MIT 许可放在 search-isolation 目录。再分发时保留许可。

### C6C、稻草人兼容和动作设置

[C6C 双端重建](core_profiles.py)只使用主线清单的 9028046 原件。两端均排除两个已停用的复活联动。客户端另排除三个菜单混入和五份会覆盖主界面的资源。工具验证两个语言文件仅含 menu.online 键，再核对两份 JAR 的完整 SHA-256。不会替代 Motiquies 主菜单组件。

[稻草人旧存档兼容](scarecrow.py)沿用第 8 项的 --guard-sdk、--sdk 和 --java-home。该模块只把万象厨房的稻草人类用作 Mixin 的类字面量。通过清单中锁定的 8945532 原件提供编译符号，复编三个类并校验双端历史 JAR。原组件的独立构建依赖锁保持不变。实际运行仍需清单中的万象厨房 1.4.1.7 migration.3，不能把编译依赖装成运行依赖。

[动作设置生成器](animation_settings.py)按发行时的数值和绑定顺序构造五份 Punchy 配置，不包含动画包、模型或玩家资料。生成过程不读取或写入玩家实例。

### 可选的 Yuushya Townscape 客户端复建

[客户端语言转换](townscape_client.py)需要先启用 --server-resources，再追加 --yuushya-winrar 参数并传入本机合法安装的 WinRAR.exe 的路径。Windows 验证环境为 WinRAR 7.22.0，程序 SHA-256 为 dc0291966214c8794c72e946f18c3e945c3c8a5217754fd033106a1252e43d69。工具使用 12 个压缩线程和 ZIP 普通压缩，只处理两份本地语言文件。切换线程数也可能改变压缩流。未提供该工具时保留三项客户端缺口，不影响服务端资源变换。仓库未提供该软件及任何压缩流。

使用[原作者的 Yuushya Townscape](https://yuushya.com/townscape/)及[上游说明和许可](../../modules/server-overlays/yuushya-patchouli-safe/UPSTREAM.md)。客户端调整进服时出现的提示，在独立的语言覆盖中保留反欺诈提醒。完整原始声明、署名、许可和变更记录保存在 client/notices/yuushya-townscape。此处两份改写提示及在本地生成的改编资源适用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)。保留作者署名、原作链接和变更说明。开源代码不授予额外的资源分发权，复建结果仅作本地核对。

## 旧版主线与航空学分支

这部分依靠独立的上游版本。无需以前的 Motiquies 发行包、整合后的 Ultimate 分支、玩家实例、世界或运营目录。只有主线 1.1.13.1 时，请保留未复现清单。用 `--history-upstream` 分别指定自己有权使用的旧 ZIP，文件名可更改。[历史输入锁](history.lock.json)逐个列出原包 SHA-256 和可读取的成员。工具拒绝未知归档、重复传入同一归档、成员缺失和重复路径。只把与 RC3 目标哈希相同的内容写入新输出，重叠文件只计一次。

| 自备输入 | 直接匹配的客户端文件 | 用途 |
|---|---:|---|
| [Mechanomania 1.1.11.1](https://www.curseforge.com/minecraft/modpacks/mechanomania/files/all) | 4 | 旧配置与历史任务文本 |
| Mechanomania 航空学 0.0.8 | 45 | 38 个配置、2 份语言文件、3 个模组与 2 份原有光影归档 |
| Mechanomania 航空学 0.0.10 | 37 | 35 个配置、2 份语言文件。不能替代 0.0.8 的三个模组 |

1.1.11.1 和 0.0.8 合计直接匹配 47 份客户端文件。加入 0.0.10 不会重复计数。历史文件还原不启用 FTB Quests。航空学和 Sable 两个模组也与服务端清单一致。两份航空学原包均已在本地核对，目前没有确认公众可以直接下载且哈希一致的入口。本仓库不托管这些文件，不对旧分支的再分发作授权承诺。

上述数字不含另外五个由[配置转换工具](history_settings.py)生成的文件。航空学分支提供 ComputerCraft 和控制器的配置模板。0.0.8 另含 Xaero 实体雷达模板。ComputerCraft 和 Xaero 仅调整顺序，工具会解析验证配置值不变。控制器在主菜单的配置按钮行号设为 0。1.1.11.1 或 0.0.10 的 JEI 模板与已校验的 JEI 19.44.0.403 原件一起生成客户端与调试配置。中文名称和说明直接读取本机依赖，未提供正确 JEI 版本时保留两项缺口。只写入新目录。

用 0.0.8 时，若平铺的 `--sdk` 缺少指定的 Sable，工具会从锁定的旧包临时配齐。控制学面板、控制线缆与荒野传送门兼容组件共享此输入。临时目录只使用清单中按名称和摘要核对过的依赖，在退出时清理。若原 SDK 已有同名文件但内容不同会报错，不覆盖已有文件。

[DH 与 Iris 兼容层](../../modules/dh-iris-pass-compat/)需要 `--pass-sdk` 和 `--java-home`，以及 0.0.8 里的 Iris 和锁定的 DH 3.2.0-b。按[模块锁](../../modules/dh-iris-pass-compat/dependencies.lock.json)提供 original/.minecraft/libraries 下的 127 份库，也可复用具备这些库的 `--book-sdk` 目录。工具运行独立构建、边界检查与八项适配器测试，核对两个类和整个 RC3 客户端 JAR。完整的第一方许可说明见 `client/notices/dh-iris-pass-compat`。这些步骤没有验证实际显卡或光影画面。

在上面命令中追加以下参数。已有 1.1.12.0 的 `--legacy-upstream` 参数仍可保留。

```text
--history-upstream ../Mechanomania-1.1.11.1.zip --history-upstream ../Mechanomania-航空学-0.0.8.zip --pass-sdk ../book-sdk
```

## 地图同步与迁移

向上述 build.py 命令追加以下参数。前三项配合 --sdk 和 --java-home 重建地图两端，最后一项可选，用于重建客户端迁移组件。

```text
--map-sdk ../map-sdk --map-source ../MapSyncer-for-XaeroWorldmap-1.0.4beta2 --map-base ../mapsyncer-1.0.4beta2-neoforge-1.21.jar --migration-sdk ../migration-sdk
```

- 原件来自 [MapSyncer 1.0.4beta2](https://github.com/RuoChennn/MapSyncer-for-XaeroWorldmap/releases/tag/1.0.4beta2)。使用该标签的源码归档并保持原始换行，源码根目录应包含 libs/core。按[地图模块说明](../../modules/mapsync-hybrid-server/README.md)准备锁定版本的编译库。基础 SDK 需要 slf4j-api-2.0.9.jar。
- 服务端先生成 stage6i，再应用快照、续传和带宽修复。客户端先从原件构建旧的兼容快照，再应用 [RC3 的区域文件读取修改](map-zip/README.md)。两端产物分别核对完整 SHA-256。测试使用本地合成 ZIP，需支持 JFR 及稀疏文件。
- 按[迁移依赖清单](../../modules/client-data-migration/dependencies.lock.json)提供开发库和两个 Xaero 模组。无需自行准备 Motiquies 的 MapSyncer。工具在新目录中为编译器放入刚生成的兼容快照，忽略外部 SDK 中同名的文件，运行迁移组件测试。RC3 客户端最终安装目标使用完成 ZIP 读取修改的版本。两个文件同名，摘要不同。

## 补齐官方依赖

下载器支持 121 个 Modrinth 文件、15 个 CurseForge 文件、2 个 FTB 官方 Maven 文件、1 个 MineAstr 发行件与 1 个 [Veil 4.1.3 Maven 原件](https://maven.blamejared.com/foundry/veil/veil-neoforge-1.21.1/4.1.3/)。Veil 使用 NeoForge 的运行时 JAR，下载器只接受清单指定的 4.1.3 路径。若自动请求失败，可手动取得第 16 和 17 项的文件，其余入口为 [AeroWorks 1.2.11](https://www.curseforge.com/minecraft/mc-mods/create-aeroworks/files/8185390)、[Cosmetic Armor Reworked 1.21.1 v1](https://www.curseforge.com/minecraft/mc-mods/cosmetic-armor-reworked/files/5610814)、[Modular Golems 3.1.40](https://www.curseforge.com/minecraft/mc-mods/modulargolems/files/8237400)、[TerraBlender 4.1.0.8](https://www.curseforge.com/minecraft/mc-mods/terrablender-neoforge/files/6054947)、[SMSN 1.4.3](https://www.curseforge.com/minecraft/mc-mods/smsn/files/8399041)、[Create More Package Couriers 2.3.0](https://www.curseforge.com/minecraft/mc-mods/create-more-package-couriers/files/8127223) 和 [Fluid Logistics 1.2.0](https://www.curseforge.com/minecraft/mc-mods/create-fluidlogistic/files/8379522)，放进单独的目录并作为 `--cache` 传给 build.py。重建时按 SHA-256 核对文件，自动下载时额外核对 SHA-512。

FTB 官方仓库提供 [FTB Library 2101.1.34](https://maven.ftb.dev/releases/dev/ftb/mods/ftb-library-neoforge/2101.1.34/) 和 [FTB Ultimine 2101.1.15](https://maven.ftb.dev/releases/dev/ftb/mods/ftb-ultimine-neoforge/2101.1.15/)。两者均用于客户端和服务端。手动准备时选择常规 JAR，源码和文档归档无法通过摘要校验。

原服务端清单中的 Cosmetic Armor Reworked 有两个文件名，摘要相同。只需下载一次。还原工具按原清单写入两个位置，因此这三个原件共对应三个客户端文件和四个服务端文件。该结果用于归档对照，实际开服前需要另行检查重复模组。

## 补充原件

完整复核还用到下列可选输入。将公开原件分别放在仓库外，不能以已安装实例充当缓存。

- 可向 build.py 追加 `--legacy-upstream ../Mechanomania-1.1.12.0.zip`。从[上游旧版发布页](https://www.curseforge.com/minecraft/modpacks/mechanomania/files/8783720)取得文件。工具先核验整个归档的 SHA-256，再按白名单读取客户端排序、旧生活章节配置和纸飞机零件配方，并逐项比对 RC3 摘要。旧章节只用于还原配置，不会安装 FTB Quests。另读取旧版 C2ME 配置，只校正与原始环境相关的三处注释数字，保留所有生效值。省略旧包会少四个客户端文件和一个服务端玩法文件。
- 可追加 `--cache ../speedplus`。在该目录放入 [SpeedPlus 0.1.0 原件](https://github.com/cxykevin/createspeedplus/releases/download/v0.1.0/createspeedplus-0.1.0.jar)、同一标签下的 [LICENSE](https://raw.githubusercontent.com/cxykevin/createspeedplus/v0.1.0/LICENSE) 和 GNU 发布的 [gpl-3.0.txt](https://www.gnu.org/licenses/gpl-3.0.txt)。两个许可文件保留所示文件名，放在该目录顶层。构建时匹配两端的模组摘要，并核验许可文件。Factory Controller 的许可直接取自已验证的模组。
- [notices.json](notices.json) 保存本项目随包附带的三份归属声明。另两份许可取自公开模块。工具同时按目标值生成七个短配置，所有输出均受发布清单约束。

## 看懂结果

上次全量复核从空目录生成文件，使用了地图、迁移、轻量组件、保护组件的依赖、两个版本的原版输入、画框源码与依赖、三项服务端资源修订、六项双端修订和第 14 项的四份上游原件、第 16 项的六份原件、第 17 项两份原件、工作点源码、MineAstr 0.8 和 Veil 4.1.3。另有第 21 项的原始主题依赖、上游 1.1.11.1、航空学 0.0.8 与 DH 兼容层编译库。还启用了上述 WinRAR 本地转换。未提供私有菜单图像。本次加入第 24、25 项后，客户端 4,874 个目标文件有 4,841 个摘要一致。服务端 258 个模组有 243 个一致，3,746 个玩法文件全部一致。三组按文件计数，不能据此判断能否启动。未把 Motiquies 旧发行包用作输入。不同机器的实际覆盖取决于可用原件和开发依赖。

[安装配置](pack_settings.py)生成六份默认选项，从上游模板推导五项属性范围，并还原 Flywheel、铁魔法书和 ModernFix 的配置差异。只写入新输出目录，现有玩家实例不会被读取或覆盖。

- 工具逐项校验写出的文件。输出目录含 client、server 和 coverage.json。退出码 2 表示仍缺输入或规则，unresolved 给出目标路径与预期 SHA-256。输入错误、内容不符和已有输出目录都会中断构建。只把全部校验完成后的报告作为证据。
- [configs.json](configs.json) 记录 36 份上游配置文件的原行索引、换行方式和局部变更。数字索引从 0 开始，字符串是目标值。仅对锁定版本应用，并对每份输出再次核验。
- 探索维度沿用 Mechanomania 的数据，在本机迁移引用。主世界使用本机原版数据。工具还会从东方女仆原件提取指定资源，重新生成七份修订 JAR 和客户端清单，并按服务端目标应用高度与标签差异。末地城战利品沿用上游 1.1.13.1 的物品标识和池结构，应用本服航空分支的四个新增池、数量和概率差异，并还原混合换行。输入脚本和输出文件分别核验。
- 服务端登记的配方已全部匹配。客户端仍缺部分模组、历史菜单布局、资源和配置。第三方依赖无法取得、旧版独有资源和未确认公开权限的内容均保留为缺口。此路径尚未生成完整标准包、便携包或生产服镜像。

## 可选的电脑端性能实验

dh_budget.py 与重建流程分开运行。完全退出游戏后执行 `python -B rebuild/from-upstream/dh_budget.py <实例目录>/config/DistantHorizons.toml`，追加 `--undo` 恢复。只接受三项原值为 4、"1.0"、5 的文件，将线程数、运行比例和优先级调整为 1、"0.5"、4，旁边保留 .pre-budget.bak。配置有其他改动时拒绝自动回滚。保留远景与地图同步，初次生成和加载远景可能更慢。此实验不改变发行版目标哈希。

## 正式客户端重建进度

这套公开构建规则以 RC3 为历史目标。以正式 3.4.0 客户端校验清单另行对照时，应分别记录上游输入缺失、已生成文件差异和本服源码缺项。

旧缓存缺少东方女仆 1.5.3 原件时，会连带缺少 1212 个内部资源。通过[作者发布页](https://www.curseforge.com/minecraft/mc-mods/touhou-little-maid/files/8061852)取得文件 8061852，把 JAR 放进单独的缓存目录，再追加一个 --cache 参数。构建器按 inputs.json 校验原件并提取指定文件，仓库无需额外分发资源。

补齐依赖时以 inputs.json 的上游发布入口和摘要为准。已有锁定原件的目录可再传一个 --cache，工具会只接受匹配锁的原件。Mechanomania 1.1.12.0 官方包可作为 --legacy-upstream 输入，补回正式版采用的旧物品排序和任务章节配置。复编模组时应把输出 JAR 与目标发布摘要对照。历史版本编译成功后仍需核对正式版摘要。公开构建器可复现已公开的部分，正式 3.4.0 完整重建尚未通过验收。
