# Motiquies Wilderness

`motiquies_wilderness` 是 NeoForge 21.1.248 / Minecraft 1.21.1 的独立 26.3 玩法回移候选。原型玩法与名称参考 Mojang 的 Wilderness Bound。营地模板和程序生成的材质使用本模块脚本，个别模型、贴图与声音引用游戏运行时已有资源。[原版更新说明](https://www.minecraft.net/en-us/article/minecraft-java-edition-26-3)

保留原运行时模组 ID 和所有注册路径。新版地形、建筑及营地和旧素材来源见 [生态说明](NATURE.md) 与 [建筑来源与验收](docs/building-qa.md)。`c2a68903e7bc48d716587c589d07abf8f63c0f743de6d0e6401d80c453972a1e` 是已用生产备份副本验证地形和联机画面的隔离候选指纹。上游组件、开发候选和现用包版本见 [组件登记](../../../registry/components.json) 与[缺口清单](../../../docs/REPRODUCTION-GAPS.md)。

本仓库重新构建的产物与上述候选字节一致，64 种建材和 96 项造型配方的归档检查通过。

## 离线构建

提供 NeoForge 21.1.248 已准备的两套 `libraries`、对应的 TerraBlender 4.1.0.8、发行包 Content Backport 兼容构建和 Java 21。路径都由操作者传入，依赖文件在总仓库外保管。

```powershell
python -B build.py --server-sdk <server-libraries> --client-sdk <client-libraries> --terra-blender <TerraBlender.jar> --content-backport <ContentBackport.jar> --javac <javac-21> --out <outside-repository/motiquies_wilderness-0.1.0-isolated.jar>
python -B tools/verify_building.py <outside-repository/motiquies_wilderness-0.1.0-isolated.jar>
```

生成的结构、像素资源、JAR 与世界实测资产保存在仓库外。手头的模块是私有维护源码，仍需完成发布许可和整包验收后才可纳入发布清单。执行部署前先用同一备份另建旧候选基线。新增区块和物品一旦写入，回滚应同时恢复升级前的世界和匹配的客户端包。
