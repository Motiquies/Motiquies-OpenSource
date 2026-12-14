# moti_fluid_cardboard_compat

保留旧流体包裹相关方块的兼容注册。旧材质和第三方资源未包含。

适用 Minecraft 1.21.1 与 NeoForge 21.1.248。参考文件为 `moti-fluid-cardboard-compat-0.1.0-localtest.jar`。本次选取的 2 个类与参考件的同名文件逐字节相同，参考件共有 2 个类。

[许可](LICENSE) · [输入与类指纹](dependencies.lock.json) · [复编说明](../README.md)

在仓库根目录运行，输出选在仓库外，依赖须先自行合法取得。

```
python -B tools/rebuild_rc3.py fluid-cardboard --sdk <external-dependencies> --output <new-external-directory>
```
