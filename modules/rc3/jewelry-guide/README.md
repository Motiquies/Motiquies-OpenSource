# motiquies_jewelry_guide_server

珠宝指南物品的服务端交互兼容。

适用 Minecraft 1.21.1 与 NeoForge 21.1.248。参考文件为 `motiquies-jewelry-guide-server-1.0.0.jar`。本次选取的 1 个类与参考件的同名文件逐字节相同，参考件共有 1 个类。

[许可](LICENSE) · [输入与类指纹](dependencies.lock.json) · [复编说明](../README.md)

在仓库根目录运行，输出选在仓库外，依赖须先自行合法取得。

```
python -B tools/rebuild_rc3.py jewelry-guide --sdk <external-dependencies> --output <new-external-directory>
```
