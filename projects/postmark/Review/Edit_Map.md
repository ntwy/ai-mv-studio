# 从画面找到合成和镜头

在 AE 打开完整正片，运行 [PMFocus.jsx](../PMFocus.jsx)。输入总帧号，可在正片或本章时间轴上找到同一画面。影片总长 15,546 帧，第一帧为 0。时间码依次为分、秒、帧，每秒 60 帧。所有出点都指下一段的第一帧。

本表保留 AE 中实际显示的合成名。第 4 章的剪辑标记叫「狼」，合成名叫「嘘」。第 10 章标记叫「余白」，合成名叫「手紙を映」。

想查单个镜头，可打开 [帧号与原画](Director_Cues.csv) 或 [相机与焦距](Camera_Map.csv)。原画编号对应 Art 文件名，每章列出建造脚本声明使用的整组原画。Blender 底片帧号是该段的对照位置，AE 在上层另有遮挡、转场和时间处理。

| 章 | 总帧入点 | 时间码 | 合成名 | 直接图层 | 本章主函数 |
| --- | ---: | --- | --- | ---: | --- |
| 01　宛先 | 0 | 00:00:00 | 01 宛先 / WHO IS MISSING | 22 | address() |
| 02　投函 | 958 | 00:15:58 | 02 投函 / INTO THE BOX | 61 | posting() |
| 03　子羊 | 2065 | 00:34:25 | 03 子羊 / A RUN IN THE MARGIN | 67 | firstDance() |
| 04　旋转剧场 | 2951 | 00:49:11 | 04 嘘 / MERRY-GO-ROUND | 72 | secondDance() |
| 05　满月 | 3838 | 01:03:58 | 05 満月 / TEAR AT THE PERFORATION | 89 | thirdDance() |
| 06　失重 | 4725 | 01:18:45 | 06 無重力 / FALLING | 53 | gravity() |
| 07　退回 | 5610 | 01:33:30 | 07 返送 / RETURNED TO SENDER | 62 | returned() |
| 08　红印 | 6497 | 01:48:17 | 08 赤い印 / The bell that never rings | 25 | redStamp() |
| 09　轮回 | 7382 | 02:03:02 | 09 輪廻 / I am inside the letter | 107 | knot() |
| 10　掌心 | 8269 | 02:17:49 | 10 手紙を映 / A false light | 22 | falseLight() |
| 11　平行 | 9154 | 02:32:34 | 11 平行 / Two measures | 2 | parallelTime() |
| 12　夜间飞行 | 10040 | 02:47:20 | 12 夜間飛行 / NIGHT POST | 135 | nightPost() |
| 13　查无此人 | 10926 | 03:02:06 | 13 宛先不明 / THE WATCH | 202 | noAddress() |
| 14　薄冰 | 11814 | 03:16:54 | 14 薄氷 / THE GLASS | 2 | thinIce() |
| 15　回信 | 12699 | 03:31:39 | 15 返事 / BY THE SAME HAND | 53 | theReply() |
| 16　废线 | 13586 | 03:46:26 | 16 廃線 / THE LAST FLIGHT | 74 | lostWing() |
| 17　终点 | 14471 | 04:01:11 | 17 終点 / NO FURTHER SERVICE | 15 | lastStop() |

## 01　宛先

总帧范围 [0, 958)，本章 958 帧。主函数为 address()。

合成脚本包含 [address](../Source/ae_address.jsxinc)。

三维场景用到 `01_Sorter.blend`。

渲染底片用到 `01_Sorter.mov`。

| 取景点 | 总帧 | 本章帧 | 时间码 | Blender 帧 |
| --- | ---: | ---: | --- | --- |
| 章首 | 0 | 0 | 00:00:00 | 0 |
| 第一行字 | 83 | 83 | 00:01:23 | 83 |
| 低头读信 | 405 | 405 | 00:06:45 |  |
| 机械翻牌 | 684 | 684 | 00:11:24 | 84 |

本章原画组 · P01　P02　P03　P04　P11　P21　P120　P132

## 02　投函

总帧范围 [958, 2065)，本章 1107 帧。主函数为 posting()。

合成脚本包含 [posting](../Source/ae_posting.jsxinc)。

三维场景用到 `02_Footfall.blend`。

渲染底片用到 `02_Footfall.mov`。

