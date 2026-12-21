# WorldEdit Direction Property Fix

Patch-only compatibility project for WorldEdit 7.3.8. It publishes the
overlay/build/verification scripts and does not redistribute the original
WorldEdit, Guava, or server JARs.

Preview/build in PowerShell:

```text
./build_worldedit_738_direction_fix.ps1 -OriginalJar <authorized-WorldEdit-JAR> -ServerJar <server-mapping-JAR> -GuavaJar <Guava-JAR> -FailureAccessJar <failureaccess-JAR>
./test_worldedit_738_direction_fix.ps1 -OriginalJar <authorized-WorldEdit-JAR> -FixedJar <generated-JAR> -RuntimeRoot <test-root>
```

The scripts are MIT-licensed; upstream WorldEdit remains governed by its own
license.

---

# WorldEdit Direction Property Fix（中文）

WorldEdit 7.3.8 的补丁工程，只公开覆盖脚本、构建脚本和验证脚本，不重新分发原始
WorldEdit、Guava 或服务端 JAR。

PowerShell 预览/构建命令见上方；脚本采用 MIT，WorldEdit 仍遵守其自身许可证。
