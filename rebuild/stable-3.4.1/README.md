# 3.4.1 双端重建入口

本页说明如何只使用本公开仓库的源码、锁定元数据和操作者自备的合法外部输入，重建 Motiquies 3.4.1 客户端与服务端文件。仓库不存放任何第三方 JAR、ZIP、PNG、`.so`、世界、玩家数据或生产密钥。

| 目标 | 期望逐字节一致 | 说明 |
| --- | ---: | --- |
| 客户端 `overrides/` | 4,870 / 4,870 | 4,870 项见 `registry/release-3.4.1-client-manifest.json` |
| 服务端盘点范围 | 3,897 / 3,902 | 3,902 项目标见 `registry/release-3.4.1-server-manifest.json`；5 项为运行态文件，见下 |

## 需要自备的外部输入

1. 官方 Mechanomania 1.1.13.1 与 1.1.12.0 原包（及可选的 1.1.11.1、航空学 0.0.8 历史包）。从正规发布渠道取得。
2. 按 `rebuild/from-upstream/README.md` 与 `inputs.json` 准备的 Modrinth/CurseForge 等原件缓存，以及 JDK 21、JDK 17（TrueUUID 协议层）和可选的 JDK `javac`、WinRAR 7.22。
3. 各可选组件的开发依赖目录：`--sdk`、`--guard-sdk`、`--book-sdk`、`--dummy-sdk`、`--map-sdk`、`--map-source`、`--map-base`、`--migration-sdk`、`--pass-sdk`、`--painting-source`、`--painting-sdk`、`--shared-sdk`、`--codec-sdk`、`--uuid-sdk`（这些路径均在本仓库外）。迁移源码已整合进 `archive/migration-baseline`；4 个锁定 PNG 可从 `Motiquies/release-assets` 下载（`python -B rebuild/from-upstream/fetch.py <cache-dir>`），构建时通过 `--cache` 提供。
4. 3.4.1 客户端覆盖层缓存：`archive/rc4c-handoff/rebuild-baseline/release-3.4.1-client-overlay/manifest.json` 锁定 28 项覆盖文件；其中 22 份文本已归档，2 张上游 UI PNG（`default.png`、`neko.png`）与 4 个资源包/光影 ZIP 由 `--external-cache` 提供（可从正式 3.4.1 客户端包 `overrides/` 提取，文件名不限，按 SHA-256 查找）。
5. 服务端配置与运行数据由操作者从自己的生产只读快照或运维恢复流程提供；`registry/release-3.4.1-gap-closure.csv` 区分了默认配置、共享客户端配置、生产独有配置与运行生成数据。

## 步骤一：从上游构建基础 staging

在仓库根目录运行，把占位路径换成自己的外部路径：

```sh
python -B rebuild/from-upstream/build.py \
  --upstream <Mechanomania-1.1.13.1.zip> \
  --legacy-upstream <Mechanomania-1.1.12.0.zip> \
  --history-upstream <Mechanomania-航空学-0.0.8.zip> \
  --sdk <public-sdk> --guard-sdk <guard-extra> --book-sdk <book-sdk> \
  --dummy-sdk <dummy-sdk37> --pass-sdk <book-sdk> \
  --map-sdk <map-sdk> --map-source <MapSyncer-for-XaeroWorldmap-1.0.4beta2> \
  --map-base <mapsyncer-1.0.4beta2-neoforge-1.21.jar> --migration-sdk <migration-sdk> \
  --painting-source <ImmersivePaintings-checkout> --painting-sdk <paint-sdk> \
  --server-resources --shared-sdk <shared-sdk> --hotbath-source <ExtraEventsRegister.java> \
  --codec-sdk <codec-sdk> --migration-sources archive/migration-baseline \
  --protocol-jdk <jdk17> --uuid-sdk <uuid-sdk> \
  --carrier-client <minecraft-1.21.11.jar> \
  --vanilla <client-1.21.1-20240808.144430-extra.jar> \
  --java-home <jdk21> --yuushya-winrar <WinRAR.exe> \
  --cache <locked-cache-dir> [--cache ...] \
  --output <new-stage-dir>
```

