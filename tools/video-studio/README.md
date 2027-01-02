# Motiquies 视频工作室

当前入门教程请从[路线版 27 集与三个样片](ATLAS.md)开始。3.5.2 的[安卓改键与日志实拍](android-352/README.md)保留两集替换剪辑和验收步骤。下方 16 集入口保留给旧版维护，宣传片仍按本页操作。

这里维护入门教程、Never Say Goodbye V23、海滨 V8 和 Spell V44/V45 的制作程序。可以直接检查剪辑、生成字幕和演示鼠标动画。还原含游戏画面的成片需要有权使用的原始素材。项目不启动游戏、连接服务器或下载媒体。

| 想改什么 | 从哪里开始 |
| --- | --- |
| 16 集教程的分集、章节和导航 | [routes.py](guide/routes.py) 决定路线，[lesson_ids.py](guide/lesson_ids.py) 对应公开集号，[package_film.py](guide/package_film.py) 生成内嵌章节和字幕 |
| 教程的录屏、画面标注、空间和鼠标 | [director.py](guide/director.py)、[series_edit.py](guide/series_edit.py)、[machine.py](guide/machine.py)、[test_mouse.py](guide/test_mouse.py) |
| 弹窗清理、软件选择、备用安装、旧玩家迁移 | [software_school.py](guide/software_school.py)、[labfilm.py](guide/labfilm.py)、[lesson_repair.py](guide/lesson_repair.py)、[lesson_import.py](guide/lesson_import.py) |
| 竖屏 V23 的切换和技术卡片 | [v23.py](promo/v23.py)、[portrait_fx.py](promo/portrait_fx.py)、[tech20.py](promo/tech20.py) |
| 横屏 V8 的相机、深度、卡片和结尾 | [camera.py](promo/camera.py)、[seaside_v8.py](promo/seaside_v8.py)、[placement_v8.py](promo/placement_v8.py) |
| Spell 的中英文剪辑和英文替换镜头 | [export.py](spell/export.py)、[V45-overlay.json](spell/V45-overlay.json) |

## 从干净检出开始

在本目录运行命令。制作环境用 64 位 CPython 3.12、[requirements.txt](requirements.txt) 列出的库、PATH 中的 FFmpeg 与 ffprobe。实测 FFmpeg 9.0.2 的 libx264、concat、noise 滤镜。不要启用 `-O`，有些帧数检查使用断言。下面以 Windows PowerShell 为例。工作目录要在所有 Git 工作树之外，每次新建独立目录。命令里的素材目录是示例。

```powershell
$run = Join-Path ([IO.Path]::GetTempPath()) ("mqs-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $run
py -3.12 -m venv "$run/env"
$python = "$run/env/Scripts/python.exe"
& $python -m pip install -r requirements.txt
& $python -X utf8 -B videokit.py check --out "$run/check"
& $python -X utf8 -B videokit.py preview --out "$run/mouse.mp4"
```

仅做检查时，依赖按本机现有环境提供也可以。`check` 不读取私有录屏、字体或配乐。`preview` 另需 FFmpeg。`check/v2/focus/deliver/分集字幕` 含 16 份 SRT，`check/v2/focus/timeline.json` 应与 [guide-checks.json](guide-checks.json) 一致。检查覆盖 361,315 帧的时间线、351 个章节、780 条字幕和鼠标按键与滚轮的独立运动。时间线通过只表示时序与字幕吻合。检查完整构图还需要下一节的实拍输入。

## 本版的改动和复查位置

