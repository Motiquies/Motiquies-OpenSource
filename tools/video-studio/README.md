# Motiquies 视频工作室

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

## 准备私有素材

[教程清单](guide-inputs.json) 有 413 个视觉输入，[宣传片清单](promo-inputs.json) 有 42 个，含海滨的相机表与深度帧。每项记录相对路径、字节数和 SHA-256。选择以下一种方式准备，每种方式都在复制前及复制后核对内容。遇到缺件或错件会报出对应键名。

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
& $python -X utf8 -B quiet.py test_episodes.py
& $python -X utf8 -B quiet.py render.py open
& $python -X utf8 -B quiet.py series_edit.py 0
& $python -X utf8 -B quiet.py silent.py 00
Pop-Location
```

`test_episodes.py` 分散抽检镜头。第 00 集有独立的 960 帧片头，合成后为 4,428 帧。无声版输出到 `deliver/分集`。其余集不需要先渲染片头。`series_edit.py` 用整数编号 1 至 13、14、15，`silent.py` 用公开集号 01 至 13、01A、02B。例子中 14 对应 01A，15 对应 02B。`silent.py` 校验每一帧的显示时间、章节与音轨数。

使用原有声音剪辑时，先核对 [素材边界](PROVENANCE.md)。准备好本机授权文件并设置 `MQ_AUDIO`，在同一工作目录按顺序运行 `quiet.py join_cues.py`、`quiet.py musiccut.py 0`、`quiet.py package_film.py 0`。把 0 换为其他整数可制作对应集。更换录音后要重新分析、选段和检查响度。离线播放器由 [player_bundle.py](guide/player_bundle.py) 生成，[player_qa.py](guide/player_qa.py) 需要另备本地 Chromium 和 Playwright。打包前逐项确认素材的传播权限。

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

从仓库根目录运行 `python -B -m unittest discover -s tests`。仅变更视频时可加 `-p test_video_studio.py`。请保留每段素材的授权记录，检查画面中的姓名、验证码、聊天和本地路径。只提交审阅后的源码与文本清单，经人工核对后更新发布清单。变更时间线时，请比对字幕与章节差异，重新抽检转场后再认可新基线。

**English.** Source only. Run `videokit.py check` without private inputs or `preview --out <external.mp4>` for a silent mouse animation. `prepare` validates and copies separately licensed inputs into a new folder outside Git. See [rights and reproducibility](PROVENANCE.md) before sharing renders.
