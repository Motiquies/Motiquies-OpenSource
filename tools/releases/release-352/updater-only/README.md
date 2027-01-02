# 单独恢复 3.5.2 更新器

只用于主菜单已稳定显示 3.5.2 且确实需要还原同名原装更新器的实例。先正常退出。仍在过渡、下载、失败回退或等待确认时，请参考[更新与恢复的适用范围](../README.md)。旧版独立恢复组件与此处的 ZIP 用途不同。

维护者在仓库外的干净副本中执行以下命令。`$standardZip` 为构建 13 的完整标准包。构建默认拒绝覆盖不同内容，可重复验证。核对保存的两份历史工具时可追加 `--history` 及其目录。

```powershell
py -3.12 -B -X utf8 updater-only/manual_352.py build --standard "$standardZip" --full --report
py -3.12 -B -X utf8 updater-only/manual_352.py verify --standard "$standardZip" --full
```

程序逐字节提取完整包里同一份更新器并比对菜单内嵌副本，附上[中英文说明](README.txt)，不运行 JAR。未指定 `--full` 时要求有独立整包复建记录和配套校验文件。独立包为 36,443 字节，SHA-256 为 `5b72fb31a5b685453c4548af0bb4899ce9bc7d9e044d28d9d4c4878b29d4e60c`。仅由官网帮助页提供，不属于中国线路的四份整合包文件。
