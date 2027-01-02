# Jade Liquid 客户端候选

基于 [Motiquies/Jade-Liquid](https://github.com/Motiquies/Jade-Liquid/tree/7733c0b738d77d21bb3850244e6ebed3730ae276) 的 MIT 补丁，保留原始版权声明及 LICENSE。仅用于 Minecraft 1.21.1、NeoForge 21.1.248 客户端，依赖 Jade，Jade Addons 是兼容验证对象。不要放入服务端。

## 重建

请使用 64 位 Temurin 21.0.10、CPython 3.14.6 自带的 zlib-ng 2.2.4 及 Git。本次使用 Python 3.14.6 复编，产物包含 44 个 JAR 成员。压缩库版本可能影响整包哈希，请以指定工具链和完整 SHA-256 为准。把 JAVA_HOME 指向 JDK。测试环境使用 javac 21.0.10。将平铺的 SDK 路径、含 sdk 哈希表的锁文件和已验证的模组目录填入三个参数。构建器逐一核实 SDK、Jade 15.10.6 和 Jade Addons 6.1.0。原版工具链文件由各自的来源提供。

本目录只需要分发 build_jade.py、jade-liquid-0.1.0-mqs352.patch、LICENSE 及本说明。将 jade 目录复制到仓库外。令 $sdkLock 指向上级打包工程的 inputs.lock.json。执行命令时使用干净目录，避免已有 patched 或 dist-mqs352。补丁中的新增文件需要进入 Git 索引供构建器验证，所以补丁命令使用 --index。

```powershell
git clone -c core.autocrlf=false https://github.com/Motiquies/Jade-Liquid.git patched
git -C patched checkout --detach 7733c0b738d77d21bb3850244e6ebed3730ae276
git -C patched apply --index --check ../jade-liquid-0.1.0-mqs352.patch
git -C patched apply --index ../jade-liquid-0.1.0-mqs352.patch
py -3.14 -B -X utf8 build_jade.py --patched --sdk "$sdk" --sdk-lock "$sdkLock" --mods "$mods"
Get-FileHash -Algorithm SHA256 -LiteralPath dist-mqs352/jadeliquid-0.1.0-mqs352.jar
```

- 补丁 SHA-256 为 1ba9ea34064afd57563350bfe3c394cb9727d21984f4eda958a4431add36ad6a。
- 构建脚本 SHA-256 为 2d61a64262852166be795bc80fbb3e13282597dae8cac812c8eb0a5f857831c5。
- 本版 JAR 大小为 67,750 字节，SHA-256 为 8b37a782fccb08d8ff3f6532b8e2646852c0be31fd2f35d5f38f8916414f8548。
- 补丁和 LICENSE 必须保持原始 LF 字节。dist-mqs352/build.json 记录编译及依赖摘要。JAR 中保留作者 MIT 许可。

## 构建 12 的行为及验收

Jade Liquid 默认关闭，保留原提示框和红心。玩家随时可以在 Jade 设置首页进入「Jade Liquid 设置」，手动开启「总开关」。未向整合包写入玩家配置。Jade 和 Simple Voice Chat 本体保持不变。

此前候选 09 在关闭效果时仍会在渲染后把透明度写成 0，导致提示框几乎不可见。候选 10 修订渲染生命周期。构建 11 沿用同一份 JAR，只更新两包安装说明及对应校验。构建 12 在实际绘制前读取当前总开关，避免手动关闭后第一帧仍显示缓存的玻璃材质。请使用上级项目 jade_qa.py 检查关闭和开启后的透明度，再在游戏中核对不同颜色、宽度及实际操作。该脚本使用真实 JAR、轻量配置和渲染环境替身，不能代表完整客户端表现。

目录条目 catalog-entry.json 仅用于 3.5.2 客户端图鉴。来源链接指向固定上游基线，补丁由本目录维护。