- [动作曲线](guide/choreography.py)为纸面、标记、文字、鼠标与演示取景分别计算进场和收尾。录屏的时长、点击顺序与音频时间线不随动效改变。短转场直接移动分界，避免两帧文字叠在一起。
- [重点提醒](guide/care.py)把 60 处需要停下来的操作与 45 处需要先核对的操作同时带入画面、字幕、文字版与离线播放器。播放前可以打开「先保留旧游戏和日志」。改稿后检查语句能否唯一匹配，删掉或挪错片段会导致测试失败。
- 第 07 集的 QQ、Discord 示意由 [conversations.py](guide/conversations.py) 绘制。放大区和手机用同一帧，跨区域切换时分别裁出旧目标和新目标。改动后用下方带素材的测试逐帧核对群名、输入框、粘贴菜单和回复的位置，共 5,580 帧。示例中的昵称和数字均为虚构。
- 第 09 集自选优化约从 03:12 开始。源图上下边缘保留了重叠的文字。当前取景只显示可读区域。修改缩放后运行 [test_motion.py](guide/test_motion.py)，核对两段共 1,864 帧里要讲的控件是否仍在画面内。
- 01A 在 03:16 左右开始介绍逐个卸载。实拍记录了浏览器向导的选择页。之后的资料保留、重启与复查是操作指引，另有干净系统的对照。约 10:45 的开机建议来自同一台隔离教学机的另一段实拍。后续补拍时应单独记录是否完成移除，保留当时的操作范围。
- [离线练习](guide/practice.py)用 7 个真实画面做 8 道选择题。素材来自同一份视觉清单。每个答案的区域使用裁切后、缩放前的像素坐标。回看按字幕定位。题目中的点击只改变本网页，不触发系统操作。新素材请重新核对每处范围、隐私和传播权。
- `check` 还会核对每集的章节标题与起始帧摘要、58 处搜索和急救链接以及练习题的答案区域。无素材检查生成的网页仅用于核对结构，缺少图像和影片。此前的发布版可从 Git 历史复查。

## 准备私有素材

[教程清单](guide-inputs.json) 有 414 个视觉输入，[宣传片清单](promo-inputs.json) 有 42 个，含海滨的相机表与深度帧。每项记录相对路径、字节数和 SHA-256。选择以下一种方式准备，每种方式都在复制前及复制后核对内容。遇到缺件或错件会报出对应键名。

- 素材已按清单归档时，指定 `--media`，让程序相对于该目录寻找清单中的路径。教程清单从 `v2/focus/` 起算。
- 原件分散时，改用 `--map` 指向本机私有 JSON 文件。对象的键要恰好覆盖清单的全部 `path`，值为本地路径，可相对于 JSON 所在目录。不要提交这份文件。例子只演示一项 `{"art/logo.mov":"./licensed/logo.mov"}`。
- 要用自己的画面时，在个人工作副本里更新对应镜头、尺寸、帧数、素材摘要并检查使用权。切勿把换片后的结果当作旧版本的逐帧复现。

```powershell
$env:MQ_FONTS = Read-Host "已授权的 HarmonyOS Sans SC 字体所在目录"
$visuals = Read-Host "教程视觉素材根目录"
$filmMap = Read-Host "宣传片本地映射 JSON 的完整路径"
& $python -X utf8 -B videokit.py prepare --project guide --media "$visuals" --out "$run/guide"
& $python -X utf8 -B videokit.py prepare --project promo --map "$filmMap" --out "$run/promo"
```

画面使用 `HarmonyOS_Sans_SC_Regular.ttf`、`HarmonyOS_Sans_SC_Medium.ttf` 与 `HarmonyOS_Sans_SC_Bold.ttf`。请自行准备有权使用的字体。下列命令仅在已准备的独立工作副本里执行，部分渲染器会写入固定名称的中间文件。

## 教程的画面与声音

```powershell
Push-Location "$run/guide/v2/focus"
& $python -X utf8 -B quiet.py test_motion.py --screens
& $python -X utf8 -B quiet.py test_episodes.py
& $python -X utf8 -B quiet.py render.py open
& $python -X utf8 -B quiet.py series_edit.py 0
& $python -X utf8 -B quiet.py silent.py 00
Pop-Location
```

`test_episodes.py` 分散抽检镜头。第 00 集有独立的 960 帧片头，合成后为 4,428 帧。无声版输出到 `deliver/分集`。其余集不需要先渲染片头。`series_edit.py` 用整数编号 1 至 13、14、15，`silent.py` 用公开集号 01 至 13、01A、02B。例子中 14 对应 01A，15 对应 02B。`silent.py` 校验每一帧的显示时间、章节与音轨数。

