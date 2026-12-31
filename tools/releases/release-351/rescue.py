"""Create independent repair downloads. Never mix the add-on with the bootstrap installer."""
import argparse
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED
import tempfile
from compile_release import VERSION, BOOT, RETRY, LOCK, checked, external
from package_release import put, stamp

ADDON = """Motiquies 自动更新恢复工具

只用于 3.4.3、3.4.4、过渡版 3.4.5 或 3.5.0 客户端已回退、没有重试入口的情况。正常升级和 3.5.1 全新安装都用不到。
1. 先保存报错画面和 .motiquies-update/events.log。完全退出游戏，用启动器打开这次出错的游戏目录。
2. 检查 mods 内有没有 motiquies-update-recovery 开头的 JAR。如已有或被禁用，先联系维护组，避免装两份。
3. 对照发布页校验 ZIP。把它解压到临时目录，只将 {jar} 复制进当前实例的 mods，保留原更新器和 .motiquies-update。
4. 在原实例的「选项」中确认自动更新已开启，再打开原实例，阅读失败提示。先检查网络、磁盘空间和安全软件的拦截记录。只在原因处理好后选择「重新尝试自动更新」，确认后正常退出，再开同一实例。
5. 没有入口、状态无法核对、反复失败时请停止重试。保留 .motiquies-update 下的 support.log、events.log 和同次游戏日志。分享前遮住账号、令牌、聊天内容和本机路径。
6. 需要另装时保留旧目录。把完整整合包安装到新目录，在新游戏「选项 → Motiquies 数据迁移」中预览、导入。核对数据后再清理确定多余的下载件。
若单独添加本工具后旧版不能启动，先退出游戏，只移出本次自己添加的 JAR。不要移除整合包自带的组件。

For a rolled-back 3.4.3, 3.4.4, 3.4.5 or 3.5.0 instance without a Retry action. Already bundled with 3.5.1.
Save the error and events.log. Quit, verify this ZIP, and copy only {jar} to mods in that instance. Stop if a copy is already present or disabled.
Keep the existing updater, settings and .motiquies-update. Ensure automatic updates are on. Address the reported issue, then select Retry and confirm. Quit normally and reopen that instance.
If recovery is unavailable or fails again, stop. Save support.log, events.log and the game log. Remove tokens and personal details before sharing them.
If this optional tool prevents an older client from starting, remove only the file you just added. For a separate installation, keep the original and use Options to import player data.

SHA-256  {sha}  {jar}
"""

BOOTSTRAP = """Motiquies 3.5.1 更新器

仅供已经能正常进入 3.5.1 主菜单、需要修复原版更新器的玩家。正常更新时无需手动替换。
如果已经回退、更新尚未完成、文件名不同或使用自定义更新器，请先联系维护组。
退出游戏，核对 ZIP 的 SHA-256。把游戏目录 mods 下的 {jar} 复制到 mods 以外备份。
解压下载件，只用其中的 {jar} 覆盖同名文件。保留 .motiquies-update、个人配置和存档。
重新启动同一实例。如异常，退出并还原备份。确认能启动、能进服且更新正常后，再清理本次多余下载件和临时副本。

Only for a working 3.5.1 instance with a stock updater. Do not use during a pending update or rollback.
Quit, verify the ZIP and save the original {jar} outside mods. Extract and replace only the same-named JAR.
Keep .motiquies-update and all player data. Restore the original if startup fails. Remove redundant downloads only after verifying the game.

SHA-256  {sha}  {jar}
"""


def make(built, dest):
    dest = external(dest)
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix="tools351-") as tmp:
        out = Path(tmp) / "tools"
        out.mkdir()
        for name, jar, key, document in (("Update-Recovery", RETRY, "recovery", ADDON),
                                         ("Updater", BOOT, "bootstrap", BOOTSTRAP)):
            payload = checked(built / jar, LOCK[key]).read_bytes()
            text = document.format(jar=jar, sha=LOCK[key]).replace("\n", "\r\n").encode("utf8")
            target = out / f"Motiquies-{name}-{VERSION}.zip"
            with ZipFile(target, "x") as z:
                put(z, jar, payload, ZIP_STORED)
                put(z, "README.txt", text)
            stamp(target)
        out.rename(dest)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("built", type=Path)
    cli.add_argument("dest", type=Path)
    make(**vars(cli.parse_args()))
