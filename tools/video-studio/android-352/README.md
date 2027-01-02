# 第 08、13 集的安卓实拍

这里接在[分集路线](../ATLAS.md)和[语音实拍](../atlas/voice352.py)之后。保留原始集号，共 27 集。每秒 60 帧，共 484,524 帧、454 个章节、1,052 条字幕。[分集数据](timing.json)可脱离原始素材核对。片内点击和拖动来自实际的演示录像，指示框跟随同一个取景变换。没有重新绘制文件管理器或游戏窗口。

| 修改内容 | 主文件 | 时间线 |
| --- | --- | --- |
| 复制已有按键布局、编辑按键、恢复 | [layout.py](layout.py) | 第 08 集从第 8,462 帧进入。替换原来 878 帧，先插入 77 秒。 |
| 添加 V、在游戏中打开语音菜单 | [mobilev.py](mobilev.py) | 续接 138 秒，保留原片后半段语音设置。 |
| 选中出错的实例、查看隐藏文件和日志 | [logfilm.py](logfilm.py) | 第 13 集从第 7,083 帧进入。替换原来 1,022 帧，先插入 76 秒。 |
| 从安卓系统文件选择器保存诊断副本 | [savecopy.py](savecopy.py) | 续接 126 秒。演示用的日志经过脱敏，原件留在游戏目录。 |
| 对齐字幕、章节、配乐和操作音效 | [stitch.py](stitch.py) | 按整数帧重算每个切入点，检查接缝、片长、字幕顺序和录音摘要。 |
| 本地审片目录和上传表 | [deliver.py](deliver.py) | 只替换 08、13，继承原来的其他 25 集。 |

## 无需录屏的检查

在仓库根目录运行 `python -B -X utf8 tests/test_candidate_352.py`。核对两集的帧数变化、其余 25 集的帧数和字幕数、分集目录与成片统计。该测试也覆盖同批客户端的构建记录，不下载软件、视频或音频。

## 在本地重做这两个插入片段

需要 CPython 3.12、[制作依赖](../requirements.txt)、FFmpeg、FFprobe 及获准使用的素材。先按 [ATLAS](../ATLAS.md) 在 Git 目录之外准备工作区和基础成片，再从本目录运行。保留断言。以下环境项均由制作者在本机设置，路径不提交到仓库。

| 变量 | 内容 |
| --- | --- |
| PYTHONPATH | 准备好的 v2/focus，含 pen、folio、render 及 atlas 模块。 |
| MQ_FONTS | 有权使用的 HarmonyOS Sans SC 字体目录。工作区还需要 footage 里的 coast-13 和 coast-53 原片。 |
| MQ_ANDROID_CAPTURE | 专用演示机录像与点击时间表。五对输入名称与 SHA-256 见各镜头文件。不得代入玩家原始日志或包含账号信息的录像。 |
| MQ_ANDROID_OUTPUT | 全新的、独立的库外工作目录。重跑同一项目时允许继续写入本工具创建的目录。 |
| MQ_BASE_REVIEW | 旧路线版目录，包含 Start.html、分集、分集字幕和练习。 |
| RET、MQ_VOICE_EDIT | 前者提供 card-film/13，后者提供语音版的 work/card-film/08 和 preview 字幕。两段都需要原有 assembly 及镜头缓存。 |
| MAP、MQ_EXTRA_MUSIC、MQ_ANDROID_CREDITS | 分别是原路线本地声音编排目录、两段新录音所在目录、私有署名 JSON 的路径。空白预览可以不提供后两项。 |

~~~powershell
foreach ($name in "logfilm","layout","savecopy","mobilev") {
    python -B -X utf8 "$name.py" proof
    if ($LASTEXITCODE) { throw "$name proof failed" }
}
~~~

用 proof 先在输出目录检查静帧，确认选框落在正确的按钮上。没有本地署名表时预览省略曲名。要重现含曲名的完整画面，先准备对应的本地资料。表按集号 08、13 区分，每项包含 title、artist、file 和 sha256，file 为单个文件名。文件和使用许可都不在仓库里。修改音乐时同步调整起点、速度、淡入淡出和字幕位置，再抽查衔接。详情见[素材边界](../PROVENANCE.md)。

~~~powershell
foreach ($name in "logfilm","layout","savecopy","mobilev") {
    $env:MQ_ENCODE_THREADS = if ($name -eq "logfilm") { "2" } else { "3" }
    python -B -X utf8 "$name.py" encode
    if ($LASTEXITCODE) { throw "$name encode failed" }
}
python -B -X utf8 stitch.py 08
python -B -X utf8 stitch.py 13
python -B -X utf8 deliver.py
python -B -X utf8 deliver.py --decode
~~~

输出 review 含两集和两个独立片段。delivery 汇总整套审片文件。默认复制成片，只有同一卷且明确设置 MQ_HARDLINK=1 时才对视频使用硬链接，修改前务必另存副本。完整解码结果在 proof/decode.json。只上传确认可分发的成片。模板、实拍、字体、游戏素材、本地映射和声音应分别保管。
