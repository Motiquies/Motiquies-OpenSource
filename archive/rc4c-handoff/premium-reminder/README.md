# XiyusLogin 服务端登录提醒归档

本目录保存 3.4.1 服务端 `xiyuslogin-1.4-migration6.jar` 的密码提醒覆盖源码与构建脚本：

| 文件 | 作用 |
| --- | --- |
| `AddReminder.java` | 字节码注入工具，把提醒逻辑写入副本中的 `AuthManager.class` |
| `PremiumPasswordReminder.java` | 新增到 JAR 的 `org/xiyu/yee/xiyuslogin/compat/PremiumPasswordReminder.class` 源码 |
| `build.py` | 校验输入基线 SHA-256、编译上述源码、注入并写回新 JAR |

## 外部输入

- `--input`：锁定客户端基线 `xiyuslogin-1.4-migration6.jar`（SHA-256
  `46bbf450d6790b2e6f20c6b272096e6b410cde00dd9deb16e50bae3a037da795`）；
- `--sdk`：XiyusLogin/NeoForge 编译依赖平铺目录（外部合法取得）；
- `--jdk`：JDK 21 的 `bin` 目录（脚本调用其中的 `javac.exe`/`java.exe`）；
- `--output`：仓库外的新输出目录。

脚本只替换 `AuthManager.class` 并新增提醒类，其余 ZIP 条目保持原顺序与字节；
不读取账号、密码、会话或玩家数据。XiyusLogin 上游及其许可（见其发布件/源码）由
使用者按原项目条款取得；本目录的修改脚本与新增提醒类按本项目 MIT 说明提供。
