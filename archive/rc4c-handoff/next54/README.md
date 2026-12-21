# 3.4.0 正式发布记录

3.4.0 已从 RC4C 发布。GitHub 正式版包含两个 ZIP 及对应 SHA-256 文件。官网下载页的正式版提交为 a26c7285889e7d5f90ae7ef6728aa63571173b0f，两个域名均已确认。中国线路已通过访客范围读取与校验文件核对。官网主机保留标准包路径，以及增量更新使用的 RC8 标准包别名。便携包由中国线路和 GitHub 提供。

RC3、RC4、RC4A、RC4B、RC4C 的隔离升降级测试已通过，包含写入失败回退与自定义配置留存。正式更新清单在两个域名逐字节比对成功。内部 RC3～RC7 均指向 RC8，RC8 对应玩家看到的 3.4.0。旧签名清单的回滚目录为官网订阅根目录下的 .3.4.0-feed-rollback。恢复旧清单前核对旧安装包仍可下载。

游戏窗口与升级提示的正式版源码见 src。3.4.0 只更新客户端展示版本和升级路径，当前生产服务端继续使用已部署的 RC4C 兼容构建。

[正式版发布](https://github.com/Motiquies/Motiquies-web/releases/tag/v3.4.0) · [官网下载](https://motiquies.yuchan.moe/server-download.html) · [项目结构与维护说明](../../../docs/PROJECT-STRUCTURE.md)
