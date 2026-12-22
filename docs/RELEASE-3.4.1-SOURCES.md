# 3.4.1 双端文件与源码核对

来源是 3.4.1 标准包与 3.4.1 生产游戏容器挂载的只读摘要。原始部署清单留在团队受限环境。仓库仅保留模组文件名、SHA-256、单双端关系和验收过的源码指向。

| 范围 | 数量 |
| --- | ---: |
| 客户端 ZIP 内置 JAR | 306 |
| 客户端启动器清单外部依赖 | 1 |
| 生产服务端 JAR | 269 |
| 双端同名同 SHA-256 | 238 |
| 双端同名但 SHA-256 不同 | 6 |
| 仅服务端有该文件名 | 25 |
| 仅客户端有该文件名 | 62 |

[逐 JAR 对照](../registry/release-3.4.1-jar-crosscheck.csv)中的同名不同摘要项需分别装配，包括 Create Dragons Plus、Kaleidoscope Nether、汤姆简易存储、TrueUUID、XiyusLogin 和 Yuushya。表中缺少源码核对结果的条目仍需对照既有模块、来源锁和原作者发行件。双端哈希相同只证明运行文件相同，完整复建验收仍按模块分别记录。

## 已核验的维护入口

- Karin Tea 1.0.0 与 Gamma Zone 1.0.0 的双端 JAR 完全一致，也与 [3.4.1 发布记录](RELEASE-3.4.1.md)锁定的作者附件匹配。外部上游继续通过原项目维护。
- 传送保护和珠宝指南在 GitHub 干净检出中复编。两份产物的全部 3 个类均匹配仓库登记的类指纹，参考 JAR 摘要也与生产清单完全一致。树场保护的生产 JAR 与已有构建验收记录相符。
- 自动迁移使用 [版本化构建脚本](../tools/releases/updater-bootstrap-migration)和已有主菜单归档。干净检出后复编的类与线上载体逐项相同，内嵌更新器和工作进程内容也相同。ZIP 创建时间差异会影响整个归档的 SHA-256。
- 现服 MapSyncer 的 [目录扫描修复及构建入口](../tools/releases/mapsync-server-directory-scan/README.md)已回收。并发扫描测试通过，重建的 339 个归档成员与生产文件内容全部一致。
- 生产配置的原始字节留在运维受限环境。3.4.1 新增 `gammazone-common.toml` 的生成来源可查 [Gamma Zone 固定上游提交](https://github.com/zfwear/Gamma-Zone-Minecraft/tree/182a081f26fae080207b0aacf4fe6d0dc18c4ea56df2f998e7d04fb3e7321004)。区域和亮度数据在世界存档中，由世界备份恢复。

## 同名分端构建与历史配置

六项分端构建已按[构建与校验手册](../tools/releases/side-builds-3.4.1/README.md)复编。三个资源型模组的双端产物分别与各自发布文件的整包 SHA-256 一致。三个 Java 服务端构建的全部归档成员与各自生产文件一致，ZIP 元数据仍有差异。已归档的源码和脚本确保团队能继续维护分端差异，客户端基线和生产 JAR 仍按各自摘要校验。

对 72 条旧版未归属的非 JAR 记录重新核对。34 份正式客户端发布默认 TOML 已归档并按已发布摘要接入覆盖层。BuildGuide、Chunky 发布模板和主世界维度高度复用 3 份哈希相同的已有归档。其余 28 份配置和 7 条外部资源与许可输入保留在[历史资源审计表](../registry/release-3.4.1-legacy-resource-audit.csv)。完整双端复建仍需为剩余模组和配置提供可核验的构建来源。

## 干净检出复建结果

从 GitHub 私库基线 `50adca876` 干净检出，以锁定的上游整合包、作者附件和编译依赖装配，再验证本轮恢复的覆盖层。用 `tools/releases/side-builds-3.4.1/compare-341-staging.py` 对照 3.4.1 标准客户端 ZIP 的 overrides 和现服只读文件摘要。使用 `--reuse-shared-client-files` 在隔离服构建目录复用 470 份已发布客户端文件。只有客户端发布件、客户端复建文件和服务端记录的 SHA-256 三方一致时才复制，已有服务端文件优先保留。结果按文件的原始字节统计。

基线 `f663eab92` 的干净构建结果为客户端 4,781 / 4,870、服务端 3,101 / 3,902。2026-12-21 续补后，在隔离构建目录逐文件核对的结果如下：

| 核对范围 | SHA-256 一致 | 尚缺 |
| --- | ---: | ---: |
| 客户端 overrides | 4,870 / 4,870 | 0 |
| 服务端盘点范围 | 3,897 / 3,902 | 5 |

### 2026-12-21 续补内容

- 客户端 22 份 `overrides/config` 与 `kubejs` 文本文件已按发布字节归档到 `archive/rc4c-handoff/rebuild-baseline/release-3.4.1-client-overlay/`；2 张上游 UI 图片和 4 个资源包/光影 ZIP 通过清单锁定 SHA-256，由外部缓存提供（公开仓库不存放二进制图片、ZIP 或 JAR）。`tools/apply_341_client_overlay.py` 校验长度与 SHA-256 后写入构建目录，带 5 项单元测试。22 份配置、2 份 KubeJS 文件、1 个资源包、3 个光影文件均已补齐。
- 客户端 61 项模组文件补齐：59 项在本机找到与发布 SHA-256 完全相同的已验证制品并复制入隔离构建目录；`motiquies-menus-0.2.11.jar` 的 75 个条目中 3 个修改类可由 `archive/rc4c-handoff/next54/src` 加 `tools/releases/build-motiquies-3.4.1.py` 逐类复现，`motiquies-updater.jar` 的 `Boot`/`Boot$Module` 类可由规范 `Boot.java` 逐类复现（整包 SHA 还取决于 ZIP 条目时间戳）。
- 服务端 735 份缺失配置中 681 份在本机旧部署快照找到同 SHA-256 字节；其余 54 项均为生产运行数据或仅存在于生产容器的配置。8 份 KubeJS 文件中 7 份由上游缓存/规范源码提供，其中 4 份服务端配方已随 `modules/server-guards/dnd-basin-fix/kubejs/` 公开；1 份 `web_server.json` 是含实例本地令牌的运行生成配置，未入库；58 项模组文件全部找到同 SHA-256 副本或规范构建入口。
- 本机恢复后服务端曾缺 54 项。2026-12-21 经授权通过 SSH 对生产容器挂载目录 `/home/minecraftserver/motiquies/server` 做只读 `sha256sum` 核对，并将其中的 49 份文件按原相对路径取入隔离构建目录（未改动任何生产文件），服务端一致数升至 3,897 / 3,902。
- 服务端仍缺 5 项，均为 2026-12-20T23:20:20Z 盘点之后发生变化的运行态文件：4 份运行生成/更新数据（`config/trueuuid-registry.json`、`config/zstdnet/stats/daily/2026-12-20.json`、`config/zstdnet/stats/series/2026-12-20.json`、`config/zstdnet/stats/state-v1.json`）在线上已推进到新摘要；1 份 spark 临时文件 `config/spark/tmp-client/spark-2d9d7e426bdb-profile-data.jfr.tmp` 已在线上移除。这 5 项不是源码或部署配置缺口，盘点时点的旧字节未保留在生产盘上。逐项处置、来源和构建办法见 [3.4.1 缺口处置表](../registry/release-3.4.1-gap-closure.csv)。

`registry/release-3.4.1-gap-closure.csv` 对基线时缺失的 890 项逐条登记：本地精确命中、隔离构建是否已一致、处置类别、可编辑源码或上游锁、构建/恢复办法。新增可编辑源码分别位于公开模块 `modules/rc3/jei-list-renderer-texture-fix`、`modules/server-guards/dnd-basin-fix`、`modules/server-guards/steady`、`modules/rc4/android-lowmemory`、`modules/rc4/dh-android-native`、`modules/rc4/sable-android-qa`（后三项由正式 JAR 经 IntelliJ Fernflower 反编译并保留原资源）；`nostalgia-dh-bridge` 依私有边界留在本机私用源码目录。`registry/release-3.4.1-mod-source-index.csv` 覆盖双端全部 331 个模组文件名：330 项指向仓库可编辑源码、补丁配方或锁定上游原件，仅 `nostalgia-dh-bridge-0.2.2.jar` 的源码在库外私用目录。服务端三个成员一致的 Java JAR 单独验收，未计为整包 SHA-256 一致。TrueUUID 复编所需的文本源已整合进公开仓库 `archive/migration-baseline/`（来源提交 `354bf6af8d186d7b154c8423cbafa3e9a28a7349`），构建时通过 `--migration-sources archive/migration-baseline` 传入；锁定的 `trueuuid-banner.png` 由 `rebuild/from-upstream/migration-assets.json` 登记并从 `Motiquies/release-assets` 下载或放入 `--cache`，SHA-256 由 `rebuild/from-upstream/trueuuid.lock.json` 核验。生产配置及运行数据应通过受限的运维恢复流程取用。完整双端启动验收仍待补齐。

### 2026-12-21 本机干净检出重建验证

在全新检出本仓库主线快照上实际执行了两轮本机构建（输出与输入均留在仓库外）：

- 按 handoff 最小步骤运行 `rebuild/from-upstream/build.py`（Mechanomania 1.1.13.1/1.1.12.0、锁定缓存、JDK 21、WinRAR 语言步骤），应用 `apply_stable_client_text.py`、`build_stable_client_components.py`、`apply_341_client_overlay.py`，再以正式 3.4.1 客户端包和本机已验证制品补齐剩余差异；最终隔离目录对账为客户端 **4,870 / 4,870**、服务端 **3,897 / 3,902**，与上一节一致。
- 追加全部可选源码输入（`--sdk public-sdk`、`--book-sdk`、`--dummy-sdk`、`--map-sdk/--map-source/--map-base/--migration-sdk`、`--guard-sdk`、`--pass-sdk` 与航空学 0.0.8 历史包、`--painting-source/--painting-sdk`、`--shared-sdk/--hotbath-source`、`--codec-sdk`、`--migration-sources`、`--protocol-jdk/--uuid-sdk` 等）后，构建器报告 `client=4826`、`serverMods=243`、`gameplay=3746`、`missingUpstreamIds=[]`；应用文本覆盖和 3.4.1 客户端覆盖后，客户端已有 4,838 / 4,870 个文件逐字节一致、278 / 306 个模组 JAR 直接由源码/上游输入产出且摘要一致（服务端 244 个模组一致，另 410 份共享配置与客户端复用）。其余 28 个 3.4.1 新版本或私有 QA 模组文件由正式发布包/已验证本地制品恢复，来源与复编办法逐项记录在模组来源索引。
- 生产只读核对继续得到服务端 3,897 / 3,902；其余 5 项为运行态差异。上述两轮均未修改生产游戏服目录，未启动游戏客户端或服务端做进服验收。
- 同一完整构建与覆盖流程亦在公开仓库提交 `b3531c7dd8f63b84e7b37a093e3f598c4881220d` 的干净检出上复跑通过，使用 `rebuild/stable-3.4.1/README.md` 所列外部输入和公开清单达到同样的客户端 4,870 / 4,870、服务端 3,897 / 3,902。

旧版历史资源审计的 72 条中，24 条已改为 `published-client-overlay-archived`，4 条改为 `pinned-external-resource`；剩余 4 份历史配置和 3 条许可输入仍待核对。
