# 梦回乾隆 · 圆明园程序化建模

*Dreaming of Qianlong · A procedural reconstruction of Yuanmingyuan in Blender*

**简体中文**　·　[English](README.en.md)　　[下载源码 · 约 1.4 MB](https://github.com/wslguit/Dreaming-of-Qianlong/archive/refs/heads/main.zip)　·　[一分钟原片 · 154 MB](https://github.com/wslguit/Dreaming-of-Qianlong/releases/download/v1.0.0/Dreaming.of.Qianlong.mp4)　·　[轻量版 · 56 MB](https://github.com/wslguit/Dreaming-of-Qianlong/releases/download/v1.0.0/Dreaming.of.Qianlong.Light.mp4)　·　[MIT 许可](LICENSE)

从一片空场景开始，用 Python 搭起雨后的海晏堂、宫廷书房和入夜的海岳开襟。运行下方命令，在自己的电脑上生成可编辑的 Blender 工程，沿着 20 台相机游园，也可以改写一副铜首的轮廓，或给画舫换一条航线。

[![海晏堂雨后，水柱在青瓦和石阶之间交错](docs/gallery/01-haiyantang.webp)](docs/gallery/01-haiyantang.webp)

**海晏堂 · 第 74 帧**　雨刚停，水面还留着云影。镜头从池边升起，十二道泉水在石阶前交汇。

## 从零构建

仓库包含建模脚本、镜头数据、图册、配乐与后期源码。无需下载任何预制 .blend。按下列顺序运行，使用 Python 3.12 和 Blender 5.2.1 LTS。将 Blender 加入 PATH，或设置环境变量 BLENDER 指向可执行文件。

~~~sh
git clone https://github.com/wslguit/Dreaming-of-Qianlong.git
cd Dreaming-of-Qianlong
python tools/build.py assets
python tools/build.py build
python tools/build.py preview --frame 74 734 1174
~~~

第一次获取约 74 MB 的 CC0 贴图。接着 19 个构建步骤从空场景生成 **build/Yuanmingyuan.blend** 并重新打开它，检查相机和内嵌图像。预览输出到 **build/preview/**。已下载 ZIP 的读者可以解压后直接在仓库根目录执行最后三条命令。

| 想改什么 | 从这里开始 |
| --- | --- |
| 湖岸轮廓、桥梁与建筑布局 | [园区平面](src/garden/main.py) · [木构](src/garden/timber.py) · [海晏堂](src/garden/hai.py) |
| 生肖造型、水束位置 | [铜胎参数](src/garden/dream/rain/gold/casting.py) · [喷嘴与水束](src/garden/dream/rain/gold/sculpt.py) |
| 摄影机、焦点、切镜时间 | [运镜](src/garden/dream/rain/gold/lens.py) · [书房转场](src/garden/dream/rain/gold/desk/dolly.py) · [逐镜数据](manifests/shots.json) |
| 雨痕、茶器与湖面 | [材质](src/garden/dream/rain/art.py) · [釉彩](src/garden/dream/rain/gold/desk/tea.py) · [水波](src/garden/dream/rain/gold/lake/lake.py) |
| 重新合成音乐、制作片名 | [配乐](sound/score.py) · [题字](post/titles.py) · [合成](post/film.py) |

[构建与验证](docs/build.md)　·　[分镜与十五幅画面](docs/film.md)　·　[素材出处](THIRD_PARTY.md)　·　[影片 SHA-256](manifests/SHA256SUMS.txt)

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

## 镜头与工程

生成的工程有 10,869 个对象、315 个材质和 20 台动画相机。打开后按小键盘 0 查看相机。拖动时间轴至第 74、734、1174 帧，分别进入水法、茶席与画舫。数字来自制作机上使用本机中文字体的一次重建。

《梦回乾隆 · 金晖》全长 60 秒，24 fps，1,440 帧。影片使用 1920 × 1080 画框，宽银幕画面为 1920 × 816。完整剧照可用全画幅参数独立渲染。园区按镜头需要进行艺术复原，书房为独立搭建的布景。

## 开源与署名

原创建模、运镜、声音合成与后期代码及配套文档文字采用 [MIT 许可证](LICENSE)。贴图来自 Poly Haven，采用 CC0。预览图、影片与其他素材的说明见[素材出处与使用范围](THIRD_PARTY.md)。

[wslguit](https://github.com/wslguit)　·　[版本发布](https://github.com/wslguit/Dreaming-of-Qianlong/releases)