| 取景点 | 总帧 | 本章帧 | 时间码 | Blender 帧 |
| --- | ---: | ---: | --- | --- |
| 章首 | 958 | 0 | 00:15:58 | 958 |
| 鞋跟破水 | 1009 | 51 | 00:16:49 | 1009 |
| 前掌接触 | 1025 | 67 | 00:17:05 | 1025 |
| 第二次落脚 | 1097 | 139 | 00:18:17 | 1097 |
| 背影 | 1117 | 159 | 00:18:37 | 1117 |
| 对焦投递口 | 1199 | 241 | 00:19:59 | 1199 |
| 手环 | 1246 | 288 | 00:20:46 |  |
| 信封的台阶 | 1550 | 592 | 00:25:50 |  |

本章原画组 · P09　P10　P11　P12　P13　P14　P15　P18　P21　P53　P137　P138　P139　P140

## 03　子羊

总帧范围 [2065, 2951)，本章 886 帧。主函数为 firstDance()。

合成脚本包含 [dance](../Source/ae_dance.jsxinc)。

这一章由 AE 直接合成，没有单独导入的三维底片。

| 取景点 | 总帧 | 本章帧 | 时间码 | Blender 帧 |
| --- | ---: | ---: | --- | --- |
| 章首 | 2065 | 0 | 00:34:25 |  |
| 邮票上的羊 | 2220 | 155 | 00:37:00 |  |
| 黑色的满月 | 2680 | 615 | 00:44:40 |  |

本章原画组 · P14　P18　P61　P62　P63　P64　P65　P67　P68

## 04　旋转剧场

总帧范围 [2951, 3838)，本章 887 帧。主函数为 secondDance()。

合成脚本包含 [dance](../Source/ae_dance.jsxinc)、[theatre](../Source/ae_theatre.jsxinc)。

三维场景用到 `04_Theatre.blend`。

渲染底片用到 `04_Theatre.mov`。

| 取景点 | 总帧 | 本章帧 | 时间码 | Blender 帧 |
| --- | ---: | ---: | --- | --- |
| 章首 | 2951 | 0 | 00:49:11 | 2951 |
| 眼睛 | 3260 | 309 | 00:54:20 | 3260 |
| 竖杆 | 3313 | 362 | 00:55:13 | 3313 |
| 眨眼 | 3349 | 398 | 00:55:49 | 3349 |
| 转盘收拢 | 3795 | 844 | 01:03:15 | 3795 |

本章原画组 · P18　P29　P61　P62　P63　P64　P65　P67　P68

## 05　满月

总帧范围 [3838, 4725)，本章 887 帧。主函数为 thirdDance()。

合成脚本包含 [dance](../Source/ae_dance.jsxinc)、[tear](../Source/ae_tear.jsxinc)。

这一章由 AE 直接合成，没有单独导入的三维底片。

| 取景点 | 总帧 | 本章帧 | 时间码 | Blender 帧 |
| --- | ---: | ---: | --- | --- |
| 章首 | 3838 | 0 | 01:03:58 |  |
| 瞳孔里的月亮 | 4451 | 613 | 01:14:11 |  |
| 坠落前一帧 | 4724 | 886 | 01:18:44 |  |

本章原画组 · P18　P29　P54　P55　P56　P61　P62　P63　P64　P65　P67　P68

## 06　失重

总帧范围 [4725, 5610)，本章 885 帧。主函数为 gravity()。

合成脚本包含 [projection](../Source/ae_projection.jsxinc)、[gravity](../Source/ae_gravity.jsxinc)。

三维场景用到 `06_Archive.blend`、`06_Depth.blend`。

渲染底片用到 `06_Archive.mov`、`06_Depth.mp4`。

| 取景点 | 总帧 | 本章帧 | 时间码 | Blender 帧 |
| --- | ---: | ---: | --- | --- |
| 章首 | 4725 | 0 | 01:18:45 | 4725 |
| 收信人 | 4946 | 221 | 01:22:26 | 4946 |
| 指尖还在纸上 | 5166 | 441 | 01:26:06 | 5166 |
| 信脱手 | 5167 | 442 | 01:26:07 | 5167 |
| 手追上去 | 5172 | 447 | 01:26:12 | 5172 |
| 伸到最远 | 5191 | 466 | 01:26:31 | 5191 |
| 剪影 | 5333 | 608 | 01:28:53 | 5333 |

本章原画组 · P05　P06　P07　P71　P72　P78　P158　P159　P160　P162　P163　P164　P165　P166　P167　P168　P169

