# 重建引擎

`rebuild/` 保存把公开源码与锁定外部输入装配成完整 staging 或发布物的脚本。
三个子目录对应三条相关但不同的重建路径：

| 目录 | 目标 | 入口 |
| --- | --- | --- |
| `stable-3.4.1/` | 以公开仓库和合法外部输入重建 Motiquies 3.4.1 客户端与服务端 staging，并逐项对账 | [stable-3.4.1/README.md](stable-3.4.1/README.md) |
| `from-upstream/` | 从 Mechanomania 1.1.13.1 原包、锁定上游依赖和公开源码直接重建 3.4.0-RC3 及 3.4.1 基础 staging | [from-upstream/README.md](from-upstream/README.md) |
| `rc3/` | 以 RC2 标准包/便携包为基线重建 RC3 标准包、便携包与服务端升级包 | [rc3/README.md](rc3/README.md) |

## rebuild/from-upstream/

这是 3.4.1 完整重建的第一阶段引擎，核心是 `build.py`（负责总体装配）和按功能拆分的
辅助模块。辅助模块清单、调用顺序和每个文件的职责见
[MODULES.md](from-upstream/MODULES.md)。

主要数据文件（均只包含路径、摘要与规则，不含第三方二进制）：

- `inputs.json`：Mechanomania 上游、各下载源、服务端模组与依赖的摘要锁；
- `client.json`：客户端 4,800+ 覆盖文件的路径、目标 SHA-256 与生成方式/配方；
- `components.json`、`configs.json`、`notices.json`、`profile-templates.json` 等：
  额外组件映射、配置修复配方和文本模板；
- `history.lock.json`、`migration-inputs.json`、`painting.lock.json`、
  `trueuuid.lock.json`、`menu-assets.lock.json` 等：特定可选步骤的输入锁；
- `README.md`：每一步需要准备哪些外部输入、可选开关与验收说明。

`from-upstream` 的构建结果还只是未应用稳定文本/稳定组件/3.4.1 覆盖层的 staging；
完整的 3.4.1 流程继续使用 `tools/apply_stable_client_text.py` 等脚本，见
[stable-3.4.1/README.md](stable-3.4.1/README.md)。

## rebuild/rc3/

- `reproduce.py`：历史 RC3 打包脚本，以 RC2 发行包为基线，应用锁定源码、SDK 与外部模组。
- `release.lock.json`：RC3 发行目标的逐文件锁、模块条目和类/资源清单。
- `README.md`、`desktop.md`：准备步骤、外部依赖表和一次电脑端帧时间实测记录。

## 构建原则

1. 输入不匹配时停止，不悄悄使用同名文件替代。
2. 输出写入仓库外的新目录，不覆盖已有构建目录。
3. 保留 ZIP 条目顺序、时间戳、压缩方式和权限，以匹配历史发布字节。
4. 构建报告只证明它覆盖的范围；游戏内行为与生产部署另行验收。

返回[项目结构](../docs/PROJECT-STRUCTURE.md)。
