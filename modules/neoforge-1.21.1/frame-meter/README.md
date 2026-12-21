# Motiquies Frame Meter 0.2.0

正式客户端的帧时间与联合诊断入口。编译和联机运行分开验证。

用 Java 21，执行 python -B build.py <平铺SDK> <独立输出目录> <javac> <锁定Spark原件>。SDK 与 Spark 以 sdk.lock.json 为准。输出只含项目的诊断代码。

已从本目录对应源码复编，并与正式 3.4.0 中的 JAR SHA-256 逐字节核对。运行时和图形效果未在这次归档中复测。
