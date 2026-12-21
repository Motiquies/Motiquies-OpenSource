# TrueUUID 3.4.1 服务端登录兼容补丁

`auth.patch` 是 Motiquies 对 TrueUUID 1.2.1 服务端登录逻辑的修改补丁，由
`tools/releases/side-builds-3.4.1/build-trueuuid-341-server.py --patch` 应用到
操作者提供的 TrueUUID 源码（`--source`）并编译。

- 上游项目：TrueUUID 1.2.1（LGPL-3.0；原项目及其许可文件由使用者从合法来源取得）。
- 补丁涉及：`mixin/server/ServerLoginMixin.java`、`server/LoginAttempt.java`，并新增
  `server/PasswordFallback.java`，用于在同一时间预算内重试已核验账户登录并在
  XiyusLogin 普通密码挑战可用时保留账户身份。
- 本目录只保存文本补丁；不包含上游源码、JAR、登录数据库、会话或玩家数据。
- 脚本会校验补丁 SHA-256 为 `dbda7930d49e92fd55aef3331d2dca113c274f98b80dfcbaca63799864e4d5b2`，
  并检查编译后只改动预期的五个类。
