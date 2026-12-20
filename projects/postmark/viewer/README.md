# 让反馈落到某一帧

从发布页下载 [Postmark-Screening.zip](https://github.com/ntwy/ai-mv-studio/releases/download/v1.0.0/Postmark-Screening.zip)，解压后打开 `Screening.html`。播放本身不需要网络。

在正片按 **I**，阅读这一帧属于哪一个合成、哪个摄影机、哪一段底片。可以直接写一条留言，再点「导出这一帧」。得到的 JSON 含这条反馈、原画范围、时间的对应关系、源代码定位和这一章已有的制作经验。每帧可以分开写，切换标记会保留各自的文字。关闭或刷新页面前请导出需要的记录。播放器显示的 `00:18.37` 表示 18 秒加 37 帧，JSON 写作 `00:18:37`，等于 18.616667 秒。只在点击源代码链接时打开 GitHub。技术拆解模式以该段所讲的正片取景点为准。

按 **V** 进入三维对照。底片线框和 AE 合成被编码进同一视频采样的左右两半，拖动分界线来回看。第二次按 V 回到正片同一帧。可在本地文件名后添加 `#frame-1117` 或 `#wire-5172` 直接定位。片中有八段对照，共 1,802 帧。

## 用剪辑副本重建

准备 Python、NumPy、fontTools、FFmpeg 和 ffprobe。从仓库根目录执行。把相同长度的教学版成片 `Night-Mail.mp4` 和技术拆解 `Underprint.mp4` 放入新建的 `../Screening`。下载的 Postmark 工程以原包为准，运行对照脚本需要它的八条 XRay 线框底片和项目自己的试听轨。

```sh
python projects/postmark/restore.py ../Postmark --set workshop
python ../Postmark/Source/compare.py ../Screening/Night-Mail.mp4 ../Screening/CameraPairs.mp4
python projects/postmark/viewer/build.py ../Screening --kit ../Postmark
```

有 NVIDIA 视频编码器时可在第二条命令尾部加 `--encoder nvenc`。对照脚本核对每一幅图的左右来源。更改正片的剪辑点时也要更新 `Review/Camera_Map.csv`、`Director_Cues.csv`、`Plate_Map.json` 及 `Source/compare.py` 的选段。索引工具默认按本项目的时间表解释帧号。

### 可以直接交给 AI 的工作请求

> 请读我导出的帧定位文件。先说明这一帧最重要的动作和观众的视线落点。把二维合成、三维相机、人物表演和前景遮挡分别列出，指出改哪一处对前后镜影响最小。提出一个可比较的修改，保留原版。以后做另一首歌时，判断这条经验是否还有相同的成立条件。
