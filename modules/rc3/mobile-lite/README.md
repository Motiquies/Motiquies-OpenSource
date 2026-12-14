# motiquies_mobile_lite

安卓轻量与流畅预设、设置恢复、阻止远景自动重开及地图变更通知合并。桌面端不启用预设。

适用 Minecraft 1.21.1 与 NeoForge 21.1.248。参考文件为 `motiquies-mobile-lite-0.2.2.jar`。本次选取的 10 个类与参考件的同名文件逐字节相同，参考件共有 10 个类。

[许可](LICENSE) · [输入与类指纹](dependencies.lock.json) · [复编说明](../README.md)

在仓库根目录运行，输出选在仓库外，依赖须先自行合法取得。

```
python -B tools/rebuild_rc3.py mobile-lite --sdk <external-dependencies> --output <new-external-directory>
```
