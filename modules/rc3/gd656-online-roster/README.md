# motiquies_tab_count

将在线玩家与 GD656 战绩关联，保留离线战绩视图。

适用 Minecraft 1.21.1 与 NeoForge 21.1.248。参考文件为 `motiquies-gd656-online-count-0.2.0.jar`。本次选取的 5 个类与参考件的同名文件逐字节相同，参考件共有 5 个类。

[许可](LICENSE) · [输入与类指纹](dependencies.lock.json) · [复编说明](../README.md)

在仓库根目录运行，输出选在仓库外，依赖须先自行合法取得。

```
python -B tools/rebuild_rc3.py gd656-online-roster --sdk <external-dependencies> --output <new-external-directory>
```
