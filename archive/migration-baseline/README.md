# 迁移基线归档（公开子集）

本目录只保留公开重建仍需引用的少量迁移文本，不包含完整迁移仓库副本、第三方 JAR
或构建缓存。完整迁移源码由固定提交的公开仓库
`YU322142/migration-collab-repo@354bf6af8d186d7b154c8423cbafa3e9a28a7349`
提供。

| 路径 | 内容 |
| --- | --- |
| `pack/client-config/buildguide.cfg` | 重建引用的客户端配置文本 |
| `pack/client-config/chunky/tasks/minecraft/overworld.properties` | chunky 任务属性 |
| `pack/server-kubejs/data/minecraft/dimension_type/overworld.json` | 维度类型覆盖文本 |
| `outputs/projects/resource-error-overlay-1.21.1/` | 资源错误覆盖层的 PowerShell 构建脚本、`README.md`、`RESOURCE_ERROR_AUDIT.md` 与纯文本资源 |

`rebuild/from-upstream/migration-inputs.json` 记录构建时从该固定提交读取哪些
源码文件以及所需摘要；`migration_inputs.py` 与 `migration_ports.py` 负责按锁校验
并构建，不读取本机安装实例。

返回[归档总览](../README.md)。
