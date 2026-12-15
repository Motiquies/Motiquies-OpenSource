# motiquies_menus

主菜单、线路、绑定提示、更新提示与启动确认。保留 Lucide 图标许可。[从原包重建](../../../rebuild/from-upstream/)时可另加 `--menu-art`，指定权利人授权的原始设计目录。该目录直接包含[清单](../../../rebuild/from-upstream/menu-assets.lock.json)中的 12 张 PNG。程序检查图片、53 个编译类和完整 JAR 的 SHA-256。仓库仅提供图片摘要和复建代码，不含品牌图片，也没有授予其分发权。

适用 Minecraft 1.21.1 与 NeoForge 21.1.248。参考文件为 `motiquies-menus-0.2.7.jar`。本次选取的 53 个类与参考件的同名文件逐字节相同，参考件共有 53 个类。

[许可](LICENSE) · [输入与类指纹](dependencies.lock.json) · [复编说明](../README.md)

在仓库根目录运行，输出选在仓库外，依赖须先自行合法取得。

```
python -B tools/rebuild_rc3.py menus --sdk <external-dependencies> --output <new-external-directory>
```
