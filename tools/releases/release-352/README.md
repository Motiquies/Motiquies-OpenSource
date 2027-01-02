# Motiquies 3.5.2 客户端构建 13

本次交付以构建 13 为准。构建 12 的 Jade Liquid 默认关闭逻辑维持不变。构建 13 修正远景设置入口的位置、浅色与深色外观，更新菜单及由其派生的包和增量摘要。启动器仍显示 Motiquies，以主菜单中的游戏版本为准。文末跨版本的对照仅用于复核历史变动。服务端越界保护独立构建，不要装进客户端。

本目录仅用于离线打包和验收。没有签名、上传、切换更新入口或操作现服的功能。基线命令只保留 3.5.1 核验记录。候选命令会生成完整客户端和未签发的 MQ1 草案，草案不能供玩家自动更新。

## 当前范围

- 以 3.5.1 两份正式 ZIP 为输入，保留所有未变化的上游文件。标准包仍由启动器通过 CurseForge 清单向作者获取梦想与欲望和森罗玩偶，两个原始 JAR 只作离线验证样本。
- 正式编号用于主菜单左下角、窗口默认标题、更新通道和游戏目录内的版本标记。新装实例默认名为 Motiquies。已安装的实例名、目录名及自定义窗口标题原样保留。
- 沿用已发布的 3.5.0 → 3.5.1 更新。3.5.1 → 3.5.2 增量只管理默认标题、菜单、恢复组件和单独的 Jade Liquid。两个完整包都含新版引导 1.1.1，增量的菜单内嵌同一份引导，待启动确认后以原退出机制接替。第三方 Jade 和 Simple Voice Chat 本体不变。
- 3.5.1 菜单原来用于记录按键迁移的 controls-351.tsv 继续生效。更新不会重做已经完成的按键迁移。3.5.2 迁移进程采用新文件名，避免覆盖 3.5.1 的旧进程文件。
- 每次确认仍由菜单逐一核对 27 项已加载的核心模组。恢复组件同步记录诊断结果，不替菜单写确认标记。Jade Liquid 只影响客户端显示，作为新增文件单独校验，不计入这 27 项。

## 环境和输入

Windows、Temurin 21.0.10、CPython 3.14.6 与 zlib-ng 2.2.4 可复现已发布的 3.5.1 包。请复制本项目至仓库外，设置 JAVA_HOME，按 inputs.example.json 在副本里准备 inputs.local.json，或传入 --inputs 指定对应文件。相对路径以配置文件的目录为准。生产账号和启动凭据不属于构建输入。所有路径都只读，输出必须选择本工程下尚不存在的目录。