使用原有声音剪辑时，先核对 [素材边界](PROVENANCE.md)。准备好本机授权文件并设置 `MQ_AUDIO`，在同一工作目录按顺序运行 `quiet.py join_cues.py`、`quiet.py musiccut.py 0`、`quiet.py package_film.py 0`。把 0 换为其他整数可制作对应集。更换录音后要重新分析、选段和检查响度。离线播放器由 [player_bundle.py](guide/player_bundle.py) 生成，[player_qa.py](guide/player_qa.py) 需要另备本地 Chromium 和 Playwright。打包前逐项确认素材的传播权限。

### 目录和练习的标准字标

本地交付用[宣传片素材清单](promo-inputs.json)里的 `art/logo.mov`。这是 Spell 和 Never Say Goodbye 共用的 3 秒透明字标。团队请在生成目录前设置一次路径。下方示例在当前 PowerShell 窗口内生效。

```powershell
$env:MQ_LOGO_MOV = (Resolve-Path -LiteralPath (Read-Host "已授权的 Motiquies-Logo-Alpha.mov 文件")).ProviderPath
```

[字标生成工具](guide/wordmark.py) 核对文件长度和 SHA-256，保留原有渐变、透明通道和 180 帧时序，裁去透明边缘。目录与 01A 练习共用 `画面索引/Motiquies-motion.png` 和 `画面索引/Motiquies.png`。动画播放一次，启用减少动态效果时直接显示原片 2.5 秒处的完整字标。交付时请保留这两个文件。只改目录无需重新渲染 16 集，在已有工作目录重做 `player_bundle.py index`，无声版追加 `--silent`。

未设置字标路径时，源码预览只显示项目名称。已配置但内容不匹配时停止生成，避免错用其他图形。字标原片和导出图片均留在素材库与本地交付目录中。

### 整套无声版和练习

在全新的素材副本中执行。若已经按上节跑完第 00 集，从循环里的第 01 集继续，不要覆盖已核对的母版。Windows 可用带 H.264 播放能力的本机 Edge。其他系统将 `MQ_QA_BROWSER` 指向可用的 Chromium 程序。浏览器检查使用本地文件。

```powershell
Push-Location "$run/guide/v2/focus"
function Invoke-GuideScript {
    & $python -X utf8 -B quiet.py @args
    if ($LASTEXITCODE -ne 0) { throw "Guide command failed ($LASTEXITCODE)" }
}
try {
    Invoke-GuideScript render.py open
    $keys = @('00','01','02','03','04','05','06','07','08','09','10','11','12','13','01A','02B')
    foreach ($i in 0..15) {
        Invoke-GuideScript series_edit.py $i
        Invoke-GuideScript silent.py $keys[$i]
    }
    Invoke-GuideScript player_bundle.py shot index fresh --silent
    Invoke-GuideScript player_qa.py deliver all
    Invoke-GuideScript practice_qa.py deliver
} finally {
    Pop-Location
}
```

生成的入口在 `deliver/Start.html`。要交付给亲友或团队，先核实每份素材许可，再将完整的 `deliver` 目录一起打包。保留了配乐的本地制作副本用 `player_bundle.py shot index fresh`，避免两套播放器混用。配乐与无声版本请使用独立工作目录。

## 两部宣传片

```powershell
Push-Location "$run/promo"
& $python -X utf8 -B camera.py --verify take
& $python -X utf8 -B v23.py
& $python -X utf8 -B check_v23.py
& $python -X utf8 -B seaside_v8.py
& $python -X utf8 -B check_seaside_v8.py
Pop-Location
```

V23 为 1080×1920、4,152 帧，海滨 V8 为 1920×1080、1,080 帧，均为 60 fps 无声画面。脚本也接受 `preview` 输出抽帧图。海滨以 4.317 格/秒沿曲线行走，`camera.py --csv 路径` 可单独导出镜头参数。`take/summer60.zbuf` 是逐帧 960×540、小端无符号 16 位深度数据。没有游戏素材时，仍可运行 `promo/test_edit.py` 检查遮挡逻辑、时间点和轨迹。

## Spell 的已有镜头

在源码的本目录执行。原有渲染片段必须匹配 [原片段清单](spell/render-inputs.json)。V45 英文版另需 8 个已核对长度的替换片段。

