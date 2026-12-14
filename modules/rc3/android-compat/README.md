# motiquies_android_client_compat

安卓渲染与运行时兼容。只覆盖已找回并核实的 Java 文件，缺 ModernUiDsaMixin 的原始源码。

适用 Minecraft 1.21.1 与 NeoForge 21.1.248。参考文件为 `motiquies-android-client-compat-0.1.4.jar`。本次选取的 9 个类与参考件的同名文件逐字节相同，参考件共有 10 个类。

[许可](LICENSE) · [输入与类指纹](dependencies.lock.json) · [复编说明](../README.md)

在仓库根目录运行，输出选在仓库外，依赖须先自行合法取得。

```
python -B tools/rebuild_rc3.py android-compat --sdk <external-dependencies> --output <new-external-directory>
```
