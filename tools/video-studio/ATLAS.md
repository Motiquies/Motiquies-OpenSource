# 路线版入门教程

3.5.2 的最新两集在 [安卓改键与日志实拍](android-352/README.md)。下文保留上一轮路线基础片和语音分支的原始计时，最终合并结果按 [timing.json](android-352/timing.json) 核对。

先在这里改 27 集正片。另有弹窗定位、卸载与日志三个独立样片，它们不会重复计入正片总时长。保留已有集号，05 没有独立成片。旧的 16 集仍可用 [videokit.py](videokit.py) 检查。

| 想核对的内容 | 入口 |
| --- | --- |
| 导航、分册与按人群选集 | [atlas_viewer.py](atlas/atlas_viewer.py) 和 [atlas_book.py](atlas/atlas_book.py) |
| 路线卡片、镜头和衔接 | [atlas_stage.py](atlas/atlas_stage.py)、[atlas_edit.py](atlas/atlas_edit.py) 和 [atlas_links.py](atlas/atlas_links.py) |
| 电脑目录、启动器、游戏设置及动态概念 | [pc_guide_scenes.py](atlas/pc_guide_scenes.py)、[pc_explain.py](atlas/pc_explain.py) 和 [concept_live.py](atlas/concept_live.py) |
| 安卓、绑定与已有玩家 | [mobile_guide.py](atlas/mobile_guide.py)、[concept_binding.py](atlas/concept_binding.py) 和 [return_guide.py](atlas/return_guide.py) |
| 软件管理、替换、弹窗定位与鼠标对位 | [field_cinema.py](atlas/field_cinema.py)、[field_tools.py](atlas/field_tools.py)、[field_scan.py](atlas/field_scan.py) 和 [pointer_path.py](atlas/pointer_path.py) |
| 样片 | [finder_take.py](atlas/finder_take.py)、[example_reel.py](atlas/example_reel.py) 和 [log_walk.py](atlas/log_walk.py) |

## 没有录像也能检查哪些内容

在本目录用 CPython 3.12 和 [制作依赖](requirements.txt) 运行。安装方法见[工作室首页](README.md)。保留 Python 断言。输出目录必须在所有 Git 仓库外，且此前不存在。每次检查使用一个新目录。

~~~powershell
$run = Join-Path ([IO.Path]::GetTempPath()) ("atlas-" + [guid]::NewGuid())
py -3.12 -B -X utf8 atlas_kit.py check --out $run
~~~

程序依次复制 [guide](guide) 的共用文本、[atlas](atlas) 的新版替换文件及新增模块，并放入 [atlas-timing](atlas-timing) 的镜头坐标和时码。两个版本不会相互覆盖。合并后的制作目录在 `v2/focus`。使用真正的分集代码生成 `plans/<集号>/text.srt` 和 `chapters.txt`，逐条核对顺序、起止时间、帧数与指纹。检查模式禁止通过 Python 打开媒体、调用子进程和联网。没有解码或重新合成视频。

更改文案、帧数或切点后先运行 `atlas_kit.py plan --out <另一个新目录>`，对照原稿逐条审阅字幕和章节，再审核输出的 `v2/focus/atlas-checks.json` 是否可更新[参考表](atlas-checks.json)。检查不会自动改写参考表。源代码和输入边界的纯标准库测试可在仓库根目录执行。

~~~powershell
py -3.12 -B -m unittest discover -s tests -p 'test*studio*.py'
~~~

## 第 08 集的语音候选片

[voice352.py](atlas/voice352.py) 把语音首次设置与静音分支做成独立候选版。原来 27 集中的第 08 集仍保留。候选的语音片段长 5,516 帧，整集 20,025 帧。片段包括向导、输入和输出、按键通话、音量触发和恢复原设置。遇到不可点的麦克风按钮，先看通话方式。每次按 Esc 关闭设置后，再按 V 才能重开菜单。

`atlas_kit.py check` 另外在 plans/voice-352 中生成并检查候选字幕和章节，不需要录屏。当前校验对照[独立时码表](voice-352-checks.json)，不把候选重复计入 27 集。修改后先在新的工作区 plan 并检查与实际剪辑的差异。