```powershell
$clips = Read-Host "Spell V44 片段目录"
$edit = Read-Host "Spell V45 英文片段目录"
& $python -B spell/export.py ZH --clips "$clips" --output "$run/V44-ZH.mp4"
& $python -B spell/export.py EN --clips "$clips" --output "$run/V44-EN.mp4"
& $python -B spell/export.py EN --clips "$clips" --v45-overlay "$edit" --output "$run/V45-EN.mp4"
```

三个版本各 68 章、14,200 帧。默认只导出画面，`--reencode` 可重新编码，`--audio` 可选用有权使用并已对齐的声音。这里公开的是基于已渲染镜头的剪辑和封装。修改镜头内部的录屏或游戏场景还需要相应原项目和素材。

## 提交前

视频依赖使用上面验证过的 Python 3.12。从仓库根目录运行 `py -3.12 -B -m unittest discover -s tests -p test_video_studio.py` 可单独检查视频代码。全仓测试使用与 CI 一致的 Python 3.14，运行 `py -3.14 -B -m unittest discover -s tests`。Windows 下 Python 3.12 的 Gzip 标头会使另一个组件的游戏配置摘要不同，请保留原来的文件锁。请保留每段素材的授权记录，检查画面中的姓名、验证码、聊天和本地路径。只提交审阅后的源码与文本清单，经人工核对后更新发布清单。变更时间线时，请比对字幕与章节差异，重新抽检转场后再认可新基线。

**English.** Source only. Run `videokit.py check` without private inputs or `preview --out <external.mp4>` for a silent mouse animation. `prepare` validates and copies separately licensed inputs into a new folder outside Git. See [rights and reproducibility](PROVENANCE.md) before sharing renders.

## 按人群分册的跟做版

在单独的素材工作区按前述 prepare 命令准备同一批经校验的输入。跟做版沿用旧版的单镜头录屏，目录和分册另行组织。请在新建的 v2/focus 目录中执行，避免覆盖旧分集。00 的开场沿用团队核对的动态字标，后面的导航在原有电脑和手机所在的位置展开。

```powershell
& $python -X utf8 -B quiet.py test_trails.py
& $python -X utf8 -B quiet.py render.py open
& $python -X utf8 -B quiet.py trail_story.py 00
& $python -X utf8 -B quiet.py trail_story.py 01 02 03 04 06 07 08 09
& $python -X utf8 -B quiet.py trail_story.py 10 10A 10B 10C
& $python -X utf8 -B quiet.py trail_story.py 11 11A 11B 12 12A 12B 12C 13 13A 01A 02B
```

- 电脑新手可先练习 01，再用 02 的 Windows 便携包。已有 PCL2 或 HMCL 分别查 03、04。安卓新手从 06 开始。两条路线都在 07 会合，再按需看 08 和 09。
- 老玩家先看 10。10A 排查回退，10B 从旧实例导入资料，10C 对照确认后清理副本。
- 遇到拦截、文件校验和防火墙分别看 11、11A、11B。下载整包失败看 12，启动器补齐依赖失败看 12A。12B 对应安卓启动退出，12C 对应连接与登录。13 收集反馈，13A 只讲性能记录。
- 01A 和 02B 独立于正常安装路线。清理附加软件和保留现有环境安装的用途不同。只发布确有操作证据的内容。公开代码不含软件安装程序、原始录屏、私人对话、成曲或音效素材。
- 修改分集时从 guide/trail_plan.py 的 ROUTES 开始。test_trails.py 检查 24 个分集的时长、章节界限、跳转和关键措辞。画面由 trail_story.py 和 trail_map.py 处理，基础镜头时钟保持不变。输出为含章节的无声 MP4 及独立中文字幕，配乐留在有使用权限的本地工作区。

[按人群分册、制作配乐署名、生成离线目录与检查字幕](TRAILS.md)

为成片添加曲名和艺人时，用 [trail_credits.py](guide/trail_credits.py) 读取库外的时间表。每首曲子的标注位置都可以单独调整。离线目录中的「本集配乐」和搜索结果共用同一张表。交付前可用 [check_trail_playback.py](guide/check_trail_playback.py) 在本地浏览器里复查跳转。
