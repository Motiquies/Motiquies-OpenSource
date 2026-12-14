# motiquies_synaxis_survival_wiring

控制线缆生存配方、驾驶和接线权限、设备归属以及 Sable 装拆联动。包含配方与解锁进度，依赖面板归属组件。

适用 Minecraft 1.21.1 与 NeoForge 21.1.248。参考文件为 `motiquies-synaxis-survival-wiring-0.2.0.jar`。本次选取的 11 个类与参考件的同名文件逐字节相同，参考件共有 11 个类。

[许可](LICENSE) · [输入与类指纹](dependencies.lock.json) · [复编说明](../README.md)

在仓库根目录运行，输出选在仓库外，依赖须先自行合法取得。

```
python -B tools/rebuild_rc3.py synaxis-survival-wiring --sdk <external-dependencies> --output <new-external-directory>
```
