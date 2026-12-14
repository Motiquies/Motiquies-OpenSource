# motiquies_wilderness

回移玩法的独立 Java 实现，包括探索地图、异步搜索、杨树、营地放置与生态兼容。玩法参考 Mojang 的 Wilderness Bound。未收入游戏贴图、声音、模型、结构、数据或其生成材料。仅凭此目录不能复原完整资源。

适用 Minecraft 1.21.1 与 NeoForge 21.1.248。参考文件为 `motiquies-wilderness-26.3-parity-0.1.1-ui-qa.jar`。本次选取的 68 个类与参考件的同名文件逐字节相同，参考件共有 68 个类。

[许可](LICENSE) · [输入与类指纹](dependencies.lock.json) · [复编说明](../README.md)

在仓库根目录运行，输出选在仓库外，依赖须先自行合法取得。

```
python -B tools/rebuild_rc3.py motiquies-wilderness --sdk <external-dependencies> --output <new-external-directory>
```
