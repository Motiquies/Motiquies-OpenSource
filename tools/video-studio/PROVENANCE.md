# 素材边界与可复现范围

[路线版](ATLAS.md)在共用代码上更新 27 集与三个样片。输入表只用于核对授权方自行持有的视觉原件和指针修正数据。音乐、软件图标、游戏录屏、成片及字体均不随源码提供。

本目录的 [MIT 许可](LICENSE) 适用于 Motiquies 团队自行创作、有权授予许可的程序和编辑数据。第三方库、品牌、字体、曲目、游戏画面和参与者素材各有各自的权利边界。此处没有对这些内容授予使用、再分发或商用许可。素材指纹用于核对版本，不能代替授权。

| 部分 | 公开内容 | 由制作方在库外保管 |
| --- | --- | --- |
| 教程 | 分集脚本、教学文案、镜头与标注逻辑、示例聊天布局、剪辑和声音处理代码、离线播放器、交互练习模板、校验程序 | 电脑和手机操作录像、示例图、现场录制、实机截图、原始聊天与项目记录、目录与练习共用的标准字标原片及导出图 |
| Never Say Goodbye V23 | 文字卡片、圆弧遮罩、效果与画面切换时序 | 游戏实录、旧片片段、标志源片和独立音轨 |
| 海滨 V8 | 相机曲线、行走时序、深度判定、卡片定位和后期 | 录屏、相机原始记录、深度缓存、标志源片、独立音轨 |
| Spell V44/V45 | 章节、镜头顺序、片段指纹、片段替换、检查与封装代码 | 原始录制、已渲染片段、可编辑镜头工程、独立音轨和私有归档位置 |

## 提交与交付分离

1. 仓库里只维护 UTF-8 文本。不要放字体、地图、游戏客户端、私聊、令牌、二进制媒体或能直接取回原件的链接。电脑上的绝对路径保存在各自的本地映射里。
2. 获取原始素材时应核对来源、授权用途和隐私处理。处理器只读取明确传入的本地文件。教程里的官方网站链接用于读者查阅，制作过程不靠它们取回任何内容。
3. 离线练习的题干与区域坐标可用于重新制作。程序只在持有授权本地素材的工作副本中生成实拍图。输出的图片和带图网页包不能随制作代码提交。
4. 教程声音处理沿用已有的剪辑安排。`MQ_AUDIO` 的本地占位名为 `welcome.aac`、`paper.wav`、`keys.wav`、`sax.flac`、`arc.flac`、`light.flac`、`star.flac`、`forest.flac`、`snow.flac`、`space.flac`、`riz.mp3`。公开树不含录音、采样包、乐谱、旋律、参考视频或其转录。声音环节完全可跳过。
5. V23 和海滨代码输出无声母版。检查解码时间戳与原始帧比对是两个独立步骤。不同版本的字体、渲染库和编码器可能改变像素或码流。以本机原素材做过的比对范围见下表。

| 核对项目 | 在相同素材和渲染环境中的结果 |
| --- | --- |
| V23 画面生成 | 编码前 4,152 帧逐帧 RGB SHA-256 全部一致 |
| 海滨 V8 画面生成 | 编码前 1,080 帧逐帧 RGB SHA-256 全部一致，1,080 组相机和人物位姿匹配 |
| 教程 | 16 集 SRT 校验一致，253 个镜头抽检 596 帧，00 集无声导出核对 4,428 个显示时间戳和 7 个章节 |
| Spell | 核对三条剪辑时间线、章节边界和替换片段长度。未在此处重建底层录制 |

**English.** The MIT license covers the team's licensable code and editorial data in this directory. Third-party works, trademarks, recorded footage, game assets, software, fonts and music are excluded. Fingerprints identify project inputs and convey no permissions. Bring local inputs you have permission to use. Review privacy and distribution rights separately before releasing any video.
