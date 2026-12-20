# 制作出处与使用范围

## 两版影片与一支新练习

《夜行郵便日誌》是原创动画短片的公开教学剪辑。它沿用本次设计的信件、空车、钟表、玻璃、光环以及 60 帧时间表。手绘质感的角色和布景原画使用 OpenAI 图像生成工具制作。三维模型与机位由 Blender 脚本构建，笔画、遮挡、角点跟随、景深、印刷质感和总合成在 After Effects 完成。工程含可编辑的三维场景、合成源代码、独立音画素材及重建脚本。AI 原画以分镜图和透明画层交付，没有逐笔作画历史。

最初的剪辑研究来自コウノトリさん的 [ぱられループ](https://www.nicovideo.jp/watch/sm25168372) 和 [Jeku、aori 的版本](https://music.163.com/song?id=461124817)，亦可见 [Bandcamp 曲目页](https://ayerja.bandcamp.com/track/aori-jeku-remix)。听众关于“谁来照顾神明”的讨论启发了信件回到自己手里的情节。

公开版另写了日文演出文字和器乐曲。声音由 [study_score.py](../projects/postmark/Source/study_score.py) 从振荡器、噪声和包络合成。它依照画面的关键帧重新配乐。若从新曲做起，请从新录音获得节拍、起音和演出动机。旧时间表里的铜钉、打击和图像触发属于这部影片。

《潮差》使用另一份 [合成器和时间表](../skills/direct-music-video/scripts/example.py)。它从停顿与变速出发，研究折射、遮挡、摄影机和 AE 跟踪。两个项目可以独立使用。

## 参考作品怎样影响了工作方法

| 作品 | 依据 | 在这里尝试的做法 |
| --- | --- | --- |
| Cyaegha_Xu 的 [大地の閾を探して](https://www.bilibili.com/video/BV1Pk1Ez4Ez3/) | [项目目录](https://github.com/novahanser/ai-motion-creation/tree/main/projects/looking-for-edge-of-ground) 与 [作者发布的工程](https://github.com/novahanser/ai-motion-creation/releases/tag/looking-for-edge-of-ground-20261127) | 先分解短段落中每一次换机位的目的，再决定何时停住。字的出现、主体的运动、摄影机的方向可以分别控制。 |
| TEnDayF十日浮羽的 [Unraveling Stasis](https://www.bilibili.com/video/BV17jyAzNEj5/#reply327405124752) | 作者公开说明中提到 Blender、After Effects 和 OpenGL | 让三维遮挡、灯光与二维演出共享坐标，在可回看的同帧画面里查穿帮。 |
| sadssxa 的 [Melodiniq](https://www.bilibili.com/video/BV1P1yAzLEij/#reply326821157840) | 作者公开说明与画面预览 | 把声音变成具体的机械事件，音筒、簧片和画面脉冲读取同一组时间。 |

第一部还参考了作者的 [AE 制作指南](https://github.com/novahanser/ai-motion-creation/blob/b6b5f15bc60adc649ae16e0fca4c07f3034c62ee/skills/ae-motion-craft/SKILL.md) 和 [节奏型 PV 指南](https://github.com/novahanser/ai-motion-creation/blob/b6b5f15bc60adc649ae16e0fca4c07f3034c62ee/skills/direct-rhythm-pv/SKILL.md)。可读取的发布工程包含预演素材和作者选择过的工作路径。三支视频都没有取得供逐帧研究的完整连续音视频。第二、第三部的判断限于作者信息与可见预览，未确认它们有公开的完整源码。上述链接指向原作者，本文档没有给作品排高下。

## 字体、代码和素材

- 日文字形的基础来自 [Shippori Mincho](https://github.com/fontdasu/ShipporiMincho)。字体及 [OFL](../projects/postmark/Fonts/OFL.txt) 随工程提供。中文技术说明使用 Noto Sans SC 的转曲数据，保留其 [OFL 说明](../projects/postmark/Fonts/Noto-Sans-SC-OFL.txt)。字体文件按各自的许可使用。
- 仓库以学习和创作复用为目的。可以按本项目的做法分析自己的歌、安排镜头、做试片、复盘，并从脚本研究各步如何连接。引用本工程时请注明项目地址，引用上游作品时请保留其作者与出处。
- 原曲录音、原歌词、参考作品素材、商用软件、插件、账号、密钥与电脑配置均不在分发范围。第三方素材、字体和软件仍受各自的许可约束。发布自己的作品前，请确认歌曲、人物和画面可用于目标平台。
- 发行包里的 JSX 在本机生成工程，资源从脚本所在目录查找。原生 AEP 可带有绝对用户路径，分发采用可读脚本与相对路径。原生 .blend 场景做了打包和移机检查。使用新下载的脚本前先读源码，保留自己的本地改动。

[返回首页](../README.md)