## 07　退回

总帧范围 [5610, 6497)，本章 887 帧。主函数为 returned()。

合成脚本包含 [projection](../Source/ae_projection.jsxinc)、[gravity](../Source/ae_gravity.jsxinc)、[return](../Source/ae_return.jsxinc)。

三维场景用到 `06_Archive.blend`、`06_Depth.blend`。

渲染底片用到 `06_Archive.mov`、`06_Depth.mp4`。

| 取景点 | 总帧 | 本章帧 | 时间码 | Blender 帧 |
| --- | ---: | ---: | --- | --- |
| 章首 | 5610 | 0 | 01:33:30 | 5610 |
| 拒收 | 6108 | 498 | 01:41:48 | 6108 |
| 投递口 | 6387 | 777 | 01:46:27 |  |

本章原画组 · P02　P04　P10　P11　P12　P13　P21　P29　P76　P77　P120　P132　P141　P142　P143　P145　P146　P147

## 08　红印

总帧范围 [6497, 7382)，本章 885 帧。主函数为 redStamp()。

合成脚本包含 [projection](../Source/ae_projection.jsxinc)、[dance](../Source/ae_dance.jsxinc)、[bells](../Source/ae_bells.jsxinc)、[unwind](../Source/ae_unwind.jsxinc)。

这一章由 AE 直接合成，没有单独导入的三维底片。

| 取景点 | 总帧 | 本章帧 | 时间码 | Blender 帧 |
| --- | ---: | ---: | --- | --- |
| 章首 | 6497 | 0 | 01:48:17 |  |
| 红印与字 | 6758 | 261 | 01:52:38 |  |
| 回环前一帧 | 7381 | 884 | 02:03:01 |  |

本章原画组 · P03　P18　P22　P80　P81　P82　P83　P84　P85　P86　P87　P88　P120

## 09　轮回

总帧范围 [7382, 8269)，本章 887 帧。主函数为 knot()。

合成脚本包含 [projection](../Source/ae_projection.jsxinc)、[dance](../Source/ae_dance.jsxinc)、[unwind](../Source/ae_unwind.jsxinc)、[gravity](../Source/ae_gravity.jsxinc)、[knot](../Source/ae_knot.jsxinc)、[infinity](../Source/ae_infinity.jsxinc)。

三维场景用到 `09_Trefoil.blend`、`09_Occlusion.blend`。

渲染底片用到 `09_Trefoil.mov`、`09_Loops.mp4`。

| 取景点 | 总帧 | 本章帧 | 时间码 | Blender 帧 |
| --- | ---: | ---: | --- | --- |
| 章首 | 7382 | 0 | 02:03:02 |  |
| 三叶结开场 | 7465 | 83 | 02:04:25 | 7465 |
| 俯视轨道 | 8137 | 755 | 02:15:37 | 8137 |

本章原画组 · P18　P22　P89　P90　P91　P92　P93　P94

## 10　掌心

总帧范围 [8269, 9154)，本章 885 帧。主函数为 falseLight()。

合成脚本包含 [projection](../Source/ae_projection.jsxinc)、[dance](../Source/ae_dance.jsxinc)、[gravity](../Source/ae_gravity.jsxinc)、[vox](../Source/ae_vox.jsxinc)、[menagerie](../Source/ae_menagerie.jsxinc)、[wards](../Source/ae_wards.jsxinc)、[halo](../Source/ae_halo.jsxinc)。

三维场景用到 `10_Anamorph.blend`、`10_Highlight.blend`。

渲染底片用到 `10_Anamorph.mov`、`10_Highlight.mov`。

| 取景点 | 总帧 | 本章帧 | 时间码 | Blender 帧 |
| --- | ---: | ---: | --- | --- |
| 章首 | 8269 | 0 | 02:17:49 |  |
| 掌心里的羊 | 8403 | 134 | 02:20:03 | 8403 |
| 绕过投影面 | 8468 | 199 | 02:21:08 | 8468 |
| 狼 | 8544 | 275 | 02:22:24 | 8544 |
| 无影灯 | 8712 | 443 | 02:25:12 | 8712 |
| 被光刺痛 | 9043 | 774 | 02:30:43 | 9043 |

本章原画组 · P61　P62　P94　P95　P96　P97　P98　P99　P100　P101　P102　P103　P104　P105　P106

## 11　平行

