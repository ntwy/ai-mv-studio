# 先动一根头发，再动镜头

**《夜行郵便日誌》第二章练习**　　60 fps · 0 起算 · 一镜到底的前 242 帧

从脚跟碰到积水，到投信口清楚起来，镜头只用四秒。它要让观众第一次看懂她下了决心。先把这一段播完整，再试着把最后一次对焦提前十二帧。观察视线什么时候离开她的背，什么时候意识到那封信要投给谁。

## 打开第一包

解压 [Postmark-01-Footfall.zip](https://github.com/ntwy/ai-mv-studio/releases/download/v1.0.0/Postmark-01-Footfall.zip)，进入 `Postmark`。这一个包就能打开下面三个练习。其他章的代码也在其中，素材分包另取。有快速运动、强对比和亮度突变，对闪光敏感时请先逐帧看。

1. 在 Blender 打开 `Scene/02_Footfall.blend`。用活动相机查看 f1009、1025、1117、1199。场景已保存镜头、服装、鞋、车厢和投信口。可关闭叠加显示检查轮廓。无需启用文件内脚本。测试环境为 Blender 5.3。
2. 在 After Effects 2025 打开一个全新空白项目。选择「文件 → 脚本 → 运行脚本文件」，选 `PMWalkQuick.jsx`。脚本相对自身查找素材，创建本章的 15 个合成、保存同名 AEP 并加入渲染队列。工程根目录需要可写，输出模块需有 H.264 模板。关掉已打开的旧工程再运行其他脚本。同名工程、错误文件或成片已存在时会停下。
3. 想看字形先另开空白项目，运行 `PMCoverStudy.jsx`。双击标题预合成，关闭一层描边、一次刻线，再看笔画先后怎样变。图形已转为路径，打开脚本不需要安装字体。这个项目使用独立合成的练习曲。

## 对齐三套帧号

`PMWalkQuick` 从正片 f958 开始，共 1,107 帧。开头的 底片 `Pass/90_02_Footfall.mp4` 是 242 帧，之后进入独立绘制的手部和信封。下表每一行都是同一个瞬间。右侧是要用眼睛回答的问题。

| 全片与 Blender | 本章与底片 | 看什么 |
| ---: | ---: | --- |
| 958 | 0 | 鞋、倒影与水面的位置能否读清 |
| 1009 | 51 | 鞋跟压到水面时，第一圈涟漪在哪里 |
| 1025 | 67 | 前掌承重时，脚跟有没有在地板上滑 |
| 1097 | 139 | 第二次落脚时，裙褶和后发是否还在跟随上一步 |
| 1117 | 159 | 轮廓最宽的地方来自袖、腰、头发，还是镜头透视 |
| 1199 | 241 | 对焦交给投信口后，下一镜手腕能不能接住视线 |

## 可以复做的三个实验

**先查鞋底。** 打开 [步态](Source/gait.py)、[角色结构](Source/passenger.py) 和 [镜头](Source/night_walk.py)。在接触段每隔两帧记录同一只鞋与同一条地板接缝的相对位置。锁住支撑脚的世界坐标，摆动脚才可以前移。检查膝部朝向，随后再看动作模糊。用屏幕坐标直接判断滑步会误把摄影机移动也算进去。

**再查背影。** 比较 [衣装](Source/tailoring.py) 和 [车厢](Source/vestibule.py)。只改一个袖口的外轮廓，保持镜头和腰线固定。依次看 f1097、1117、1199。袖口贴住腰时，两种深色会并成一块。收整轮廓时保留肩膀、胸腔与胯的厚度，最后检查斜侧面。不要把成片横向压窄。

**最后查合成。** 打开 [ae_posting.jsxinc](Source/ae_posting.jsxinc)，搜 `D.stride`。它接到的是按帧导出的投影点。把字和反光隐藏，等足底、倒影和水面接触看清，再逐层打开。若移动了三维摄影机，重新导出投影点并复查遮挡。旧点仍会停在旧镜头里。

## 从代码另做一版

在解压后的 Postmark 根目录运行。Blender 直接建一份副本和五张低采样试帧。另起的后台进程从空场景建模，不要在打开了其他作品的交互会话里执行建模脚本。

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python Source/night_walk.py -- --file HeelStudy.blend --name HeelStudy --frames 1009,1025,1097,1117,1199 --size 50 --samples 8 --device AUTO
python pmshot.py 00:18:37 17s 1199 --json
python Source/make_ae.py PMHeel r2_2 --quick
node Source/dryrun.cjs PMHeel.jsx
```

Python 3.10 以上，重建脚本另需 fontTools。Node 的检查只在本机模拟时间表与图层调用，最终请在 AE 里打开 `PMHeel.jsx`。脚本默认沿用包内的压缩底片。要让 AE 看见新的三维动作，还需渲全 242 帧、更新底片及其跟踪点。先另存版本，保留一份未改的包以供比较。

[全章索引](Review/Edit_Map.md) · [关键帧](Review/Director_Cues.csv) · [机位](Review/Camera_Map.csv) · [项目与其余分包](https://github.com/ntwy/ai-mv-studio/tree/main/projects/postmark)
