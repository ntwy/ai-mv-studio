# 夜行郵便日誌　／　POSTMARK

![夜行郵便日誌的标题画面](../../docs/stills/night-mail.jpg)

少女把信投给一位已经逃走的神明。列车穿过城市、发条和薄冰，她慢慢认出信封上的字迹。全片只有一个人。

[看教学版](https://github.com/ntwy/ai-mv-studio/releases/download/v1.0.0/Night-Mail.mp4)　·　[59 秒制作拆解](https://github.com/ntwy/ai-mv-studio/releases/download/v1.0.0/Underprint.mp4)　·　[逐章拆解](Review/Edit_Map.md)　·　[走路练习](FOOTFALL.md)　·　[十条复盘](lessons.jsonl)

**1920 × 1080　·　60 fps　·　17 章　·　15,546 帧**。快速运动、明暗反差和短促闪光较多。可先阅读 [95 个取景点](Review/Director_Cues.csv)。

## 先看一个动作

信先离开指尖。她等了五帧，手才追出去。要让这一点迟疑看得见，相机、近处的信、远处的邮箱、脸和手各自有任务。看 [第六章演出](Source/ae_gravity.jsxinc)、[信井场景](Source/archive.py) 和 [逐帧投影](Timing/Archive.json)。试着在副本里把手提前五帧。你看到的是主动放开，还是发现自己后悔了？

| 全片帧号 | 研究对象 | 打开源文件 |
| --- | --- | --- |
| 1009 / 1025 / 1117 | 鞋跟、前掌和背影 | [步态](Source/gait.py)、[衣装](Source/tailoring.py)、[跟拍](Source/night_walk.py)、[合成](Source/ae_posting.jsxinc) |
| 5166 / 5167 / 5172 | 纸与手先后离开 | [遮挡](Source/ae_projection.jsxinc)、[伸手](Source/ae_gravity.jsxinc) |
| 7465 / 8137 | 列车始终向前，轨道却把它带回原处 | [轨道](Source/ribbonrail.py)、[三叶结](Source/ae_knot.jsxinc) |
| 8403 / 8468 / 8544 | 同一组信封从羊转成狼 | [4,621 封信](Timing/Envelopes.csv)、[几何](Source/paperbeast.py)、[字和投影](Source/ae_menagerie.jsxinc) |
| 9181 / 9244 / 9597 | 从音筒的针孔进入另一片天空 | [铜钉表](Timing/BrassPins.json)、[机构](Source/scorebox.py)、[节拍](Source/ae_beat.jsxinc) |
| 10952 / 11092 / 11433 | 用四角跟随纸张，再让齿轮遮住地址 | [齿轮](Source/escapement.py)、[角点合成](Source/ae_clock.jsxinc) |
| 12447 / 12448 / 12524 | 玻璃碎成 305 片，窗外仍然没人 | [镜面](Source/mirror.py)、[倒影](Source/ae_glass.jsxinc) |
| 12803 / 13217 | 写下神明的名字，最后才落款 | [笔迹](Source/ae_nib.jsxinc)、[回信](Source/ae_reply.jsxinc) |
| 13692 / 14219 | 观众离开城市后才看清邮票的大小 | [飞行](Source/overflight.py)、[印刷](Source/ae_press.jsxinc) |
| 15105 / 15106 / 15138 | 光环散落，红灯留住 | [光环](Source/nimbus.py)、[尾镜](Source/ae_tail.jsxinc) |

在本目录执行 `python pmshot.py 00:18:37 86.12s 15106` 可查任意时刻，加 `--json` 给 AI 读取。纯数字指帧号，`00:18:37` 指 18 秒 37 帧。所有起点从 0 开始，出点是下一段的第一帧。机位字段给出该镜的变化范围，具体一帧的镜头参数请看 Blender 动画曲线。原画编号按整章列出。

## 选择分包

只想试一镜时，直接解压 [Postmark-01-Footfall.zip](https://github.com/ntwy/ai-mv-studio/releases/download/v1.0.0/Postmark-01-Footfall.zip) 并打开 `FOOTFALL.md`。其余场景可以随后装到同一目录。下载器使用 Python 3.10 以上的标准库，无需 Git LFS。保留 [restore.py](restore.py) 与 [release.json](release.json) 在同一目录。

```sh
python restore.py ../../../Postmark --set workshop --list
python restore.py ../../../Postmark --set workshop
python restore.py ../../../Postmark --set workshop --check
```

第一行查看文件和所需空间。第二行下载并逐项核对 SHA-256，已存在且相同的文件会跳过。最后一行只读本地文件。下载缓存放在目标目录旁的 `Postmark-Downloads`。已从 [发布页](https://github.com/ntwy/ai-mv-studio/releases/tag/v1.0.0) 取得文件时可加 `--offline --cache /path/to/files`。默认安装和缓存分别占空间，留下足够的渲染空间。

| --set | 从发布页手工解压时选哪些 | 打开方式 |
| --- | --- | --- |
| first | 01，约 174 MB | 第二章、封面、三维车厢、全部章节源代码和时间表 |
| film | 01 至 08 | 1080p 教学底片与全片 PMQuick |
| compare | 01 至 09 | 另含技术拆解和 8 条摄影机对照素材 |
| models | 01、02、03、10 | 所有 132 张制作原画、22 个 Blender 场景与源代码 |
| workshop | 01 至 10，约 1.98 GB | 上述全部，337 个文件 |
| master | 01、02、03、10、11，加 30 条原始底片 | PMStudy 与 PMInsideStudy，适合进一步合成 |
| all | 所有 11 包，加 30 条原始底片 | 两种编辑版本共约 12.95 GB，核对 371 个文件 |

手工操作时，把编号包都解到同一个父目录，合并它们的 `Postmark` 文件夹。单独发布的 MOV 和 MP4 底片放进 `Postmark/Pass`。影片和教学片成片无需放进 Pass。所有包互补，不需要二进制拼接。保留最初下载的工程，另复制到工作目录里编辑。

## 用 After Effects 打开

在有可用 H.264 输出模板的 AE 2025 中打开独立空白项目。执行「文件 → 脚本 → 运行脚本文件」，选择工程根目录的一个 JSX。脚本建立可编辑图层、预合成、关键帧和渲染队列，保存同名 AEP。渲染由使用者启动。每次换脚本前打开空项目，旧版有同名文件时另存一份，避免覆盖。

| 脚本 | 时长 | 从哪里改 |
| --- | ---: | --- |
| PMWalkQuick.jsx | 1,107 帧 | 从踩水到信封台阶。三维镜头占前 242 帧 |
| PMCoverStudy.jsx | 345 帧 | 标题印刷、描边和光晕。可从 f213 取静帧 |
| PMQuick.jsx | 15,546 帧 | 教学版全片，160 个合成，含 4 个透明度预合成 |
| PMInsideQuick.jsx | 3,545 帧 | 8 段技术拆解，最后一段直接调用章节合成 |
| PMStudy.jsx | 15,546 帧 | 高质量底片版本，156 个合成 |
| PMInsideStudy.jsx | 3,545 帧 | 使用高质量底片重建技术拆解 |

轻量版与高质量版使用相同的取景和帧号。轻量版用 `90_` 开头的视频。四组含透明度的底片把直通色和灰度遮罩分开，使用 AE 亮度遮罩还原。原始底片保留 ProRes 或控制通道的原始编码。替换画面时注意色彩空间和透明边缘。定稿建议使用高质量底片。两版不保证像素一致。

- 在全片工程运行 [PMFocus.jsx](PMFocus.jsx) 查章节和重点帧。
- 移机后如果素材丢失，在本项目副本运行 [PMRelink.jsx](PMRelink.jsx) 尝试找回文件。确认结果后另存。
- [Camera_Map.csv](Review/Camera_Map.csv) 有 131 段主机位，[Plate_Map.json](Review/Plate_Map.json) 记录底片偏移，[Scene_Index.json](Review/Scene_Index.json) 记录场景对象、机位与内置素材。主机位覆盖 9,472 帧，叠加辅助通道后是 14,110 个取样。其余时间可以直接从 AE 的演出脚本开始读。

## 从源码重建

以下命令在**解压后的 Postmark 根目录**运行。准备 Python、NumPy、SciPy、fontTools、FFmpeg 和 ffprobe。Node 只用于可选的结构检查。脚本名称使用 PM 开头的新名字。生成的 JSX 可以逐个独立运行。

```sh
python Source/make_ae.py PMEdit master --quick
python Source/make_ae.py PMSecond r2_2 --quick
python Source/make_exhibit.py PMReveal --quick
python Source/make_jacket.py PMPrint
node Source/dryrun.cjs PMEdit.jsx
```

把 `r2_2` 换为起止章，例如 `r6_7`。高质量版去掉 `--quick`。若只要比较现成脚本和当前代码，可执行 `python Source/make_ae.py PMQuick master --quick --check`。字形由 [outlines.py](Source/outlines.py) 读取字体后转为三次曲线。中文拆解说明使用 [GuideType.json](Timing/GuideType.json)。字体许可见 [Fonts](Fonts/)。

### 改一段摄影机

在工作副本里改 [night_walk.py](Source/night_walk.py)。小样使用 `--frames 1009,1025,1117,1199 --size 50 --samples 8`。选定动作后，下面的命令会重建整段底片，使用 16 位中间帧，需要较多时间和磁盘空间。

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python Source/night_walk.py -- --file NewStep.blend --name FirstStep --frames 958:1200 --size 150 --samples 128 --device AUTO
python Source/conform.py FirstStep 958 1200 full 02_NewStep.mov
```

原片从第 958 帧起算，1200 是出点。仅在这个工作副本的 [edit.py](Source/edit.py) 里把第二章底片名改为 `02_NewStep.mov`，运行 `python Source/make_ae.py PMNewStep r2_2`。原始分辨率版本不加 `--quick`。编译器读取 `Build/FirstStep/track.json` 并更新 `Timing/FirstStep.json`。需要所有 242 帧的点位，切勿把只有几个试帧的数据当作完整记录。

### 换回配乐、保留画面和章节

```sh
python Source/finish.py feature PMEdit.mp4 Night-Mail.mp4
python Source/finish.py exhibit PMReveal.mp4 Underprint.mp4
```

这两条命令在 AE 影片渲染完成后运行。直接复制视频流，从教学用 WAV 合成对应片段的声音和章节，生成 QC 记录。另做配乐时可以在独立目录执行 `python Source/study_score.py --output Study.wav --events Events.json`。这套脚本固定在 44.1 kHz 和 60 fps，每帧 735 个采样。为另一首歌开工时，请从 [通用导演工具](../../README.md) 重新分析其版本。

[出处与分发说明](../../docs/provenance.md) · [复盘方法](../../docs/review-journal.md)
