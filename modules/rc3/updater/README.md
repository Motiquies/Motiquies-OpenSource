# motiquies_updater

增量更新、签名验证、路径检查、启动确认与失败回滚。Boot.java 只含两把验证公钥。签名端和运营密钥不在这里。

适用 Minecraft 1.21.1 与 NeoForge 21.1.248。参考文件为 `motiquies-updater.jar`。本次选取的 7 个类与参考件的同名文件逐字节相同，参考件共有 7 个类。

[许可](LICENSE) · [输入与类指纹](dependencies.lock.json) · [复编说明](../README.md)

在仓库根目录运行，输出选在仓库外，依赖须先自行合法取得。

```
python -B tools/rebuild_rc3.py updater --sdk <external-dependencies> --output <new-external-directory>
```
