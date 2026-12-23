# stable-3.4.2 重建入口

3.4.2 以已发布的 3.4.1 正式客户端双包为基线，不重建 3.4.1 的游戏内容。需要的固定输入是：

- `Motiquies-3.4.1-CurseForge.zip` 与 `.sha256`（719,994,921 bytes）。
- `Motiquies-3.4.1-PCL2-portable.zip` 与 `.sha256`。
- `motiquies-menus-0.2.11.jar` 的 RC10 基线（SHA-256 `05bbaa40573973c92a6855634b6a00330405180c3b6beca9160a4f82401af967`）与 3.4.1 已发布菜单源码。
- Gamma Zone 上游固定提交 `5cae4ec0d3381fd630374686a5e2977a59469d84d228db572c93040448ab249c` 的 `dist/gammazone-1.0.1.jar` 和根目录 `LICENSE`。
- Simple Voice Chat 官方 NeoForge 1.21.1-2.6.21 JAR（Modrinth 版本 `dbzBkplC`，SHA-256 `901c4917960ce975cecc9a39c15d32c22beabc23ed3c36f0ce75df5a6cdd9366`）。
- JDK 21、NeoForge 1.21.1 客户端编译依赖，以及 3.4.1 发布使用的更新器 JAR。

在仓库外准备输出目录与输入目录后运行：

```sh
python tools/releases/build-motiquies-3.4.2.py \
  --baseline /path/to/3.4.1-release \
  --rc10-menu /path/to/rc10-motiquies-menus-0.2.11.jar \
  --menu-source /path/to/menus-source \
  --window-title-source /path/to/WindowTitle.java \
  --sdk /path/to/client-sdk \
  --javac /path/to/jdk-21/bin/javac \
  --inputs /path/to/inputs \
  --output /path/to/output
```

使用同一 3.4.1 基线、RC10 菜单和 3.4.2 标准包生成增量更新载体、RC10→3.4.2 计划与 3.4.2 终端清单：

```sh
python tools/releases/build-delta-3.4.2.py \
  --base-release /path/to/Motiquies-3.4.1-CurseForge.zip \
  --rc10-menu /path/to/rc10-motiquies-menus-0.2.11.jar \
  --target-release /path/to/release/Motiquies-3.4.2-CurseForge.zip \
  --operations /path/to/signing-operations \
  --out /path/to/delta
```

`--operations` 须提供仓库外的 `signing.py`（读取本机受保护的 Ed25519 私钥）。生成的签名 feed、载体和校验说明见 [3.4.2 发布记录](../../docs/RELEASE-3.4.2.md)与 [来源核对](../../docs/RELEASE-3.4.2-SOURCES.md)。菜单源码与 RC10 基线可取自 3.4.1 的复建归档；3.4.2 的新增源码改动和默认配置变更记录在发布脚本与来源文档中。ZIP 创建时间会影响整包 SHA-256，按摘要校验时请使用已发布固定输入。
