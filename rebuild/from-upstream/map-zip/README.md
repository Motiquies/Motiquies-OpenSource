# MapSyncer 旧版 ZIP 读取差异

[MapSyncer](https://github.com/RuoChennn/MapSyncer-for-XaeroWorldmap/tree/04e5d9c542d5fd0e56fb63b3be87f0dba3091a47) 原作者为 Ruo_Chen / RuoChennn。此目录中的修改及测试采用 [GPL-3.0-only](../../../modules/mapsync-hybrid-server/LICENSE-GPL-3.0.txt)。原始发布包另有 [QOS.ch 声明](../../../modules/mapsync-hybrid-server/LICENSE-UPSTREAM-QOS.txt)。参见[上游归属及修改记录](../../../modules/mapsync-hybrid-server/NOTICE.md)。

Motiquies 维护者于 2026-12-02 修改了客户端 HashUtils 对本地 ZIP 的签名读取方式。普通区域文件只需读头尾各四个字节。带注释或历史标记的文件可能回退到分段搜索。这个检查用于兼容原来的签名识别，不能代替完整 ZIP 校验。

[构建脚本](../map_chain.py) 从已锁定的上游源码树读取 HashUtils.java。changes.json 只包含以零为起点的行区间和插入内容，按逆序应用以保持原行号。脚本核对修改前后的摘要，用 JDK 21 的 --release 17 编译单个类，在刚从源码生成的客户端快照中替换该类。最终 JAR 须匹配 RC3 清单。

RegionZipIoTest.java 使用合成输入核对字节数组和路径两种检查，另用 700 个区域 ZIP 及 JFR 检查读取字节数。运行命令见[复建说明](../README.md)。测试无需玩家地图。分发时应保留 GPL 对应源码、构建脚本、变更及第三方许可声明。
