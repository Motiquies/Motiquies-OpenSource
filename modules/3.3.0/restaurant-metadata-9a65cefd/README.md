# Maid Restaurant 0.2.9 元数据维护构建

本目录只修改 `maid_restaurant-0.2.9.jar` 的 `META-INF/neoforge.mods.toml`，把作者
发布包内未展开的模板变量替换为固定版本范围，并将模组版本标记为维护构建
`0.2.9+motiquies.metadata.1`。其余 ZIP 条目、目录项、压缩元数据和注释原样保留。

- 输入原件：官方 Modrinth 文件 `maid_restaurant-0.2.9.jar`
  （SHA-256 `cc80278a000b3c7abb91ac923bfebacc60afc7cc7e605d0a63e6eb75373c98a0`）。
- 产物目标：`maid_restaurant-0.2.9+motiquies-metadata.1.jar`
  （SHA-256 `abe85b3883185827d18a55e666692a19eb4f9d39ea899407bc61c84190176e36`）。
- 上游许可：BSD 3-Clause（见原 JAR 元数据）。
- 3.4.1 稳定组件流程：`tools/build_stable_client_components.py --restaurant-original <原件>`。

## 使用

在仓库根目录运行，输出写到仓库外：

```text
python -B modules/3.3.0/restaurant-metadata-9a65cefd/build_restaurant_metadata.py \
  <外部路径>/maid_restaurant-0.2.9.jar \
  <仓库外输出>/maid_restaurant-0.2.9+motiquies-metadata.1.jar \
  <仓库外回执>/restaurant-metadata-receipt.json
```

脚本会写回执 JSON 与 `restaurant-metadata-receipt.diff`；只有 `META-INF/neoforge.mods.toml`
允许变化，并逐条目对照前后 SHA-256。

`test_restaurant_metadata.py` 验证原件摘要、模板展开、拒绝未知元数据和未审查结构。
测试默认读取 `modules/release-3.2.3/maidsoul-upgrade/maid_restaurant-0.2.9.jar`
（外部输入目录）或 `RESTAURANT_CANDIDATE` 环境变量；原件不入库。

历史回执保留在 `build-receipt.json` 与 `build-receipt.diff`（运行于隔离环境，
其中 `runtime_verified` 为 `false`；游戏内验收另行记录）。
