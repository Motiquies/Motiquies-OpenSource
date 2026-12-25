# stable-3.4.3 重建入口

3.4.3 以已发布的 3.4.2 正式客户端双包为基线，不重建 3.4.2 的游戏内容。需要的固定输入是：

- `Motiquies-3.4.2-CurseForge.zip` 与 `.sha256`（725,088,778 bytes，SHA-256 `8ce297fa6065e1b69946ab7cd6280e5b6585aa7070c159c4145f73e00a29db19`）。
- `Motiquies-3.4.2-PCL2-portable.zip` 与 `.sha256`（754,227,918 bytes，SHA-256 `91721029a63797e3936e3e75c9df8468eaa169a4462d53eed067d709027ce139`）。
- 3.4.2 已发布菜单基线 `motiquies-menus-0.2.11.jar`（SHA-256 `20b1cd20c0f166223e20c2a6a38a8aa47e185a5f14d2d345c130c3d2554e51f4`）对应的菜单源码，包含 `MenuTheme.java`、`PackUpdate.java`、`UpdateConfirmation.java` 与 `WindowTitle.java`。
- Gamma Zone 上游固定提交 `7116f6974a728618be94af96b963a4e7dbf871a4eafcb467be816ecec01791af` 的 `dist/gammazone-1.2.0.jar` 和根目录 `LICENSE`（另存为 `gammazone-1.2.0-LICENSE.txt` 供脚本校验）。
- Simple Voice Chat 官方 NeoForge 1.21.1-2.6.21 JAR（Modrinth 版本 `dbzBkplC`，SHA-256 `901c4917960ce975cecc9a39c15d32c22beabc23ed3c36f0ce75df5a6cdd9366`）。
- JDK 21 与 NeoForge 1.21.1 客户端编译依赖（仅用于重编菜单）。

在仓库外准备输出目录与输入目录后运行：

```sh
python tools/releases/build-motiquies-3.4.3.py \
  --baseline /path/to/3.4.2-release \
  --menu-source /path/to/menus-source \
  --sdk /path/to/client-sdk \
  --javac /path/to/jdk-21/bin/javac \
  --inputs /path/to/inputs \
  --output /path/to/output
```

`--inputs` 目录需要包含 `gammazone-1.2.0.jar`、`gammazone-1.2.0-LICENSE.txt` 和 `voicechat-neoforge-1.21.1-2.6.21.jar`；脚本还会核对 3.4.2 基线双包及标准包内菜单基线的 SHA-256。输出目录为新建目录，结果位于其 `release/` 子目录。

使用 3.4.1 标准包（代表 3.4.1 共用的 RC10 状态，脚本用 RC10 菜单基线覆盖菜单）、3.4.2 标准包和 3.4.3 标准包生成增量载体、RC10→3.4.3 与 3.4.2→3.4.3 计划及 3.4.3 终端清单：

```sh
python tools/releases/build-delta-3.4.3.py \
  --rc10-release /path/to/Motiquies-3.4.1-CurseForge.zip \
  --rc10-menu /path/to/rc10-motiquies-menus-0.2.11.jar \
  --release-342 /path/to/Motiquies-3.4.2-CurseForge.zip \
  --target-release /path/to/release/Motiquies-3.4.3-CurseForge.zip \
  --operations /path/to/signing-operations \
  --boot-source /path/to/Boot.java \
  --out /path/to/delta
```

`--operations` 须提供仓库外的 `signing.py`（读取本机受保护的 Ed25519 私钥）。`--boot-source` 可选；提供时脚本会核对更新器 `Boot.java` 信任当前签名公钥。生成的签名 feed、载体和校验说明见 [3.4.3 发布记录](../../docs/RELEASE-3.4.3.md)与 [来源核对](../../docs/RELEASE-3.4.3-SOURCES.md)。ZIP 创建时间会影响整包 SHA-256，按摘要校验时请使用已发布固定输入。
