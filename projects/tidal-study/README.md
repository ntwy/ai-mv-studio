# 潮差　／　Tidal Study

![机械光圈和海上的日轮](../../docs/stills/tide.jpg)

一枚黄铜透镜想把日出留下。光圈关上，音乐漏了一拍。下一拍回来得更慢，海面却多了十二个太阳。

[下载练习工程](https://github.com/ntwy/ai-mv-studio/releases/download/v1.0.0/Tidal-Study.zip)　·　[合成器](../../skills/direct-music-video/scripts/example.py)　·　[镜头与机械结构](tide.py)　·　[AE 轨迹与演出](../../skills/direct-music-video/scripts/timeline.jsxinc)

## 先猜哪里会切镜

打开工程中的 `Tidal.html`，先听完十二秒，再按 L 循环第二镜。输入 255 跳到消失的那一拍。若把它切成下一个镜头，观众会提前知道海面发生的事情。试着先把光圈关完，等声音真的回来。

| 镜头 | 全片帧号 | 时间 | 依据 |
| --- | ---: | ---: | --- |
| A | 0–134 | 0.00–2.25 s | 从水面看向日轮，第一个重音在 f15 |
| B | 135–284 | 2.25–4.75 s | 透镜升起，f225 后漏掉原本落在 f255 的一拍 |
| C | 285–584 | 4.75–9.75 s | 速度从 120 转为 96 BPM，视线绕过分裂的光源 |
| D | 585–719 | 9.75–12.00 s | 最后一个起音后保持一个镜头，等余音和潮水一起落下 |

表中的帧号包含两端。CSV 用的是下一镜第一帧作出点。96 BPM 在 60 fps 下每拍恰好是 37.5 帧，直接重复 38 帧会越走越晚。看 `manual-beats.csv` 的秒数和 `events.csv` 的绝对帧号，检查相邻间隔怎样交替。

## 不用从头渲染

1. 解压后，先看 `TidalStudy.mp4`，在浏览器中打开同目录的 `Tidal.html` 改镜头，按 M 设重音、S 拆镜。修改通过导出的 JSON 传回，原表保留。
2. 在 Blender 打开 `Scene/Meridian.blend` 看四个机位和光圈。原生场景可以直接打开，渲染新稿前另存文件并指定新的输出位置。
3. 在 AE 2025 空白工程中运行 `PMTidal.jsx`，保存同名工程。单独看子合成中的 `PLATE PIN` 引导层，再切换五个亮线与余影层。观察运动中的高光何时进入遮挡。与完整长片的字形路径不同，这里保留可编辑的活字。默认字体差异可能改变字宽。

## 用代码再做一次

以下命令从仓库根目录运行。需要 Python 3.10 以上、NumPy、FFmpeg 与 ffprobe。示例以 Blender 5.3 的后台模式运行。先试听或只建模不需要 Adobe 软件。

```sh
python studio.py demo ../tide
python studio.py board ../tide --name Sound
python studio.py build ../tide --name Blueprint
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python projects/tidal-study/tide.py -- ../tide --version Optics --frames 15,135,255,285,435,585 --size 50 --samples 8 --device AUTO
```

此时可以在 AE 的空白项目运行 `Blueprint.jsx` 听文字分镜。打开 `Scene/Optics.blend` 查看摄影机和配色。小样得到六个帧号，完整交付需要全部帧。全分辨率版本换一个版本名。

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python projects/tidal-study/tide.py -- ../tide --version Meridian --frames all --size 100 --samples 96 --device AUTO
python projects/tidal-study/conform.py ../tide --version Meridian
python studio.py check ../tide --require-plates
python studio.py build ../tide --name PMTidal --require-plates
```

上述完整渲染会写 720 张 PNG，需要数 GB 空间。中断后用同一参数加 `--resume` 继续。更换脚本、采样数或尺寸时另取版本名。默认打包为 H.264 编码的 QuickTime 底片，可用 `--codec prores`。同一个工程里的旧底片和投影表受保护，要比较两版请分别存放。

在新建的 AE 空白项目运行生成的 `PMTidal.jsx`，检查时间表，再渲染队列里的合成。下面的命令保持画面，用 48 kHz 参考音轨合成章节影片。最后一行产生带画面的离线分镜台。

```sh
python studio.py mux ../tide ../tide/PMTidal.mp4 ../tide/TidalStudy.mp4
python studio.py board ../tide --name Tidal --movie ../tide/TidalStudy.mp4
```

## 为什么高光在这一帧熄灭

Blender 对每个时刻求出活动摄影机的投影和轴承可见性。记录写到 `Pass/points.json`，每帧三个数字依次为成片横坐标、纵坐标和强度。坐标原点在画面左上角，基准是 1920 × 1080。光线被挡住时主亮线会消失，余影有独立延迟。若改变机位、镜片厚度或者遮挡件，应在三维侧重算这些记录。

把方法带到下一首歌时，先决定歌里什么东西值得追踪。常规工程只给出投影引导层。给它附上字、焦点、光源或什么也不做，取决于那个物件怎样改变故事。

[两条经验及反例](lessons.jsonl)　·　[换一首歌](../../README.md)
