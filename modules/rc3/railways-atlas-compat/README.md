# motiquies_railways_atlas

在实体方块图集加载后再发布 Railways 幽灵轨道贴图。

适用 Minecraft 1.21.1 与 NeoForge 21.1.248。参考文件为 `motiquies-railways-atlas-0.1.0-isolated.jar`。本次选取的 4 个类与参考件的同名文件逐字节相同，参考件共有 4 个类。

[许可](LICENSE) · [输入与类指纹](dependencies.lock.json) · [复编说明](../README.md)

在仓库根目录运行，输出选在仓库外，依赖须先自行合法取得。

```
python -B tools/rebuild_rc3.py railways-atlas-compat --sdk <external-dependencies> --output <new-external-directory>
```