本机干净检出实测：`client=4826`、`serverMods=243`、`gameplay=3746`、`missingUpstreamIds=[]`。未提供部分可选输入时输出会相应减少，以实际 `coverage.json` 为准。

## 步骤二：应用公开文本覆盖与稳定客户端组件

```sh
python -B tools/apply_stable_client_text.py <stage>/client \
  --upstream-cache <Mechanomania-archives-dir> [--upstream-cache <extracted-cache> ...]
```

`--upstream-cache` 用于定位 63 份未在公开仓库再分发的上游 KubeJS 文本（按 `stable-3.4.0-client.json` 中的字节长度和 SHA-256 查找，不会读取玩家实例）。

```sh
python -B tools/build_stable_client_components.py \
  --staging <stage>/client --sdk <stable-combined-sdk> --java-home <jdk21> \
  --flywheel <flywheel.jar> --dnd-original <DnDesires-1.21.1-2.3a-BETA.jar> \
  --restaurant-original <maid_restaurant-0.2.9.jar> \
  --meter-spark <spark-1.10.124-neoforge.jar> \
  --frame-pacing-sdk <frame-pacing-sdk>
```

## 步骤三：应用 3.4.1 客户端覆盖层

```sh
python -B tools/apply_341_client_overlay.py <stage>/client \
  --external-cache <3.4.1-client-overlay-cache> --require-external
```

`--external-cache` 需要包含 2 张 PNG 和 4 个 ZIP，共 6 个由清单锁定的外部覆盖文件；缺少时脚本会列出路径并失败（加 `--require-external`）。

## 正式版元数据与未修改的上游 JAR

从上游 staging 独立生成正式版时，先应用上一步的文本覆盖，然后执行：

```sh
python -B rebuild/stable-3.4.1/finalize.py --staging <stage> \
  --upstream-dir <作者发布附件目录> --upstream-dir <固定依赖缓存> \
  --require-upstream
```

脚本校正更新通道标记与窗口标题，校正结果必须匹配 3.4.1 发布摘要。未修改的第三方 JAR 根据模组来源索引中标记的作者发布来源取得，使用逐端 SHA-256 核对。不需要重新编译第三方原件，也不需要从 Motiquies 正式整合包提取这两份元数据和已锁定的上游 JAR。作者文件名与部署名不同时可按同一哈希匹配。发布附件目录应只放通过作者或官方平台取得的原件；Modrinth、CurseForge 等固定文件可按现有 `rebuild/from-upstream/fetch.py` 取得。脚本只补原件类别，并报告尚未找到的上游文件，改过的模组仍需各自的构建或补丁。

省略 `--require-upstream` 可查看尚未满足的上游输入。已有且摘要不同的 JAR 会被拒绝，维护者需核对后再处理。启动器需另外按清单下载梦想与欲望，标准 ZIP 的 `overrides/` 不含该文件。

## 步骤四：分端构建与打包

- MapSyncer 服务端目录扫描修复：`tools/releases/mapsync-server-directory-scan/build.py`
- Tom Storage 服务端缓存补丁：`tools/releases/side-builds-3.4.1/build-tom-341-server.py`（应用 `tom-production-cache.patch`）
- TrueUUID 服务端构建：`tools/releases/side-builds-3.4.1/build-trueuuid-341-server.py`（应用 `archive/rc4c-handoff/next52/auth.patch`）
- XiyusLogin 服务端提醒：`archive/rc4c-handoff/premium-reminder/build.py`
- 3.4.1 客户端标准包/便携包：`tools/releases/build-motiquies-3.4.1.py`（3.4.0 已发布双包 + 操作者提供的 `3.4.1-inputs` 中 Karin Tea、Gamma Zone JAR/许可 + `--menu-source archive/rc4c-handoff/next54/src` + `--updater-source modules/rc3/updater/src/org/motiquies/update/Boot.java`）
- 更新器迁移：`tools/releases/updater-bootstrap-migration/`

