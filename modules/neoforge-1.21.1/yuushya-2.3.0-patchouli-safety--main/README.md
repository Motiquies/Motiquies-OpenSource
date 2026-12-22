# Yuushya 2.3.0 Patchouli Safety

Patch-only project for the Yuushya 2.3.0 Patchouli safety adjustment. The
repository contains the reproducible overlay and verification script only;
the original Yuushya JAR is supplied by the operator at build time and is not
redistributed.

Build and verify in PowerShell:

```text
./build_yuushya_230_patchouli_fix.ps1 -OutputJar <external-output-JAR> -OriginalJar <authorized-Yuushya-JAR>
python test_yuushya_230_patchouli_fix.py
```

The patch scripts are MIT-licensed. Respect Yuushya and Patchouli upstream
licenses when producing a combined artifact.

---

# Yuushya 2.3.0 Patchouli Safety（中文）

Yuushya 2.3.0 Patchouli 安全调整的纯补丁工程。仓库只含可复现覆盖脚本和校验脚本，
原始 Yuushya JAR 由使用者在构建时提供，不重新分发。

PowerShell 构建和校验命令见上方；补丁脚本采用 MIT，组合制品时请遵守 Yuushya 与
Patchouli 的上游许可证。