| 输入 | 用处 |
| --- | --- |
| standard343、standard350、standard351 和 portable351 | 对应的原始完整包。不要用更新线路里的同名小 ZIP |
| patch344 | 3.4.4 的原始差分 ZIP，供复核 3.4.3 过渡路径 |
| signed345 | 3.4.3、3.4.4、3.4.5 的已发布更新清单，及 3.4.5、3.5.0 两个差分 ZIP |
| sdk、jdk | 94 个平铺开发依赖和 JDK 的 bin 目录 |
| releases | 项目公开仓库 tools/releases 目录，提供 release-351、bridge-350、retry-350 的已锁定源码与验收辅助类。同一仓库下须保留 modules/rc3/updater 的 Early.java 及 Engine.java |
| extras | 两份作者原始 JAR 所在目录。仅查找 inputs.lock.json 的 external 列表 |
| signed351 | 既有发布快照中的 3.5.0 和 3.5.1 两份更新索引与 3.5.1 增量 ZIP，全部是已发布内容 |
| engine | 文件名和摘要均匹配的历史 MQ1 事务引擎 |
| jadeliquid | 由 [Jade-Liquid](https://github.com/Motiquies/Jade-Liquid/tree/7733c0b738d77d21bb3850244e6ebed3730ae276) 加修订补丁构建的独立客户端 JAR。当前为 0.1.0-mqs352，未配置时默认关闭，可在 Jade 设置首页点击「Jade Liquid 设置」并开启「总开关」，构建摘要和完整 MIT 许可均要通过核验 |
| legacyStage | 仅供本地验收使用。可指向带有 mods 子目录的历史暂存目录，也可指向含同一批四个文件的 3.4.0 标准 ZIP。按 repair/rc6-to-stable.tsv 核对四项的长度和摘要，不需要玩家账号、原始日志或完整实例。这些文件不加入测试类路径、成品或代码仓库 |

授权要求延续各上游原许可。Jade Liquid 的 JAR 内必须附带 Copyright (c) 2027 zfwear 和完整 MIT 原文。原始包、外部下载样本、SDK 及个人目录都不需要放进源代码仓库。

## 操作

第一条仅核验历史基线。第二条适合把候选交给独立测试实例。第三条和第四条分别做完整打包与二次重编核对。

```powershell
python -E -B -X utf8 release.py baseline --out outputs/baseline-check
python -E -B -X utf8 release.py stage --out outputs/qa-layer
python -E -B -X utf8 release.py build --notes notes-review.txt --out outputs/review
python -E -B -X utf8 release.py verify --notes notes-review.txt --out outputs/review
```

仅在历史清单的签名有效期内执行历史签名回归。历史索引失效时请取得新的已核对历史发布快照，保持真实校验，勿改系统时间。

如需合并新代码，优先将修改后的 Java 文件及 client-mixins.json 放进同一目录，通过 `--menu-sources <目录>` 指定。默认使用 overlays，包含语音适配、地址按钮修正、Jade 设置页适配和合并后的 MenuTheme.java。语音汉化放在同一目录下的 `assets/voicechat/lang/zh_cn.json`。自定义源目录将替换默认目录。编译时在临时目录内应用 3.5.2 版本和诊断变更，所有输入文件保持不动。

如需直接传入审核过的已编译成品，给 `stage`、`build` 和 `verify` 添加 `--jars <目录>`。该目录只接收已有同名的 Motiquies 模组和锁定的独立 Jade Liquid，可带同名校验文件。显式覆盖 menus 或 retry 的 JAR 必须是已经处理 3.5.2 版本层的合并成品。也可以只给其中一个，另一个将使用默认源码编译。最后一律按实际内容重建恢复组件校验表。此命令不会把任意第三方模组加入发布包。

## 输出与验收边界

| 路径 | 含义 |
| --- | --- |
| delivery | 两个完整 ZIP 和两个 SHA-256。只有这个目录是完整下载文件的候选 |
| unsigned | 含版本占位时间字段的两份无签名正文与按字节范围读取的增量。增量与标准包同名，务必隔离 |
| changes | 供隔离测试的变更文件。不要直接用它覆盖正在使用的游戏目录 |
| inventory.json | 314 个装机 JAR 和默认窗口标题配置的摘要 |
| verification.json | 输入、变更、便携安装与异常情形验收结果 |

签名历史段由原版 Boot 读取本地已签发的历史快照。3.5.2 草案先验证发布版 Boot 拒绝未签名输入，再单独调用 Guards、Fetch、引擎事务、菜单确认及回退组件做单元测试。全部网络请求使用仅在测试进程内生效的本地响应，真实客户端不含验收入口。安装测试只调用便携启动脚本的 `--check-install`，不启动 PCL 图形界面。测试所需的存档、地图、收藏和个性化设置都在临时目录生成。

回归包括自定义标题、保留额外配置、已有新增 JAR、禁用与同 ID 重复、离线、超时、异常 Range、暂存损坏、主动停用、回退暂停及手动重试。完整核对不能替代正式签发、网络线路和真机联机测试。

## 更新器如何接替

先用锁定源码重建 3.5.1 引导，与正式包逐字节比对。通过后仅变更 Boot、Fetch 的等待参数和清单中的引导版本。新引导的清单、引擎、普通增量和作者文件均采用最多 8 秒的连接等待、15 秒的读取等待。文件阶段的整批预算为 180 秒，历史预取的原有 180 秒不变。官网版本提醒、事务引擎、下载站点、签名和授权限制保持原样。旧客户端首次下载仍受其现有引导的时间限制。

通过旧版自动升级时，首次使用新菜单须完成 45 帧和核心模组确认。正常退出后再次启动，确认提交到 3.5.2 后，菜单再等待 45 帧，安排正常退出时备份并替换旧引导。下一次启动才使用新参数。失败回退、暂停、待决事务、未知引导和关闭自动更新都会阻止该步骤。独立的 3.5.2 引导只用于完整安装，不能直接作为 MQ1 差分文件下发。

详见 [等待时间、日志解读和接替流程](timeouts/README.md)。独立的网络延迟仿真使用实际 JAR 和内存响应器，无需联网。更换完整包后须重新核对标准包摘要并更新 timeouts/check.py 中的 REVIEW_ZIP，再执行

```powershell
python -E -B -X utf8 timeouts/check.py --candidate outputs/review/delivery/Motiquies-3.5.2-CurseForge.zip --report outputs/timeouts.json
python -E -B -X utf8 jade_qa.py --candidate outputs/review --report outputs/jade-liquid.json
```

Jade Liquid 的测试先核对两个整包、界面中英文、总开关默认值及设置入口是否可用，再调用交付 JAR 的 MotionController。测试替身只提供配置、渲染状态和空白界面环境。对 12 种情况分别验证五个透明度值，覆盖关闭、配置预览、开启动效、有无位移缩放、绘制异常、取消、重复回调、切换缓冲区、外部渲染器写入、绘制前或绘制后关闭效果及异常降级。还会断言每次只绘制一次、调用参数一致、姿态栈没有残留。此项能够发现前一版即使没有开启动效，也会在绘制结束后把提示框透明度从 1.0 重置为 0.0 的问题。仍须在客户端检查字体可读性、光影和实际帧率。

## 发行包、安装说明与 Jade Liquid 修订核对

标准包供已有兼容启动器的玩家原样导入，Windows 可用 HMCL，安卓使用 Zalith Launcher 2。Windows 的 PCL2 便携包须先全部解压，再运行 Start-Motiquies.cmd。便携包内的 modpack.zip 与标准 ZIP 字节一致。两包都需要联网获取原版依赖和作者提供的两份模组。

构建 10 与 11 的游戏载荷一致。标准 ZIP 内只更新安装说明，便携包同步替换该 ZIP 和说明，并更新安装恢复脚本中的期望大小和 SHA-256。两版的 314 个模组、默认标题配置、增量、两份未签清单均逐项核对。此前验收使用的离线构建 10 完整包不进入源码归档。如果保留了这两版完整目录，可用下列命令复核历史对照。

    python -E -B -X utf8 compare_notes.py --previous outputs/candidate-10 --candidate outputs/candidate-11 --report outputs/notes-only.json

构建 12 在 GlassRenderer.draw 入口再读一次总开关。手动关闭后即使同一帧目标发生变化、Jade 复用缓存样式，也会在查找着色器前返回。默认保持关闭。除 Jade Liquid 之外，同名恢复组件只更新 verification/manual-3.5.2.tsv 中该 JAR 一行的大小和摘要。两个整包的说明只更新了恢复组件的摘要。便携包内另同步标准 ZIP、本地恢复脚本所需的 ZIP 大小和校验值、模组大小表。历史清单与原有前置要求不变。以下可选核对还逐一解压对比两版增量共八段原始内容。

    python -E -B -X utf8 compare_jade.py --previous outputs/candidate-11 --candidate outputs/review --report outputs/jade-only.json

使用 handoff.py 导出 12 时可加 --revision outputs/jade-only.json 附上本轮核对。仅在保留历史完整包的环境里需要执行上述版本间对照。单独复建时只需正常执行 build、verify、jade_qa.py 和 timeouts/check.py。请勿将 unsigned 目录下与标准 ZIP 同名的小文件放到完整包下载位置。

## 旧版暂停保护

已装新版时，旧版留下的暂停记录可能阻止后续升级。仅在主菜单连续显示 45 帧、资源加载完成、自动更新开启且无其他更新事务时，才会尝试检查。切换到游戏内、切换页面或出现加载层会打断连续计数。自动更新关闭时保留原设置，玩家重新开启后可以重新核验。普通健康实例不会在每次启动时读取数百个 JAR。

核验范围由 manual.py 生成。3.5.2 核验 27 个已加载的核心 ID 与版本、314 个受管理的装机 JAR 和历史回退证据。恢复组件内嵌校验表，故自身按 ZIP 内文件名及每项内容计算摘要，跳过表本身，再核对磁盘表和实际加载的表完全相同。其他受管 JAR 逐份核对字节数与 SHA-256。修改菜单或新增模组后必须同时重建恢复组件。不会把玩家自加模组当作待删除文件。

手动装好 3.5.2 时，启动器可能只保留了 3.5.0 或 3.5.1 正式引导。允许这一项差异的前提是旧引导的大小和 SHA-256 同时匹配，菜单、新引导及其内嵌辅助包、已有备份和退出任务文件全部通过独立核验。核验通过后才能归档旧暂停，再按原计划提交退出任务。3.5.0 独立助手仍严格匹配原版整包。

目前支持以下两组已核验的历史事务。

- 内部版本 3.4.0-RC6 对应 3.4.0-RC4B 的过渡。必须具备匹配的 3.4.0 目标清单、四个暂存文件、原引擎、最后一次回退事件、旧版启动确认及存档中的提交收据。
- 3.5.0 升至 3.5.1 的原始四项事务。还必须有与事件日志完全一致的原生失败记录。保留了 3.5.0 和 3.5.1 两种已应用事件格式的识别。

仅凭空的 hold、版本名较老或恢复事件均不足以解除暂停。当前版本标记必须符合历史来源或已被完整手动安装改写为本版。未完成的事务、未知或同版与未来版本的失败、自定义暂停、意外文件、未能独占更新锁、文件变化及用户关闭更新都会阻止自动解除。通过后先保留当前标记原文和核验记录，原子写入新版标记，最后同盘原子移出旧 hold。对应资料保留在 `.motiquies-update/manual-recovery-*`。现有 saved-*、存档和个人设置不动。

3.5.0 独立助手使用独立命名空间及模组 ID，仅适用于能稳定启动的原始 3.5.0。必须通过 25 项核心和 311 个受管 JAR 的核对，仅识别上面的第一组历史。发现 motiquies_retry 时让位，不能用于强行重置其他更新失败。使用说明见 repair/legacy-350.txt。

```powershell
python -E -B -X utf8 legacy.py --candidate outputs/qa-layer --out outputs/legacy-qa
```

该命令首先检验已编译的 3.5.2 层，再独立构建 3.5.0 助手。FrameProbe 使用无界面测试替身调用成品中的启动判定代码。LegacyClientProbe 还会运行助手实际入口，复核冲突让位、两个启动会话、关闭和重新开启、退出释放锁。ManualProbe 在临时目录复现旧记录，不运行旧暂存文件。旧版助手成功解除历史暂停后，再用原 3.5.0 更新器和已发布的本地签名快照核验升级到 3.5.1 的第一步。只有 3.5.0 历史用例需要独立助手，该助手不会被装入 3.5.2 整合包。

发布说明模板中的 `@MENU_SHA256@`、`@RECOVERY_SHA256@` 和 `@BOOT_SHA256@` 会替换成最终 JAR 的 SHA-256。菜单和恢复组件沿用原文件名和模组版本，不能只靠文件名区分。此处不改变既有更新器判定规则。

## 真实客户端的隔离复核

此项属于可选的真机验收。打包脚本的离线回归只使用无界面测试，不启动游戏。额外验收只在 Windows 离线教学环境运行。需要 3.5.1 原离线测试工程中通过散列锁定的无账号启动模板、设置和本机库，及模板指定的共享 Minecraft 原版资源和 1.21.1 运行库。测试夹具不含在源码导出中。模板所用目录由 extras 的上一级确定，须有 mq-retry-fixture 标记。请勿改用玩家实例、会话或启动参数。CPU 使用低优先级，每次只启动一个客户端，JDK 21 设置 4 GiB 堆，启动前至少需要空闲 6 GiB 物理内存。

```powershell
python -E -B -X utf8 client_lab.py prepare 350-check --version 3.5.0 --helper outputs/legacy-qa
python -E -B -X utf8 client_lab.py prepare 352-check --version 3.5.2 --candidate outputs/qa-layer
python -E -B -X utf8 client_lab.py run 350-check
python -E -B -X utf8 client_lab.py run 352-check
```

prepare 只建独立目录。run 使用已锁定的离线配置、临时身份、禁网处理器和窗口隐藏、禁麦、停用局域网发现的单独测试模组。测试前核对全部输入的摘要，重建早期回退状态，排除真实个人账户和服务器列表。四个历史暂存 JAR 仅用于文件比对。启动时记录实际加载的核心模组、页面顺序和主菜单第 1、44、45 帧的暂停状态。达到 45 帧后才开始异步验证，完成时间取决于磁盘与系统负载。

成功回收过期暂停后，仍然停留在原主菜单时会执行一次原生重新布局。菜单重新读取当前状态，旧的「更新异常」按钮会随之消失。测试保留原页面 100 帧后，通过原生按钮进入选项，再返回同一主菜单观察 60 帧。检查 _runtime 下对应目录的 shots/verification.json 与四张截图。测试程序、运行库、截图和任何真实游戏目录都不放进完整包。

## 交接

本工程保留 3.5.2 的打包脚本、增量源码、恢复助手源码及离线测试。受上游授权约束的发行包、历史暂存文件、Jade Liquid 独立项目、已锁定的 3.5.1 基线工程和 SDK 另备。使用方须按 inputs.example.json 指定这些本地输入。源码压缩包中的 audit 目录只保留此次候选的核验记录和双语变更说明。

```powershell
python -E -B -X utf8 handoff.py --candidate outputs/review --helper outputs/legacy-qa --timeouts outputs/timeouts.json --jade outputs/jade-liquid.json --out outputs/sources
```

若要附加上述真实客户端的两份脱敏核验记录，请在导出时加上 `--runtime 350-check 352-check`。导出器会比对实测 JAR 与交付候选的摘要，拒绝混用上一轮结果。
