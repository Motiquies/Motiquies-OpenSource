# immersive_paintings

沉浸画框的 F7 按需翻译、取消、目标变化及失败重试。基于 Luke100000 的 Immersive Paintings 0.7.15，保留原 GPL-3.0-only 条款。本目录的三个 Java 文件实现翻译改动，[原色修改](rgb-delta.json)记录另外五个 Java 文件的修改和两种语言的增量。文件中每条修改记录按顺序保存起始行、结束行和新行。行号从零起，结束行不包含在修改内。

**源码补正**　RC3 画框 JAR 内的历史源码 ZIP 遗漏了五个 Java 文件的原色改动。请按[从上游重建](../../../rebuild/from-upstream/README.md)取得固定提交和依赖。重建程序在 `painting-build/client-source` 生成补齐后的工程，在 `painting-build/server-source` 生成服务端工程。两份工程保留原作者、许可和第三方声明。详见[改动记录](SOURCE-NOTES.md)。

适用 Minecraft 1.21.1 与 NeoForge 21.1.248。完整重建路径核对客户端 91 个类、服务端 90 个类和两个完整 JAR。下面的独立命令只核对 F7 翻译功能的 6 个类，仍需清单锁定的编译输入。

[许可](LICENSE) · [输入与类指纹](dependencies.lock.json) · [复编说明](../README.md)

在仓库根目录运行，输出选在仓库外，依赖须先自行合法取得。

```
python -B tools/rebuild_rc3.py painting-key --sdk <external-dependencies> --output <new-external-directory>
```
