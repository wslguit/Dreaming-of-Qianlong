# 梦回乾隆 · 金晖

*Dreaming of Qianlong · Golden Light*

**简体中文**　·　[English](README.en.md)　　[一分钟短片，轻量版 56 MB](https://github.com/wslguit/Dreaming-of-Qianlong/releases/download/v1.0.0/Dreaming.of.Qianlong.Light.mp4)　·　[下载全部版本](https://github.com/wslguit/Dreaming-of-Qianlong/releases/tag/v1.0.0)

[![海晏堂雨后，水柱在青瓦和石阶之间交错](docs/gallery/01-haiyantang.webp)](docs/gallery/01-haiyantang.webp)

**海晏堂 · 第 74 帧**　雨刚停，水面还留着云影。镜头从池边升起，十二道泉水在石阶前交汇。

这是一部用 Blender 和 Python 制作的圆明园短片。沿着水声走进书房，再从一缕香烟转到湖面。全片一分钟，20 个镜头，1,440 帧。建筑、器物与水法按画面需要作艺术复原，书房是独立搭建的布景。

## 先选一份下载

| 内容 | 下载 | 规格 |
| --- | --- | --- |
| 轻量工程源码 | [ZIP](https://github.com/wslguit/Dreaming-of-Qianlong/archive/refs/tags/v1.0.0.zip) | 含建模、运镜、配乐、后期脚本和图册，贴图按需获取 |
| 直接打开的 Blender 工程 | [ZIP · 412 MB](https://github.com/wslguit/Dreaming-of-Qianlong/releases/download/v1.0.0/Dreaming.of.Qianlong.Blender.zip) | 20 台动画相机，9 张内嵌图像，离线可用 |
| 一分钟成片 | [轻量版 · 56 MB](https://github.com/wslguit/Dreaming-of-Qianlong/releases/download/v1.0.0/Dreaming.of.Qianlong.Light.mp4)　[原题字版 · 154 MB](https://github.com/wslguit/Dreaming-of-Qianlong/releases/download/v1.0.0/Dreaming.of.Qianlong.mp4)　[原纯净版 · 158 MB](https://github.com/wslguit/Dreaming-of-Qianlong/releases/download/v1.0.0/Dreaming.of.Qianlong.Clean.mp4) | H.264 · 1080p · 24 fps · 立体声 |
| 十五幅原生 4K 剧照 | [ZIP · 141 MB](https://github.com/wslguit/Dreaming-of-Qianlong/releases/download/v1.0.0/Dreaming.of.Qianlong.Stills.4K.zip) | 3840 × 2160 · PNG · 独立渲染 |
| 《长春引 · 雨霁》与环境音 | [ZIP · 60 MB](https://github.com/wslguit/Dreaming-of-Qianlong/releases/download/v1.0.0/Dreaming.of.Qianlong.Audio.zip) | 五条分轨、合奏和 24 位混音 |

[分镜与十五幅画面](docs/film.md)　·　[工程重建与制作记录](docs/build.md)　·　[素材出处与使用范围](THIRD_PARTY.md)　·　[SHA-256](manifests/SHA256SUMS.txt)

## 一　水从铜首落下

<p>
<a href="docs/gallery/03-tiger.webp"><img src="docs/gallery/03-tiger.webp" width="49%" alt="逆光下的虎首和水珠"></a>
<a href="docs/gallery/04-dragon.webp"><img src="docs/gallery/04-dragon.webp" width="49%" alt="石阶前的龙首和两角"></a>
</p>

**寅虎 · 83 mm**　／　**辰龙 · 74 mm**

从子鼠到亥猪，每一尊铜首只停留一两秒。十二副头骨各有一组比例。先塑出眉弓、鼻梁和口腔，再沿铜面安上须、角、鬃毛，最后把水束的起点移到嘴边。

[铜胎塑形](src/garden/dream/rain/gold/casting.py)　·　[五官与毛发](src/garden/dream/rain/gold/features.py)　·　[水束定位](src/garden/dream/rain/gold/sculpt.py)

## 二　檐下有灯，案上有茶

[![灯光透过窗棂照着案上的书卷、梅瓶和熏炉](docs/gallery/07-study.webp)](docs/gallery/07-study.webp)

<p>
<a href="docs/gallery/06-lantern.webp"><img src="docs/gallery/06-lantern.webp" width="49%" alt="檐下的绢灯和织穗"></a>
<a href="docs/gallery/08-teapot.webp"><img src="docs/gallery/08-teapot.webp" width="49%" alt="书页与折枝梅执壶"></a>
</p>

绢灯从镜前掠过，水声退到窗外。焦点从书页移到壶身，釉面的一枝梅花慢慢清晰。壶后的双耳熏炉，把视线引向下一处景物。

[折枝梅釉彩](src/garden/dream/rain/gold/desk/tea.py)　·　[镂空熏炉](src/garden/dream/rain/gold/desk/firebird.py)　·　[香烟](src/garden/dream/rain/gold/desk/scent.py)

## 三　炉盖与金顶

<p>
<a href="docs/gallery/11-lid.webp"><img src="docs/gallery/11-lid.webp" width="49%" alt="从上方看熏炉盖顶"></a>
<a href="docs/gallery/12-golden-roof.webp"><img src="docs/gallery/12-golden-roof.webp" width="49%" alt="暮光下海岳开襟的金顶"></a>
</p>

第 39 秒，炉盖的圆弧切到海岳开襟。下一镜贴近荷叶，画舫横过水面，灯的倒影被船尾拉开。

[![画舫从荷叶和湖心楼阁之间驶过](docs/gallery/13-lotus.webp)](docs/gallery/13-lotus.webp)

[![海岳开襟夜色，楼阁与灯影](docs/gallery/15-haiyue-kaijin.webp)](docs/gallery/15-haiyue-kaijin.webp)

[舷饰](src/garden/dream/rain/gold/lake/hull.py)　·　[荷花](src/garden/dream/rain/gold/lake/lotus.py)　·　[水波](src/garden/dream/rain/gold/lake/lake.py)　·　[夜景灯火](src/garden/dream/rain/gold/lake/eaves.py)

## 在 Blender 里走一遍

下载[可编辑工程](https://github.com/wslguit/Dreaming-of-Qianlong/releases/download/v1.0.0/Dreaming.of.Qianlong.Blender.zip)，解压后用 Blender 5.2.1 LTS 打开 `Yuanmingyuan.blend`。按小键盘 0 进入相机视图，拖动时间轴即可切换镜头。建议先看第 74、734、1174 帧。

也可以在源码根目录从空场景重建。使用 Python 3.12，将 Blender 加入 PATH 或设置环境变量 `BLENDER`。

```sh
python tools/build.py assets
python tools/build.py build
python tools/build.py preview --frame 74 734 1174
```

默认使用 CPU 和 Cycles。首次构建下载约 74 MB 贴图。各阶段的参数、字体选择、GPU 预览和实际复核结果见[构建说明](docs/build.md)。

影片在 1920 × 1080 的画框内放映，实际宽银幕画面为 1920 × 816。剧照另以完整 16∶9 画幅渲染。成片使用了镜头内的深度和运动向量处理，未使用视频补帧。

---

[wslguit](https://github.com/wslguit)　·　[素材出处与使用范围](THIRD_PARTY.md)　·　[版本发布](https://github.com/wslguit/Dreaming-of-Qianlong/releases)
