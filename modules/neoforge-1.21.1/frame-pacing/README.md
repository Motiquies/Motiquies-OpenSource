# Frame Pacing 0.1.4

正式 3.4.0 客户端帧调度、视频设置桥接与客户端兼容钩子的现行源码。除 VideoSettings 来自 RC4C 构建，其余 Java 来自 RC4 验收源码。第三方字节码由锁定输入本机提供。

使用 Python 3.14、JDK 21.0.10 以及 artifact.lock.json 列出的平铺 SDK。执行 python -B build.py --sdk <SDK> --javac <javac> --output <仓库外输出>。

33 个类、资源及整份 JAR 均已与正式发布逐字节核对。本次未重新启动游戏。
