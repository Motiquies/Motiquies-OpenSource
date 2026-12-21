# modules/3.3.0/

3.3.0 时期保存的组件输入，部分仍被 3.4.1 稳定组件构建流程使用：

| 目录 | 状态与作用 |
| --- | --- |
| `client-project-413b1faf/` | 3.3.0 客户端迁移工程（含历史版本快照与 `package_jar.py`）；现行迁移组件规范位置是 `modules/client-data-migration/` |
| `restaurant-metadata-9a65cefd/` | Maid Restaurant 0.2.9 元数据维护构建脚本与测试；由 `tools/build_stable_client_components.py --restaurant-original` 调用 |
| `restaurant-workpoint-e41/` | 餐厅汤锅/炒锅工作点候选兼容组件（E41）源码、夹具与报告；规范 1.1.0 源码见 `modules/restaurant-workpoint/rc3/` |
| `shader-followups-b94f5039/` | DH/Iris 着色器兼容 B10 候选源码、构建/测试脚本与资源 |
| `tom-jei-b2e78d37/` | Tom Storage 与 JEI 搜索隔离桥的历史构建、证据与报告；规范源码见 `modules/tom-jei-isolation/` |

这些目录的 README、`PROVENANCE` 和锁文件记录了当时的版本、验收范围与已知限制。
历史快照中的 Java 源码保持当时字节/行号，不作为注释行修改对象；解释放在各自
说明文档中。

返回[modules 索引](../README.md)。
