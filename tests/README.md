# 公开测试

`tests/` 中的测试只验证公开源码、锁文件、规则函数和纯 Python 组装逻辑；
不启动 Minecraft，不访问生产，不下载第三方输入，也不包含游戏/JAR 夹具。
少数涉及 Java 构建的测试只验证外部构建器的参数边界或纯函数部分。

## 运行

在仓库根目录：

```text
python -B -m unittest discover -s tests -v
python -B tools/publication_check.py
```

CI 的 `source-check.yml` 在 Ubuntu + Python 3.14 上运行这两条命令。构建脚本中
需要 JDK/外部 JAR 的部分只在操作者提供输入时才会在本地执行。

## 测试文件地图

| 文件 | 覆盖内容 |
| --- | --- |
| `test_from_upstream.py` | `rebuild/from-upstream` 的核心规则：服务端覆盖目标、配置生成、保护组件布局/归一化/ZIP 打包、地图链、历史输入、许可证输入、本地元数据、缓存来源与上游锁 |
| `test_from_sources.py` | 从公开组件源码重建时的资源/类路径边界与 `component_resource` 规则 |
| `test_rc3_rebuild.py` | RC3 发行锁和 `rebuild/rc3` 的校验/打包合同 |
| `test_rc3_archived_inputs.py` | 归档输入（如旧菜单/菜单资源）与上游锁的一致性 |
| `test_historical_client.py` | 历史客户端来源、scarecrow 输入与游戏玩法文件锁 |
| `test_history_inputs.py` | `history_inputs.py` 的允许清单、压缩包读取和 SDK 组合规则 |
| `test_migration_inputs.py` | 迁移输入锁、客户端模板和迁移端口规则 |
| `test_painting_rebuild.py` | 画框源码重建、原色/F7 叠加与 GPL 边界 |
| `test_menu_assets.py` | 菜单原图锁与菜单 JAR 重建规则 |
| `test_cardboard.py` | Fluid Logistics 纸板兼容的锁定输入与重建规则 |
| `test_codec_rebuild.py` | ZstdNet 历史容器/E31 重建规则 |
| `test_client_settings.py` | 客户端初始设置、默认资源、C2ME 历史配置生成 |
| `test_community_defaults.py` | 公开玩法默认值生成 |
| `test_shared_fixes.py` | 四个双端共享覆盖的输入校验与生成 |
| `test_verified_overlays.py` | 本地归档变换与校验（含 notice 保留） |
| `test_apply_341_client_overlay.py` | 3.4.1 客户端覆盖层的清单校验、归档文本和外部 PNG/ZIP 缓存定位、只写模式 |
| `test_output_boundary.py` | 各组件构建器在解析 SDK 输入前拒绝仓库内/同级输出目录 |
| `test_overlay_jdk_boundary.py` | 覆盖层构建器保持显式选择的工具链，不误用默认 `javac` |
| `test_publication_check.py` | 公开指纹清单、二进制拒绝、机器路径/凭证检测和大小写冲突检查 |

## 新增测试

- 只使用合成夹具和文本数据；不要提交 JAR、PNG、ZIP 或真实玩家/生产数据。
- 断言错误输入应被拒绝，而不仅是成功路径。
- 不要在测试中写入仓库内目录；用 `tempfile.TemporaryDirectory()`。
- 不把机器绝对路径写进断言或注释（`publication_check` 会拒绝 `C:/Users` 等）。

返回[项目结构](../docs/PROJECT-STRUCTURE.md)。