总帧范围 [9154, 10040)，本章 886 帧。主函数为 parallelTime()。

合成脚本包含 [projection](../Source/ae_projection.jsxinc)、[gravity](../Source/ae_gravity.jsxinc)、[cylinder](../Source/ae_cylinder.jsxinc)、[beat](../Source/ae_beat.jsxinc)、[staves](../Source/ae_staves.jsxinc)、[reach](../Source/ae_reach.jsxinc)。

三维场景用到 `11_Cylinder.blend`、`11_Chimes.blend`、`11_Parallel.blend`、`11_Planes.blend`。

渲染底片用到 `11_Cylinder.mov`、`11_Chimes.mp4`、`11_Clouds.mov`、`11_Planes.mp4`。

| 取景点 | 总帧 | 本章帧 | 时间码 | Blender 帧 |
| --- | ---: | ---: | --- | --- |
| 章首 | 9154 | 0 | 02:32:34 | 9154 |
| 铜钉 | 9181 | 27 | 02:33:01 | 9181 |
| 簧片和光 | 9244 | 90 | 02:34:04 | 9244 |
| 穿过针孔 | 9597 | 443 | 02:39:57 | 9597 |
| 双螺旋 | 9799 | 645 | 02:43:19 | 9799 |

本章原画组 · P108　P109　P110　P111　P112

## 12　夜间飞行

总帧范围 [10040, 10926)，本章 886 帧。主函数为 nightPost()。

合成脚本包含 [rail](../Source/ae_rail.jsxinc)。

三维场景用到 `12_NightPost.blend`。

渲染底片用到 `12_Rail.mov`。

| 取景点 | 总帧 | 本章帧 | 时间码 | Blender 帧 |
| --- | ---: | ---: | --- | --- |
| 章首 | 10040 | 0 | 02:47:20 | 10040 |
| 车头的信号 | 10162 | 122 | 02:49:22 | 10162 |
| 列车井 | 10521 | 481 | 02:55:21 | 10521 |
| 迎面驶来 | 10898 | 858 | 03:01:38 | 10898 |

本章原画组 · P03　P05　P06　P07　P10　P11　P12　P14　P166

## 13　查无此人

总帧范围 [10926, 11814)，本章 888 帧。主函数为 noAddress()。

合成脚本包含 [projection](../Source/ae_projection.jsxinc)、[rail](../Source/ae_rail.jsxinc)、[clock](../Source/ae_clock.jsxinc)。

三维场景用到 `13_Escapement.blend`、`13_Separation.blend`。

渲染底片用到 `13_Escapement.mov`、`13_Separation.mp4`。

| 取景点 | 总帧 | 本章帧 | 时间码 | Blender 帧 |
| --- | ---: | ---: | --- | --- |
| 章首 | 10926 | 0 | 03:02:06 | 10926 |
| 纸上的地址 | 10952 | 26 | 03:02:32 | 10952 |
| 齿轮与「先」 | 11092 | 166 | 03:04:52 | 11092 |
| 退件章 | 11433 | 507 | 03:10:33 | 11433 |
| 退回手中 | 11757 | 831 | 03:15:57 | 11757 |

本章原画组 · P27　P28　P29　P30　P57　P58　P59

## 14　薄冰

总帧范围 [11814, 12699)，本章 885 帧。主函数为 thinIce()。

合成脚本包含 [projection](../Source/ae_projection.jsxinc)、[gravity](../Source/ae_gravity.jsxinc)、[glass](../Source/ae_glass.jsxinc)。

三维场景用到 `14_Mirror.blend`。

渲染底片用到 `14_Mirror.mov`。

| 取景点 | 总帧 | 本章帧 | 时间码 | Blender 帧 |
| --- | ---: | ---: | --- | --- |
| 章首 | 11814 | 0 | 03:16:54 |  |
| 镜前 | 11935 | 121 | 03:18:55 | 11935 |
| 第一声钟 | 12005 | 191 | 03:20:05 | 12005 |
| 眼睑 | 12256 | 442 | 03:24:16 | 12256 |
| 破碎前一帧 | 12447 | 633 | 03:27:27 | 12447 |
| 窗碎 | 12448 | 634 | 03:27:28 | 12448 |
| 碎片散开 | 12477 | 663 | 03:27:57 | 12477 |
| 碎片落向空座 | 12524 | 710 | 03:28:44 | 12524 |

