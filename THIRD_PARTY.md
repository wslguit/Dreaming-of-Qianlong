# 素材、工具与出处 · Credits

[中文首页](README.md)　·　[English](README.en.md)　·　[逐文件清单](manifests/textures.json)

## 作者与使用范围

《梦回乾隆 · 金晖》由 [wslguit](https://github.com/wslguit) 发布。建模脚本、镜头设计、三维布景、配乐和后期制作使用了 AI 编程辅助。项目以圆明园为题材，按短片镜头进行艺术复原。

本次发布保留原创部分的权利，未另行授予开放源码或开放内容许可。有关转载、改编及商业使用，请联系发布者。下列第三方素材各自的许可保持不变。

Published by [wslguit](https://github.com/wslguit). The project used AI-assisted programming for scene construction, camera animation, sound and finishing. Original contributions are shared for inspection without a separate open-source or open-content license. For reuse, adaptation or commercial distribution, contact the publisher. Third-party material retains its own terms.

## 贴图 · Textures

[Poly Haven](https://polyhaven.com/license) 将下列素材按 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 提供。清单给出来源页、直链、字节数、MD5 和 SHA-256。构建脚本逐个核对字节数及 SHA-256。

| 来源页 · Asset | 使用方式 · Role | 交付工程内嵌 · Packed |
| --- | --- | --- |
| [Rock Face 03](https://polyhaven.com/a/rock_face_03) | 石作，4K JPEG · rock surface | Diffuse, Displacement |
| [Stone Tiles 02](https://polyhaven.com/a/stone_tiles_02) | 湿石地面，4K JPEG · paving | Diffuse, Roughness, Displacement |
| [Wood Table 001](https://polyhaven.com/a/wood_table_001) | 木作，4K JPEG · wood | Diffuse, Roughness, Displacement |
| [Kloofendal 48d Partly Cloudy Pure Sky](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) | 早期环境光，2K HDR · intermediate lighting | — |

从头构建会读取十个文件。最终工程替换了早期天空，并舍弃一张未用的岩石粗糙度贴图。工程内有上述八张贴图，以及 [茶壶釉彩脚本](src/garden/dream/rain/gold/desk/tea.py) 绘制的一张折枝梅纹样。

The build imports ten files. The final world replaces the intermediate HDRI and the rock roughness map drops out of the material graph. Eight sourced maps and one procedurally painted plum-blossom image remain packed.

## 制作工具 · Production tools

- [Blender](https://www.blender.org/) 5.2.1 LTS、Cycles、OptiX、Open Image Denoise 和 [FFmpeg](https://ffmpeg.org/) 用于制作。工具安装包和驱动均不随项目分发。
- 成片后期使用 [BlenDLSS5](https://github.com/ProdbyLGCY/BLENDLSS) 2.6.1，LGCY Creative Studios。按镜头结合深度与运动向量处理。仓库和附件均不含该插件或 NVIDIA 运行库。普通场景重建、检查和预览不需要这些组件。
- 题字使用华文行楷、华文楷体，部分立体字使用楷体。交付工程中的文字已转为几何体，未附带字体文件。重建时可指定已获许可且含相应汉字的本机字体。
- 《长春引 · 雨霁》与环境音由 [Python 和 NumPy](sound/score.py) 合成。没有引入其他短片的录音。

Blender, FFmpeg, GPU drivers, BlenDLSS and display fonts are separate tools. None are redistributed. The prebuilt scene contains relief meshes for the inscriptions. The optional rebuild reads local fonts. The soundtrack and ambience are synthesized from code.

## 复原参考 · Research references

- [故宫博物院 · 圆明园长春园图](https://www.dpm.org.cn/ancient/yuanmingqing/160017.html) 与制作时查阅的《三园图档》用于推敲岛岸和建筑相对位置。
- [圆明园遗址公园 · 海晏堂](https://www.yuanmingyuanpark.cn/cgll/zyjd/ccy/201101/t20110105_231507.html) 用于了解水法布局。[清华大学数字复原研究介绍](https://www.tsinghua.edu.cn/info/1182/97060.htm) 为复原方法提供参考。
- [故宫博物院 · 三希堂室内资料](https://www.dpm.org.cn/Uploads/File/2019/07/25/u5d397af664131.pdf) 用于比较陈设。片中的书房是独立搭建的摄影布景。
- [Edinburgh Through the Lens](https://github.com/w1379/Edinburgh-Through-the-Lens) 提供了雨后建筑的视觉参考与发布形式参考。未使用其模型、照片、音乐或源码。

The garden plan and historical studies informed the layout. The study is an imagined set. The Edinburgh project informed the visual references and the organization of this release. No third-party reference images, architectural drawings, models, code or soundtrack from that project are included.
