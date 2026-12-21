# 矿车树场补种 0.1.0

服务端，Minecraft 1.21.1，NeoForge 21.1.248，Create 6.0.10，XiyusLogin 1.4-migration6。仅在有归属的矿车机械手把泥土上方的空气格种上樱花、橡树、白桦或云杉树苗时略过登录监听器。其他监听器与真人认证路径保留。覆盖满足条件的所有矿车，适用范围不限于一台设备。

把源码复制到仓库外临时目录。执行 python -B build.py "<NeoForge、Minecraft、Create、Mixin 的编译类路径>" "<JDK 21 javac 路径>"。生产前核对依赖指纹与备份，回滚时安全停服并移除这个独立 JAR。原本已种下的树苗会保留。

隔离服测试使用匿名化矿车、合成身份和独立轨道，关闭随机生长。四种各 58 个种植位，往返、卸载、重载再往返，累计成功 464 次。无补丁的同条件对照补种 0 次。复启后 232 个位置仍在。未认证普通 ServerPlayer 模拟事件仍被拒绝。没有使用真实玩家账号登录。

依赖指纹见同目录验收记录的对应测试。Create ef87fe5709f1ba1f5b8bb20a2925b5afb4669e178fd6d8bf10c167759eefe37a，XiyusLogin 46bbf450d6790b2e6f20c6b272096e6b410cde00dd9deb16e50bae3a037da795。

SHA-256  82115d3a5fbd683cb05d36996772b372a8c448b985d81aacad50f6876d40114d