`registry/release-3.4.1-mod-source-index.csv` 逐项登记全部 331 个模组文件名的来源类别、可编辑源码/补丁配方或上游锁。3.4.1 新增/私有 QA 模组若不能由上游构建器直接产出，可从正式 3.4.1 客户端包取得对应客户端 JAR，服务端从操作者自己的已核验部署快照取得，来源记录见该索引。Nostalgia 私有兼容源码不随公库分发。

`rebuild/from-upstream` 的目标表为历史 RC3。应用稳定客户端覆盖后，`rebuild/stable-3.4.1/finalize.py` 将 `.motiquies-update/current` 更新为 `3.4.0-RC9`，并将 `kubejs/config/client.json` 的窗口标题更新为 `Motiquies 3.4.1`。`registry/release-3.4.1-client-manifest.json` 锁定这些文件的 3.4.1 SHA-256；未运行打包脚本时，可从操作者合法取得的正式 3.4.1 客户端包中取出并以清单摘要核对。服务端对应文件同样来自操作者的已核验部署快照或分端构建入口。

## 步骤五：逐文件对账

```sh
python -B tools/releases/side-builds-3.4.1/compare-341-staging.py \
  --staging <stage> \
  --client-manifest registry/release-3.4.1-client-manifest.json \
  --server-inventory registry/release-3.4.1-server-manifest.json \
  --report <report.csv>
```

- `--client-archive <官方 3.4.1 CurseForge.zip>` 可直接按 ZIP 对账；`--client-manifest` 使用公开清单。
- 启动前加 `--strict-jar-set` 检查缺失、变化和多余的 JAR。使用启动器清单外部依赖时，以 `--client-external-jar <文件名> <锁定 SHA-256>` 将其加入同一次核验。
- `--reuse-shared-client-files` 只在客户端发布哈希、客户端重建哈希、服务端清单哈希三方一致时复用共享文件。
- 目标：客户端 `4,870 / 4,870`；服务端 `3,897 / 3,902`。剩余 5 项是 2026-12-20T23:20:20Z 盘点之后推进的 4 份运行态文件（`config/trueuuid-registry.json`、`config/zstdnet/stats/daily/2026-12-20.json`、`config/zstdnet/stats/series/2026-12-20.json`、`config/zstdnet/stats/state-v1.json`）和 1 份已从线上移除的 spark 临时文件（`config/spark/tmp-client/spark-2d9d7e426bdb-profile-data.jfr.tmp`），不是源码或部署配置缺口。
- 也可用 `python -B tools/verify_341_baseline.py --root <server-data-dir>` 只读核对这 54 项缺口清单；`--tar` 可导出与基线一致的文件。

## 本公开入口实测

在公开仓库提交 `b3531c7dd8f63b84e7b37a093e3f598c4881220d` 的干净检出上，使用外部锁定输入实际执行了完整源码构建与覆盖流程：上游构建器报告 `client=4826`、`serverMods=243`、`gameplay=3746`、`missingUpstreamIds=[]`；应用公开的文本覆盖、稳定组件构建、3.4.1 客户端覆盖和正式客户端包/已核验服务端快照补齐后，对公开清单得到客户端 **4,870 / 4,870**、服务端 **3,897 / 3,902**（仅余 5 项运行态）。复现命令和输入见上文。

## 验证范围

公开仓库测试和 `publication_check.py` 只验证文本源码、来源登记、指纹和清单；CI 不下载第三方 JAR、不启动游戏、不访问生产。游戏内行为、存档迁移和生产部署验收需在隔离环境另行执行。
