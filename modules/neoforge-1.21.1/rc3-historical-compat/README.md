# RC3 旧版兼容组件的私有重建记录

Pattern Schematics 断线保护来自 3.3.0 客户端项目的 compat/pattern-schematics-disconnect。保留空玩家或游戏模式时进入旁观清理分支的行为。月球转服来自 3.4.0 隔离回归工程的 moon-bridge，要求操作员在本机通过 MOTIQUIES_LEGACY_TRANSFER_HOST 指定原始目标。目标不随代码分发，也不会在构建时连接。两者保留原许可标记，正式发布资格默认关闭。

使用 Python 3.14、JDK 21.0.10 和来自本机公开构建工具的平铺 SDK。每条命令都在独立目录生成一个 JAR。按组件 lock.json 检查依赖、成员与完整归档。参数依次为组件名、javac 文件、SDK 和仓库外的输出目录。

    python -B build.py pattern /path/to/javac /path/to/sdk /tmp/compat-build
    python -B build.py moon /path/to/javac /path/to/sdk /tmp/compat-build

本地复编两个组件后，完整归档摘要分别命中公开 RC3 客户端与隔离服参考值。没有重新登录游戏或验证转服操作。不会更改生产服。若需回退构建流程，切回此前已验证的提交并保留已有运行文件。