若要渲染，在独立工作区先备齐 08 其余原始镜头缓存、已许可的输入和本地音频编排，按上文的 environment 设置非检查环境。进入这个工作区的 v2/focus，将 MQ_VOICE_SOURCE 指向有权使用的四份录屏的共同目录。源文件相对路径和 SHA-256 见脚本 SOURCES 和 PIN。运行 `python -B -X utf8 voice352.py --render` 只输出语音画面，`--all` 重做完整的候选片并导出字幕和语音节选。视频输出位于工作副本的 preview 目录。更改源文件后应在新目录重新准备输入，不要混用已生成的草稿。

仅想先复查字幕、图标与鼠标位置，可在 tools/video-studio 中运行以下脚本。先在本机设置三个环境变量。ATLAS_WORK 指向已用 prepare 配齐视觉输入的工作目录，MQ_FONTS 指向已有使用权的 HarmonyOS Sans SC 字体目录，MQ_VOICE_SOURCE 指向四段原始录屏的目录。后两个变量需要在生成环境后单独传入。示例写出六帧拼图，不需要音乐、视频成片或连接服务器。

~~~python
import os, subprocess, sys
from pathlib import Path
import atlas_kit

focus = Path(os.environ["ATLAS_WORK"]).resolve() / "v2/focus"
env = atlas_kit.environment(focus, plan=False)
for name in ("MQ_FONTS", "MQ_VOICE_SOURCE"):
    env[name] = str(Path(os.environ[name]).resolve(strict=True))
script = """
import voice352 as v
v.preview_environment()
v.check_sources()
v.sample([150, 1456, 2620, 3431, 4297, 5401], "verify-sample", 334, 3)
"""
subprocess.run([sys.executable, "-B", "-X", "utf8", "-c", script],
               cwd=focus, env=env, check=True)
~~~

运行第 08 集的完整版还需要补齐 ATLAS_WORK 下的 card-film/08 镜头缓存与本地音频。只要使用 3.5.2 的语音画面，可将示例末两行中的命令参数换成 `[sys.executable, "-B", "-X", "utf8", "voice352.py", "--render"]`。测试 27 集的分镜使用 Python 3.12，整个仓库的发行校验按 CI 使用 Python 3.14。

录屏来自没有联网的本地客户端。首次打开和不同镜头之间通过游戏内置的菜单入口录制，向导、按钮和键位均为真实控件。没有使用真实麦克风或验证多人通话。分支中停下配乐，只保留界面操作音效。时间表、标签和镜头坐标可随代码维护，四份视频、声音和第三方游戏资源不包含在仓库内。

## 私有素材交接

[输入表](atlas-inputs.json) 仅包含逻辑路径、大小、类型和 SHA-256。录屏、照片、网页截图、图标、以往成片、指针修正数据库都留在制作方手里。只有在素材已获准用于当前制作时才可以使用。请先读[素材边界](PROVENANCE.md)。

- 拿到同目录结构的私有视觉包，可用 `atlas_kit.py prepare --out <全新工作目录> --media <素材根目录>`。输入验证与复制后复验都有校验和检查。另请预留足够的工作空间。
- 已有不同目录结构时，用 `--map <仅存本机的映射文件>` 代替 `--media`。JSON 对象的键必须完整对应输入表的 path。值是单份本地原件的路径，允许相对于该 JSON 的位置。不要将映射表上传。
- [索引](atlas-timing/gallery/index.json) 为旧版镜头分配中性代号。previous-export 供路线预览使用。retouch-cache 用于实拍指针校正。输入表不会向网络请求任何缺件。
- `atlas_kit.environment(focus, plan=False)` 给出工作目录对应的路径变量。字形、动态标志和已获许可的音效按原有制作流程另备。音乐仅保留剪辑代码及空位，本地曲目表、授权记录、混音工程、曲目本身均不在此仓库。若需混音，制作方另行提供与 [atlas_music.py](atlas/atlas_music.py) 相符的本地编排和署名表。
- 网站发布脚本、实拍所用教学机、网页离线册的私人输入和索引缩略图不属于这套源码。本文只验证分集逻辑、字幕、章节及来源映射。全片画质、音画同步和录屏里的隐私遮盖仍需持有素材的一方逐片审看。
