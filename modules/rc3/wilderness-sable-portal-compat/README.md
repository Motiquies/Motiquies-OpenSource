# motiquies_sable_portal_compat

旁观者传送门与已加载的 Sable 移动结构兼容。

适用 Minecraft 1.21.1 与 NeoForge 21.1.248。参考文件为 `motiquies-sable-portal-compat-0.1.0-isolated.jar`。本次选取的 4 个类与参考件的同名文件逐字节相同，参考件共有 4 个类。

[许可](LICENSE) · [输入与类指纹](dependencies.lock.json) · [复编说明](../README.md)

在仓库根目录运行，输出选在仓库外，依赖须先自行合法取得。

```
python -B tools/rebuild_rc3.py wilderness-sable-portal-compat --sdk <external-dependencies> --output <new-external-directory>
```
