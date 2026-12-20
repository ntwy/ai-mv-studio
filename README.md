# AI MV Studio

[English](README.en.md)　　[拿一首新歌开工](#换成自己的录音)　　[拆开一个镜头](projects/postmark/FOOTFALL.md)　　[下载工程](https://github.com/ntwy/ai-mv-studio/releases/tag/v1.0.0)

![夜行郵便日誌，车窗的碎光映进她的眼睛](docs/stills/night-mail.jpg)

一封写给神明的信，退回来时，落款是自己的名字。

这里有一部四分多钟的动画 MV、一支十二秒的光学短片，以及两次制作之间可以带走的工具。你可以从影片里的任意一帧查回摄影机、原画、脚本和合成，也可以直接给 AI 一首新歌，从听辨和分镜开始。

影片有快速剪辑和亮度突变。对闪光敏感时，建议从静帧和分镜表开始。

## 选一个入口

[发行页](https://github.com/ntwy/ai-mv-studio/releases/tag/v1.0.0) 的 Assets 列出当前可下载的文件。标有 Pre-release 时，工程与影片仍在分批上传，可先使用第一包和导演技能。

| 想做什么 | 从这里开始 |
| --- | --- |
| 先看影片 | [《夜行郵便日誌》教学版](https://github.com/ntwy/ai-mv-studio/releases/download/v1.0.0/Night-Mail.mp4) · [59 秒制作拆解](https://github.com/ntwy/ai-mv-studio/releases/download/v1.0.0/Underprint.mp4) |
| 边看边查源文件 | [互动放映包](https://github.com/ntwy/ai-mv-studio/releases/download/v1.0.0/Postmark-Screening.zip) · 打开 Screening.html，按 V 对照三维线框，按 I 写下反馈，导出这一帧的源文件位置给 AI |
| 把制作方法交给 AI | 让它读 [AGENTS.md](AGENTS.md) 和 [导演技能](skills/direct-music-video/SKILL.md)，或取 [独立技能包](https://github.com/ntwy/ai-mv-studio/releases/download/v1.0.0/direct-music-video.zip) |
| 打开一段能改的 AE 和 Blender 工程 | [只下第一包，174 MB](https://github.com/ntwy/ai-mv-studio/releases/download/v1.0.0/Postmark-01-Footfall.zip) · [五帧练习](projects/postmark/FOOTFALL.md) |
| 学完整 MV | [17 章与 22 个场景](projects/postmark/README.md) · [按需下载工具](projects/postmark/restore.py) |
| 试另一种音乐和画面 | [《潮差》光学短片](projects/tidal-study/README.md) · [练习工程](https://github.com/ntwy/ai-mv-studio/releases/download/v1.0.0/Tidal-Study.zip) |

## 四秒里做三个决定

| ![脚跟落在水面上](docs/stills/heel.jpg) | ![少女背向镜头走进空车厢](docs/stills/back.jpg) | ![焦点移到投信口](docs/stills/slot.jpg) |
| --- | --- | --- |
| **f1009 · 落脚** | **f1117 · 背影** | **f1199 · 收信人** |
| 先让鞋跟碰到水面。 | 相机抬起，头发还跟着上一步。 | 焦点离开少女，落到车门上的信箱。 |

这是同一个 Blender 镜头的三个时刻。切掉中间的起身，观众仍然看得见信箱，却很难感觉到少女鼓起勇气走过去花了多久。在 [镜头代码](projects/postmark/Source/night_walk.py) 里改焦点，在 [AE 演出](projects/postmark/Source/ae_posting.jsxinc) 里改字和反光。把两次修改分开看。

```sh
python projects/postmark/pmshot.py 00:18:37
python projects/postmark/pmshot.py 1117 5167 12448 15106 --json
```

上面两条命令只需 Python 3.10 以上。索引区分全片帧、本章帧、场景帧和视频文件里的帧号。给 AI 一个具体的反馈，例如「第 18 秒的背影显得太宽」，它就能先找到实际镜头和源文件。

## 换成自己的录音

需要 Python 3.10 以上、NumPy、FFmpeg 和 ffprobe。重建长片字形与配乐另需 fontTools 和 SciPy。所有命令从仓库根目录运行。示例中的工作目录与仓库分开，每首歌用新目录。

```sh
python -m pip install -r requirements.txt
python studio.py new ../my-cut --audio "/path/to/song.wav" --fps 60
python studio.py board ../my-cut
```

双击 `../my-cut/Board.html`，边听边拖波形。抓到一个画面必须发生变化的声音，按 M 标重音，按 S 分镜，按 L 循环。写入动作、进出画落点和音乐依据。导出修改，先看一遍，再写回剪辑表。

![本地分镜台，波形、当前镜和视线交接](docs/stills/board.jpg)

```sh
python studio.py apply ../my-cut /path/to/Board.edit.json
python studio.py check ../my-cut
python studio.py build ../my-cut --name Edit01
```

在 AE 2025 的独立空白项目运行生成的 `Edit01.jsx`。空镜头先用文字试听。画面就绪后把素材的相对路径和源帧偏移填进 `shots.csv`，使用 `build --require-plates` 另建一版。剪辑表保存版本历史。实际造型、建模、表演、合成和剪辑决策需要为这首歌制作。

手边没有录音时，把第一条创作命令换成 `python studio.py demo ../my-cut`，会合成有一次空拍和一次速度变化的练习曲。 [完整的 Blender → AE → 音画检查流程](projects/tidal-study/README.md) 有四个镜头。

## 让下一首歌用上这一次的经验

把下面的委托改成自己能听见的细节，和录音路径一起交给 AI。

> 读完仓库中的导演技能，先听这版录音。找出三个你会跟着音乐改变画面的瞬间，并指出有一处你会故意等一等。为这首歌另定主角、视觉规则和结尾。从旧工程调出两条可能有用的经验，指出它们在这首歌上可能错在哪里。先交付最难衔接的前后两镜，再按反馈扩到全片。保留能重新打开的分层工程、用过的工具和实际渲染记录。

```sh
python studio.py recall projects/postmark projects/tidal-study --tags contact,delay,occlusion
python studio.py review ../my-cut ../my-cut/Film.mp4
python -m unittest discover -s tests -v
```

每个案例的 `lessons.jsonl` 里有问题帧、改动、观察方法和反例。用 [复盘手册](docs/review-journal.md) 添加新证据。这个过程依赖读写项目记录，不会在后台训练模型。

## 文件与出处

Git 存代码、资料表和少量预览。分层工程脚本、合成配乐、绘画、模型、可改动的三维底片与示例影片在 [Releases](https://github.com/ntwy/ai-mv-studio/releases/tag/v1.0.0)。先用上面的 174 MB 练习即可。完整轻量版约 1.98 GB，未压成教学代理的底片可单独取用。

公开版配乐和日文演出文本为这个练习另写。原曲录音、参考作者的工程以及软件安装包不包含在内。详见 [制作出处与使用范围](docs/provenance.md)。
