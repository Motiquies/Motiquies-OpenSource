# immersive_paintings

沉浸画框的 F7 按需翻译、取消、目标变化及失败重试。基于 Luke100000 的 Immersive Paintings 0.7.15，保留原 GPL-3.0-only 条款。完整对应源码在 RC3 画框 JAR 的 META-INF/ImmersivePaintings-0.7.15-Motiquies-Source.zip，含 Gradle 工程、语言和第三方声明。此处只列此次功能涉及的三个 Java 文件。

适用 Minecraft 1.21.1 与 NeoForge 21.1.248。参考文件为 `immersive_paintings-neoforge-1.21.1-0.7.15-original-colors-manual.jar`。本次选取的 6 个类与参考件的同名文件逐字节相同，参考件共有 91 个类。

[许可](LICENSE) · [输入与类指纹](dependencies.lock.json) · [复编说明](../README.md)

在仓库根目录运行，输出选在仓库外，依赖须先自行合法取得。

```
python -B tools/rebuild_rc3.py painting-key --sdk <external-dependencies> --output <new-external-directory>
```
