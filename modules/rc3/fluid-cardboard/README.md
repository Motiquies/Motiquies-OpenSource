# moti_fluid_cardboard_compat

保留旧流体包裹相关方块的兼容注册。旧材质和第三方资源未包含。 [从原包重建](../../../rebuild/from-upstream/)时，提供 `--sdk` 和 [Fluid Logistics 1.2.0 原件](https://www.curseforge.com/minecraft/mc-mods/create-fluidlogistic/files/8379522)。可将原件放入 `--cache` 或用 `--legacy-fluid` 指向文件。脚本在本地提取相应资源、双语名称和斧头标签，结合两个编译类，核验完整兼容 JAR。旧流体模组本身不装入新环境。

适用 Minecraft 1.21.1 与 NeoForge 21.1.248。参考文件为 `moti-fluid-cardboard-compat-0.1.0-localtest.jar`。本次选取的 2 个类与参考件的同名文件逐字节相同，参考件共有 2 个类。

[许可](LICENSE) · [输入与类指纹](dependencies.lock.json) · [复编说明](../README.md)

在仓库根目录运行，输出选在仓库外，依赖须先自行合法取得。

```
python -B tools/rebuild_rc3.py fluid-cardboard --sdk <external-dependencies> --output <new-external-directory>
```
