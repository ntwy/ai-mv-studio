---
name: direct-music-video
description: 为给定歌曲制作或改进原创 MV、音乐驱动画面和歌词 PV。适用于从录音分析、视觉叙事和角色连续性，到 Blender 三维机位、After Effects 合成、带音试片和成片核验的跨软件工作。也可复盘具体时间点的失真、动作和节奏问题。
---

# 音乐影像导演

先确认用户要的是研究、分镜、样片、成片还是可移交的工程。曲风、角色、软件、交付平台和限制沿用本次要求。下面的 Python 工具在本技能目录内运行，也可把路径换成绝对路径。需要 Python 3.10+、NumPy、FFmpeg 和 ffprobe。渲染器按选定路线准备。

## 从声音开始

1. 听指定版本。先找三个必须靠音乐才能解释的时刻，例如一次屏息、半拍延迟、一个几乎听不见的尾音。记下绝对时间、听见的声音和画面发生的改变。有本地文件先核对版本和长度。若解码失败，报告具体编码与失败点，保留原文件。
2. 用 `python scripts/mv.py new ../cut --audio "/path/to/recording" --fps 60` 建独立工作副本。帧率按交付要求选择。读 `score.json`、`events.csv` 和 `shots.csv`。这些是听辨起点。若速度有歧义，回听两倍、半倍和实际重音。处理无鼓、变速、弱起或外来 LRC 时读 [声音与帧号](references/music.md)。
3. 用两句话定义主角的愿望和不可逆的代价。选一个能在全片发生变化的物件。为新歌重新决定构图、媒介、角色数、色彩和运动语法。让每次技术展示改变观众对物件或人物的理解。研究参考时区分作者自述、工程实证和推断。借方法，另做画面。

## 用已经做过的片子帮助判断

先听新歌再查经验。运行 `python scripts/mv.py recall --tags 背影,接触,转场 --limit 3` 可以查随技能带走的两个案例。换成这次真正出现的问题，例如 `delay,acting` 或 `tempo,rest`。输出中的源码路径相对于 [项目仓库](https://github.com/ntwy/ai-mv-studio)，独立技能包在本地即可读完所有复盘。若指定 `recall ../older-cut ../second-cut --tags 转场`，则只查这两个旧项目。用证据和反例选择一条可以尝试的改动。

## 先验证最危险的镜头

- 对每段依次写入画动作、视线落点、出画动作和声音依据。保留停顿。密度极高的段落之后，试一次完全不切。填 `shots.csv`，把用户批准的角色约束写进 `brief.md`。
- 找到最容易失败的一处交接。在两侧各留一小段音乐，先按正常速度放，再逐帧看。缺失参考或软件时先完成可验证的部分，说明哪些仍未实跑。需要判断画风、人物变形、2D/3D 转换时读 [原画、造型与表演](references/continuity.md)。
- 打开 [空间与合成](references/production.md) 选择实拍、分层绘画、实景三维或字形动画。三维动作需要完整的前后遮挡、接触与摄影机。给合成留出景深、遮罩、跟踪点和字的独立控制。动机明确的运动优先于均匀缩放。
- 需要用户一起听着改镜头时，用 `python scripts/mv.py board ../cut` 制作离线波形分镜台。拿到导出的修改，先读内容，再用 `python scripts/mv.py apply ../cut Board.edit.json` 写入。若已有试片，分镜台可带 `--movie ../cut/Review/cut.mp4`。完整用法见 [剪辑表与分镜台](references/production.md)。
- 在交付前核实被要求的软件实际执行过什么。项目生成脚本、保存的原生工程、渲染结果是三种不同的证据。

## 换曲、核对、复盘

`python scripts/mv.py demo ../example` 可在没有歌曲时生成原创测试录音和独立练习。做新歌时，围绕其录音和诉求改写镜头，这个例子只演示时间与工程接口。

- `python scripts/mv.py check ../cut` 查场次覆盖、入出点、镜头标识和媒体引用。用 `python scripts/mv.py build ../cut` 生成本地 AE 分镜工程脚本。拿到同帧率的恒定帧率画面后，可用 `python scripts/mv.py mux ../cut picture.mp4 first.mp4` 无损保留画面、换入本次工作音轨和章节。最终交付另用 `python scripts/mv.py review ../cut path/to/movie.mp4` 核对解码、亮度、音轨和时间。判断质量时读 [交付与复盘](references/review.md)。
- 用户提出问题时，记录原帧号和可见现象，留存旧版本。下一版只改变准备验证的变量，比较结果。把证据写入项目的 `lessons.jsonl`，给出适用条件和反例。开下一首歌时按症状读取上一项目的记录。用户的审美偏好只在其适用的任务里延续。
- 如需本片完整案例，查询仓库 `projects/postmark`。不依赖案例也能完成以上流程。公开示例与本地音乐分开保存，保留所用素材的出处和分发范围。
