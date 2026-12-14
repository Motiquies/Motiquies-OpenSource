# motiquies_teleport_guard

铁魔法书的传送术在玩家施法时清除残留的实体目标数据，交由法术自身重新确定落点、校验和结算。独立服务端兼容层。

适用 Minecraft 1.21.1 与 NeoForge 21.1.248。参考文件为 `motiquies-teleport-guard-1.0.0.jar`。本次选取的 2 个类与参考件的同名文件逐字节相同，参考件共有 2 个类。

[许可](LICENSE) · [输入与类指纹](dependencies.lock.json) · [复编说明](../README.md)

在仓库根目录运行，输出选在仓库外，依赖须先自行合法取得。

```
python -B tools/rebuild_rc3.py teleport-guard --sdk <external-dependencies> --output <new-external-directory>
```
