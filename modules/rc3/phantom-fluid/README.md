# motiquies_phantom_fluid_compat

处理旧版流体包裹并衔接新旧运输方式，含 JEI 转移兼容。

适用 Minecraft 1.21.1 与 NeoForge 21.1.248。参考文件为 `motiquies-phantom-fluid-compat-0.2.1-PROTOTYPE.jar`。本次选取的 4 个类与参考件的同名文件逐字节相同，参考件共有 4 个类。

[许可](LICENSE) · [输入与类指纹](dependencies.lock.json) · [复编说明](../README.md)

在仓库根目录运行，输出选在仓库外，依赖须先自行合法取得。

```
python -B tools/rebuild_rc3.py phantom-fluid --sdk <external-dependencies> --output <new-external-directory>
```