本章原画组 · P28　P58　P59　P113　P114　P115　P116　P151　P152　P153　P155　P156　P157

## 15　回信

总帧范围 [12699, 13586)，本章 887 帧。主函数为 theReply()。

合成脚本包含 [projection](../Source/ae_projection.jsxinc)、[gravity](../Source/ae_gravity.jsxinc)、[nib](../Source/ae_nib.jsxinc)、[reply](../Source/ae_reply.jsxinc)。

三维场景用到 `15a_Capillary.blend`、`15b_Dart.blend`。

渲染底片用到 `15_Capillary.mov`、`15_Dart.mov`。

| 取景点 | 总帧 | 本章帧 | 时间码 | Blender 帧 |
| --- | ---: | ---: | --- | --- |
| 章首 | 12699 | 0 | 03:31:39 | 12699 |
| 泪珠折射 | 12723 | 24 | 03:32:03 | 12723 |
| 接触纸面 | 12742 | 43 | 03:32:22 | 12742 |
| 写下「神」 | 12803 | 104 | 03:33:23 |  |
| 谁来保护神明 | 12890 | 191 | 03:34:50 |  |
| 回信 | 13005 | 306 | 03:36:45 |  |
| 写下「逃」 | 13141 | 442 | 03:39:01 |  |
| 落款 | 13217 | 518 | 03:40:17 |  |
| 起折 | 13319 | 620 | 03:41:59 | 13319 |
| 机翼 | 13502 | 803 | 03:45:02 | 13502 |

本章原画组 · P16　P17　P21　P121　P126

## 16　废线

总帧范围 [13586, 14471)，本章 885 帧。主函数为 lostWing()。

合成脚本包含 [projection](../Source/ae_projection.jsxinc)、[gravity](../Source/ae_gravity.jsxinc)、[flight](../Source/ae_flight.jsxinc)、[press](../Source/ae_press.jsxinc)。

三维场景用到 `16_LastFlight.blend`、`16_Beacons.blend`。

渲染底片用到 `16_LastFlight.mov`、`16_Beacons.mp4`。

| 取景点 | 总帧 | 本章帧 | 时间码 | Blender 帧 |
| --- | ---: | ---: | --- | --- |
| 章首 | 13586 | 0 | 03:46:26 | 13586 |
| 夜车下方 | 13692 | 106 | 03:48:12 | 13692 |
| 飞进纸云 | 13917 | 331 | 03:51:57 | 13917 |
| 光环 | 14167 | 581 | 03:56:07 | 14167 |
| 天空只有一枚邮票大 | 14219 | 633 | 03:56:59 | 14219 |
| 飞行底片尾帧 | 14235 | 649 | 03:57:15 | 14235 |
| 午夜 | 14249 | 663 | 03:57:29 |  |
| 宛先不明 | 14347 | 761 | 03:59:07 |  |

本章原画组 · P03　P120

## 17　终点

总帧范围 [14471, 15546)，本章 1075 帧。主函数为 lastStop()。

合成脚本包含 [projection](../Source/ae_projection.jsxinc)、[gravity](../Source/ae_gravity.jsxinc)、[press](../Source/ae_press.jsxinc)、[terminus](../Source/ae_terminus.jsxinc)、[endband](../Source/ae_endband.jsxinc)、[tail](../Source/ae_tail.jsxinc)。

三维场景用到 `17_Halo.blend`。

渲染底片用到 `17_Halo.mov`。

| 取景点 | 总帧 | 本章帧 | 时间码 | Blender 帧 |
| --- | ---: | ---: | --- | --- |
| 章首 | 14471 | 0 | 04:01:11 |  |
| 抬眼 | 14563 | 92 | 04:02:43 |  |
| 信号映入瞳孔 | 14663 | 192 | 04:04:23 |  |
| 同一个座位 | 14692 | 221 | 04:04:52 | 14692 |
| 片名 | 14802 | 331 | 04:06:42 | 14802 |
| 最后一声钟前 | 15105 | 634 | 04:11:45 | 15105 |
| 光环碎裂 | 15106 | 635 | 04:11:46 | 15106 |
| 低头 | 15138 | 667 | 04:12:18 | 15138 |
| 停驶 | 15392 | 921 | 04:16:32 |  |
| 最后一帧 | 15545 | 1074 | 04:19:05 |  |

本章原画组 · P01　P02　P04　P21　P120　P123　P124　P127　P128　P129　P130　P131　P132　P133
