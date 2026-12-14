# motiquies_pottery_compat

陶罐图案、组件保存与动态合成兼容。

适用 Minecraft 1.21.1 与 NeoForge 21.1.248。参考文件为 `motiquies_pottery_compat-0.3.0-isolated.jar`。本次选取的 13 个类与参考件的同名文件逐字节相同，参考件共有 13 个类。

[许可](LICENSE) · [输入与类指纹](dependencies.lock.json) · [复编说明](../README.md)

在仓库根目录运行，输出选在仓库外，依赖须先自行合法取得。

```
python -B tools/rebuild_rc3.py pottery --sdk <external-dependencies> --output <new-external-directory>
```
