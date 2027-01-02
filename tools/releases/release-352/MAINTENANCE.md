# 3.5.2 维护源码清单

发布构建为 13。远景设置入口随菜单覆盖层一起构建，窄屏检查要包括视野滑条、右侧按钮与深浅主题。下方构建 11、12 行是历史对照，无法用构建 13 的输出代替。

此工程以已发行的整合包为基线，重建本次改动与两个完整客户端。源码包本身不包含 Minecraft、个人游戏目录、历史回退样本、第三方模组二进制、密钥或在线更新权限。每个交接文件的 SHA-256 记录在同目录的 sources.json。核对方法和命令见 README.md。

| 维护内容 | 编辑位置 | 构建与验证 |
| --- | --- | --- |
| 版本、输入路径与散列 | inputs.py、inputs.lock.json、inputs.example.json | 改版本前审核所有锁定输入。配置文件里的示例盘符仅供说明 |
| 整包、便携版、安装检查 | packs.py、release.py | 只将 delivery 里的两包两校验文件用于完整包验收 |
| 构建 11 的安装说明复核 | compare_notes.py | 对比两份完整包中的逐项内容、脚本常量及校验和。仅原有构建 10 可作为此次对照基线 |
| 差分、发布说明 | delta.py、notes-review.txt | unsigned 为离线资料。新版本与菜单和恢复组件的摘要自动填入 |
| 引导构建 | bootstrap.py、inputs.lock.json | 先重建并比对原版 3.5.1，再生成新版独立引导、菜单中的副本和退出辅助包中的副本 |
| 更新器接替与回滚 | migration_qa.py、qa/HandoffProbe.java、repair/CompatibleBootstrap.java | 校验已知引导、待决状态、持锁、异常备份、内嵌引导、Windows 进程和非 Windows 退出分支 |
| 慢网、历史过渡与预取 | timeouts/、bridge_qa.py、qa/BridgeProbe.java | 执行内存响应器测试，禁止外部连接。检查实际引导的等待参数及每一站的尝试次数 |
| 兼容已有更新器、菜单和版本检查 | patches.py、overlays/MenuTheme.java、overlays/client-mixins.json | 在临时目录整合上游基线，先编译菜单再生成恢复组件 |
| 服务器地址按钮 | overlays/AddressLabel.java、overlays/apply_address.py | 对接原按钮的显示文本与原生回调，勿重绑定 |
| 语音界面 | overlays/Voice*.java、overlays/assets/voicechat/lang/zh_cn.json | UI 混入仅存在于菜单模组，保留语音原模组 |
| 构建 12 的渲染开关复核 | compare_jade.py、jade_qa.py | 核对关闭总开关时复用缓存样式仍会在绘制入口返回。相对构建 11 核对两个包、八段字节范围、同名恢复组件内的唯一改动、模组大小和派生摘要 |
| Jade Liquid 独立扩展 | jade_qa.py、jadeqa/、inputs.lock.json | 核对标准包与便携包内实际 JAR、原 MIT 许可、关闭状态仍有入口、中英文字和总开关读写绑定。再调用实际 MotionController 对 12 类渲染分支做透明度测试，使用本地替身，不运行客户端 |
| Jade 设置页 | overlays/Jade*.java | 只负责菜单的可读性。方块提示面板来自另一个独立项目 |
| 历史暂停核验 | manual.py、repair/ManualInstall.java、repair/ManualReview.java、repair/rc6-to-stable.tsv | 维护已证明过时的回退路径、所需文件和核心清单。不能仅凭版本大小解除暂停 |
| 3.5.0 单独助手 | legacy.py、repair/Legacy350Client.java、repair/legacy-350.txt | 只用于完整官方 3.5.0 历史回退，绝不打入 3.5.2 完整包 |
| 离线更新链 | verify.py、qa/*.java | 3.5.0 到 3.5.1 使用已有签名快照，3.5.2 仅测试本地事务和未签名拒绝 |
| 修复反证与启动计数 | manual_qa.py、frame_qa.py、repair/*Probe.java | 确认 45 帧门槛、成功后仅刷新一次、禁用及重试、事务互斥和真实失败保护 |
| 隔离客户端实测 | client_lab.py、client/RecoveryLab.java、client/fixture/、client/guard/、client/fixture-inputs.json | Windows 内置开发测试，独立于正式启动器，严禁放进发行包 |
| 导出源码 | handoff.py | 仅导出源文件和脱敏报告，不嵌入历史暂存文件、启动参数或截图库 |

## 另备输入

1. 3.4.3、3.5.0 与 3.5.1 正式标准包、3.5.1 便携包和已发布的历史增量快照。前四者为整包，快照里的同名小 ZIP 只有差分内容。另须备好 3.4.4 差分和 signed345、signed351 中锁定的历史清单与差分。
2. 项目基线的 tools/releases 下三个源目录 release-351、retry-350、bridge-350，以及同仓库 modules/rc3/updater 中两个基础类的源码。具体源码、散列、JDK 和 SDK 依赖见 inputs.lock.json。文件不一致会中止，勿自动改锁。
3. Jade Liquid 以 7733c0b738d77d21bb3850244e6ebed3730ae276 为基线，单独应用默认关闭液态玻璃的最终补丁。补丁 SHA-256 为 1ba9ea34064afd57563350bfe3c394cb9727d21984f4eda958a4431add36ad6a。收到的 JAR 须为 8b37a782fccb08d8ff3f6532b8e2646852c0be31fd2f35d5f38f8916414f8548 且含原 MIT 许可。此处不重复存储该项目源码。
4. 梦想与欲望、森罗玩偶的作者原件仅供离线检查，标准包清单仍引用作者原始来源。历史四项暂存文件可从匹配的 3.4.0 正式标准包读取，只校验不运行。
5. 另行实测才需要桌面离线开发夹具。交接包不含任何本机绝对路径的启动参数。运行库、共享资源和课程夹具须自行准备且校验一致。完整包、发布增量和无界面测试不依赖桌面夹具。

更换菜单 JAR 后必须重编恢复组件。单独修改压缩包内的 JAR 会使清单、差分和自动恢复依据相互失配。新版本发布前仍须另行核实服务器兼容、正式签发及下载线路。
