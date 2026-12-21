# DH / Iris 着色器兼容 B10 候选

本目录保存 `motiquies-shader-compat-b10-0.0.1.jar` 相关的原创兼容源码、通用本地
ZIP 适配器和测试脚本。仓库不包含 Distant Horizons、Iris 的上游 JAR、着色器资源、
提取的上游字节码或私有重建配方；这些由使用者按锁和构建环境在仓库外提供。

| 路径 | 说明 |
| --- | --- |
| `src/org/motiquies/shadercompat/` | `motiquies_shadercompat` 兼容插件与 `DhPassSelectionMixin`：在 DH 快照渲染通道前同步 Iris 的正常渲染判定 |
| `ExtractPass.java` | 从用户外部提供的 DH `ClientApi.class` 提取原生方法字节的工具 |
| `resources/` | 模组元数据、Mixin 配置与本项目 MIT 许可 |
| `build_b10.py` | 在本地 QA 布局（`work/release-3.3.0/qa-*`）上编译候选并运行红/绿测试 |
| `test_b10.py` | 对同步、缓存、延迟调用与 shader-off 状态的变异测试 |
| `local_adapter.py` | 通用离线 ZIP 适配器：按配方从用户输入归档复制字节、替换行尾或追加文本，校验后写出新 ZIP |
| `test_local_adapter.py` | 适配器的合成 ZIP 回归测试（错误输入、路径安全、不覆盖原件等） |

## 许可

`LICENSE-Motiquies.txt` 的 MIT 仅适用于新写的 `local_adapter.py`、其合成测试和
`org.motiquies.shadercompat` 插件；不覆盖上游着色器/模组资源、提取字节码、
私有配方或私有重建着色器归档。

## 构建与测试

`build_b10.py` 与 `test_b10.py` 会读取维护者本地的 `work/release-3.3.0/qa-client330`
与 `qa-server330` 布局以及本机 JDK 路径，属于历史候选复现脚本；`local_adapter.py`
与 `test_local_adapter.py` 可在标准 Python 环境独立运行：

```text
python -B modules/3.3.0/shader-followups-b94f5039/test_local_adapter.py
```

3.4.1 重建时，同类的 B10 兼容源码由 `modules/dh-iris-pass-compat/` 与
`rebuild/from-upstream/dh_pass.py` 提供；本目录保留历史候选来源与证据。

返回[3.3.0 说明](../README.md)。
