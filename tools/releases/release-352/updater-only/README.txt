Motiquies 3.5.2 更新器修复包

先看游戏主菜单左下角的版本，启动器里的实例名称可能一直没变。仅供能稳定进入 3.5.2、需要修复原装更新器的玩家。这个包只替换更新器，不能将旧整合包升级到 3.5.2，也不会清除回退保护。

正常自动升级无需安装。升级后首次看到 3.5.2 主菜单时，先等启动确认完成，正常退出。再启动同一实例，等主菜单稳定后正常退出。保持自动更新开启，原装旧更新器会在正常退出时备份并接替。下次冷启动起才使用新的等待时间。

以下情况请先停下
• 正在更新、处于过渡版本、已经回退或提示更新失败。保留提示和更新记录，处理原因后按游戏提示重试。
• 同名文件缺失、被禁用、有多个副本、使用自定义更新器或不确定实例目录。请联系维护组核对。
• 3.5.2 已带更新恢复组件，不要另加 motiquies-update-recovery 开头的文件。

手动修复
1. 保存错误画面并完全退出游戏。从启动器打开刚才运行的实例目录，找到 mods。只处理其中的 motiquies-updater.jar。
2. 核对下载 ZIP 的 SHA-256 与官网校验文件一致。把 ZIP 解压到单独的临时目录。不要将整个 ZIP 放进 mods。
3. 把原来的 motiquies-updater.jar 复制到 mods 之外留作备份。如果原文件的 SHA-256 与文末相同，已经是本版更新器，无需替换。
4. 只用解压出的 motiquies-updater.jar 覆盖原来的同名文件。保留 .motiquies-update 文件夹、选项、地图、收藏和存档。
5. 重启同一实例，核对主菜单版本、进服和更新状态。如启动异常，退出并还原备份。确认一切正常后再清理这次多余的下载件及临时副本。

仍有问题时，保留 .motiquies-update 下的 events.log、support.log（若存在）和同次游戏日志。反馈前遮住账号、令牌、私人聊天和本机路径。若需另装，请保留旧目录，在独立新目录安装完整包后，用「选项 → Motiquies 数据迁移」导入资料。

Motiquies 3.5.2 updater repair kit

Check the version in the lower left of the game’s main menu. The launcher name may stay unchanged. Use this kit only for a working 3.5.2 installation that needs its stock updater repaired. It cannot upgrade an older pack or clear rollback protection.

A normal update needs no manual replacement. Keep automatic updates on. Once the 3.5.2 menu finishes loading, exit normally. Open the same instance, wait for the menu to settle and exit normally again. The supported old updater is backed up and replaced on exit. New timeouts apply on the next launch.

Stop during a pending update, transition, failure or rollback. Keep the logs and resolve the cause before retrying. Ask for help if the stock JAR is missing, disabled, renamed, duplicated or customized, or if the instance is unclear. Recovery is already included in 3.5.2. Never add another motiquies-update-recovery JAR.

1. Save the error screen, exit the game and open the affected instance folder from your launcher.
2. Check the ZIP against the SHA-256 file on the official website. Extract it to a separate temporary folder.
3. Back up mods/motiquies-updater.jar outside mods. If the installed file matches the hash below, skip replacement.
4. Replace only the same-named JAR. Keep .motiquies-update, your settings, maps, bookmarks and saves.
5. Reopen the instance. Check the menu version, joining and updates. If startup fails, quit and restore the backup. Remove extra downloads and temporary copies only after verifying the result.

If problems persist, save events.log and support.log if present under .motiquies-update, along with the game log from that launch. Redact accounts, tokens, private messages and local paths before sharing. For a fresh install, keep the previous folder and import data from Options in the new instance.

SHA-256  68a4a3aa0ec0f5817ac508edfb82b908cbf25260a1a2ef679ef5d0ecd54381ab  motiquies-updater.jar
