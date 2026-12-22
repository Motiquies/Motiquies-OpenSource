# 从 RC2 重建 Motiquies 3.4.0-RC3

[客户端发行页](https://github.com/Motiquies/Motiquies-web/releases/tag/v3.4.0-RC3) · [官网说明](https://motiquies.yuchan.moe/server-download.html#release-3-4-0-rc3) · [模块与许可](../../modules/rc3/) · [复现范围](../../docs/REPRODUCTION-GAPS.md) · [电脑帧时间](desktop.md)

## 复现结果

在 Windows 上用下列输入重建两个客户端 ZIP 和沿用的 RC2 服务端升级 TAR。三个输出按完整文件核验。脚本不读取 RC3 完整包，也不会访问生产服。校验不通过时请弃用该次输出。

| 产物 | SHA-256 |
|---|---|
| Motiquies-3.4.0-RC3-CurseForge.zip | 4cb4ed9b1c8de30781f3d053cf11523454dc745a402c448798d85ce35eac7c93 |
| Motiquies-3.4.0-RC3-PCL2-portable.zip | c66e8170728cbdeed3a799d945c04701acbb6c983e5dbe0781e117347d71000e |
| server-overlay.tar | 46f27febcb5890bad31e611ff7ea39ec52b86fb75ee92db961d472eb63115feb |

服务端以**隔离验收样本**为对照。重建 258 个模组文件和 3,746 个玩法文件，按相对路径及每个文件的 SHA-256 生成集合指纹。结果见 [release.lock.json](release.lock.json) 的 sampleServer 与 gameplay。此处还不包含完整开服环境。生产连接、世界、账号、权限与私钥不进入公开仓库。运营插件、配置模板、启动参数和部分外部依赖的获取方式仍须补齐。不要覆盖正在运行的实例。

## 准备外部输入

1. 下载 [RC2 标准 ZIP 和可选的 PCL2 便携版](https://github.com/Motiquies/Motiquies-web/releases/tag/v3.4.0-RC2)。使用原始发行文件。网站拼装的 Local 版、解压重压的文件和游玩目录会被拒绝。原始 SHA-256 见锁文件中的 base。
2. 使用 Temurin 21.0.10+7 和 Windows CPython 3.14.6，压缩库报告为 `1.3.1.zlib-ng`。压缩器与写入分块会影响字节结果。其他系统尚未验证。
3. 取得 [Immersive Paintings 的固定提交](https://github.com/Motiquies/ImmersivePaintings/tree/0d407af721a4ebbe1beb115c594ac0709741fa51)。脚本读取 585 个锁定输入，在外部构建目录合入三个 Java 源、四份语言改动和一份修改记录，重建随 JAR 提供的 GPL 对应源码。网页背景、游戏资源与菜单图像沿用本地合法输入。
4. 依照[模块说明](../../modules/rc3/)把依赖放入仓库外的平铺 SDK 目录。下表列出完整测试使用的 23 个外部编译输入。其余依赖取自原包或本轮重建的菜单。游戏和 NeoForge 库请由本机启动器安装，内嵌依赖从本地原件获得。
5. 生成服务端升级包需另备「梦想与欲望」原件，CurseForge 项目 864781，文件 8037481。请从[作者渠道](https://www.curseforge.com/minecraft/mc-mods/create-dreams-desires/files/8037481)按许可取得，脚本会核对摘要。要组装服务端模组与玩法目录，还需要下列 18 个对应版本的外部文件。部分为既有服务端特定构建，不能假定同名上游文件可替换。

## 执行

从公开仓库根目录运行，以下为 PowerShell 示例。每次选择新的外部输出目录。仅重建标准包可省略 `--portable`、`--dndesires` 与 `--external-mods`。只需构建升级 TAR 时可省略 `--external-mods`。

```powershell
python -B rebuild/rc3/reproduce.py `
  --rc2 ../Motiquies-3.4.0-RC2-CurseForge.zip `
  --portable ../Motiquies-3.4.0-RC2-PCL2-portable.zip `
  --paint ../ImmersivePaintings --sdk ../sdk --java-home ../jdk-21 `
  --dndesires ../DnDesires-1.21.1-2.3a-BETA.jar `
  --external-mods ../server-inputs --output ../rc3-build
```

脚本离线运行。只有进程成功退出且所选输出全部通过指纹检查，结果才有效。保留已发布菜单的确认逻辑用于复现，[候选修正](../../modules/rc3/menus/next/)独立测试。客户端继承 RC2 中未变动文件的压缩数据，重新编译更新器、菜单、轻量预设与画框翻译，保留二进制发行时的原元数据。由此得到的字节一致性依赖 RC2 基线，尚未覆盖从原版 Minecraft 独立生成 RC2 的过程。

服务端从标准包取得 235 个相同内容的模组，另加一个作者分发的依赖，四个重建的服务端组件，以及 18 个外部文件。玩法目录取自原包中的 kubejs、tlm_custom_pack 和 configureddefaults。排除客户端专用项和不适用的配置，恢复 544 格维度高度、苍白橡木标签和锁链挖掘标签。比对不含运行时生成的两个 jsconfig.json 及 web_server.json。服务器升级 TAR 仅含三项差异，必须有相应旧版基线。

## 编译输入

| 文件 | SHA-256 |
|---|---|
| authlib-6.0.54.jar | 319ea7b53b5e52f62ad3e2b81e9db7f0751240edac548bd74f5f19e35dc21a3b |
| AutoRenamingTool-2.0.3-all.jar | 43fcb978664ba04fc0b3b1b1a14eccabb4bc87b7a415e0eb8bdd1c2f12324321 |
| brigadier-1.3.10.jar | c8ee4136e474ac7723ca2b432ec8d1a2bc88ef7d1ec57c314ba9e33cdc83dd75 |
| bus-8.0.5.jar | 705e24f37752809499a5cd0c7dd31eaabf3d933c5d3b2060168e94e9ef62593a |
| client-1.21.1-20240808.144430-srg.jar | a649bd3ce77f122d0f83ae1b37b4b303e662470f928b9bee5fbc76580805ffd4 |
| datafixerupper-8.0.16.jar | ffc138bc2596c291781b0d5e211ccac51f0f2345f27fc2742f335cedf7e2870d |
| gson-2.10.1.jar | 4241c14a7727c34feea6507ec801318a3d4a90f070e4525681079fb94ee4c593 |
| joml-1.10.5.jar | cac9f22f83a7aa33eebda73c16ff5261e3cb4911b6bafcf4c79ea486099d0c9a |
| loader-4.0.43.jar | ba406038d0ce8242391bb23b9974648748d217b67332c0db620fcabf50edbc37 |
| log4j-api-2.22.1.jar | 5d7beae7ff15d8516d6517121d7f12a79a6ac180df64b5fcec55d5be21056e53 |
| logging-1.2.7.jar | 3dc3190204bac5f4184d8405bfe1f724f73a6a15a0d3f36ec7f69e6872c1a76c |
| lwjgl-3.3.3.jar | dc9c7b2d48e8396d68895f8902ffa01e46253de44dfe927533ff09457ebfeec4 |
| lwjgl-glfw-3.3.3.jar | bedc757fd2b1b255146db26b74b9cbd1fcf5644b89b47b104fa721c741604259 |
| maven-artifact-3.8.5.jar | 91172bc294d6eab02fc9f45f4ea01fd0e418962d128cf489abea7b6957d988ee |
| mergetool-2.0.0-api.jar | 0260881294d8b218afe3d673f084d3745a55c28b35205d07d5e62d7f22202a00 |
| mixinextras-neoforge-0.5.3.jar | 9822e773bd9f42d36ed53ea3d67486207291747a7bfacc29beeb92040721bc9b |
| neoforge-21.1.248-client.jar | 01ba27020f208050884661ff393be3c392e02853d91825f9d5f1bb694282e83b |
| neoforge-21.1.248-universal.jar | 90a56f70425711b4e1a4b94ff0c2904ae9f6d74ca6478b3b2152ac794a07b8e5 |
| ponder-neoforge-1.0.82+mc1.21.1.jar | 0cf4611ad853042b689ac386184c5bbe02950efcffddb49e5f604e82baddb0dc |
| Registrate-MC1.21-1.3.0+67.jar | 510f4041c41739f1d8ea8850ab8364d3e3a5fada8529beed5d9f479e2523db52 |
| sable-companion-common-1.21.1-1.6.0.jar | 873633e35046e3761b277ff8a1ecad0d55d9a3014fa81a0b084c9aecba1f3bed |
| slf4j-api-2.0.9.jar | 0818930dc8d7debb403204611691da58e49d42c50b6ffcfdce02dadb7c3c2b6c |
| sponge-mixin-0.15.2+mixin.0.8.7.jar | 1d45cfe3ae4a2eab38dc74276803748cf799088986260d6d912e50ddb35d15c5 |

## 另外需要的服务端文件

| 文件 | SHA-256 |
|---|---|
| attributefix-neoforge-1.21.1-21.1.2.jar | 63208be1b019bd5bbe95a0c98605e271f9e30113e75e64ee28cf79f75964a06f |
| c2me-neoforge-mc1.21.1-0.4.0-alpha.0.113.jar | d0798b7ef4e4ddff44ea61332d5464fcd27659af3e8c773c4d7ef2c4730e624f |
| c6c-1.2.7.0-motiquies-server-candidate.jar | 72b21acdf8bce87a44f03b30fcd88c1c3323fd9e3486c1a20725264019aa71a0 |
| connector-2.0.0-beta.16+1.21.1-full.jar | ed805a4df711ada58ed66ac2f1a30233eeb4e83c364bc4f16cd77f89a5bc5628 |
| CreateCyberGoggles-1.21.1-8.3.6-NeoForge.jar | f8295c0707b515a5840b5534086c5ffc7716ff332eca5949b721452487d84614 |
| CreateDragonsPlus-1.11.4.jar | 123a7636377c64b9a92c3712d6572c6d69be69fd892feff44034ab5b738f972b |
| flerovium-neoforge-1.21.1-1.1.1-all.jar | 2ceac9a74e4f715e242ea710a7e5e226601efc0b00aae6ad0d55ccbd9fb6bc00 |
| immersive_paintings-neoforge-1.21.1-0.7.15.jar | 85f150180f5d8b8a08e5e076d328db3e8a0d275571172d8531d9db16e061506b |
| kaleidoscope_nether-1.1.2-neoforge+mc1.21.1.jar | 490d90ccaca95f97c469d55136ac0f231681bc9dc6c335a5b20baef704c191fe |
| mapsyncer-motiquies-hybrid-stage6i-neoforge-1.21.1.jar | 494940d5a2eebb3df760d91ef7342acb708ff32dc55520b90828001839feae8d |
| modernfix-neoforge-5.27.14+mc1.21.1.jar | efc89cb7d22b932ecad19777373688035a1c444443abe8e56d236c44b59c0301 |
| motiquies-dummy-quiet-0.1.0.jar | b925ba6094ebd1b1781604a4324aad120bb44c95495d2388987e34343049fffc |
| motiquies-legacy-moon-transfer-0.1.0-localtest.jar | fb62ea4954b1fb1113ab15dfff7a63a1af050378562645243120622c8acef3f5 |
| PuzzlesLib-v21.1.36-1.21.1-NeoForge.jar | 7be6db8633d27a928ab986fab52d4bb882e6b50d3087392fb6e1403d2d62edca |
| smsn-neoforge-1.4.1-1.21.1.jar | 4b517f062b008fc600881be7bcaac3da03c13ee6e46b02b8e5670f7c7881857b |
| toms_storage-neoforge-1.21.1-2.4.1-perf5.2.jar | 111cb56252c72b18d948c24be0f710f2a86c5152a39d09e902593a4792ce7383 |
| yuushya-1.21.0-neoforge-2.3.0-patchouli-safe.1.jar | 31dffd39d1fed94f2088405af3b8dc862e363ba389015780355571ecca4a813d |
| zfastnoise-1.0.12+1.21.1+neoforge.jar | e38db8cd22a75d2a1714fff8c4d4f1e80da53f2fab3261af847c855ad26c2cca |
