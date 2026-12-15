# 工程与复现 · Building the film

[首页](../README.md)　·　[English](../README.en.md)　·　[分镜](film.md)　·　[素材署名](../THIRD_PARTY.md)

## 打开工程 · Open the scene

[下载预建工程](https://github.com/wslguit/Dreaming-of-Qianlong/releases/download/v1.0.0/Dreaming.of.Qianlong.Blender.zip)。解压后直接打开 `Yuanmingyuan.blend`。建议使用 Blender 5.2.1 LTS。相机在时间轴上自动切换。按小键盘 0 进入相机，按 F12 渲染当前帧。工程内有三个主景，片中听到的混音与题字在后期合成。

Open the prebuilt scene in Blender 5.2.1 LTS. All textures are packed. The scene opens on the boat shot. Use Numpad 0 to toggle camera view. F12 makes a native Cycles render. No plugin or external font is needed. In the extracted folder, run the following commands to inspect and sample the scene.

```sh
python tools/build.py check --scene Yuanmingyuan.blend
python tools/build.py preview --scene Yuanmingyuan.blend --frame 74 734 1174 --width 960
```

## 从空场景重建 · Build from source

使用仓库根目录中的脚本和 Python 3.12。将 Blender 加到 PATH，或通过 `BLENDER` 指定程序路径。重建只使用 Python 标准库以及 Blender 所附的 Python 和 NumPy。在 Windows PowerShell 下可这样设置程序路径。

Use Python 3.12 and the Python modules bundled with Blender. Set the path only if Blender is not on PATH. The example below uses Windows PowerShell.

```powershell
$env:BLENDER = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
```

```sh
python tools/build.py assets
python tools/build.py build
python tools/build.py check
python tools/build.py preview --frame 218 657 927 1388 --samples 8
```

- `assets` 只从清单指定的 Poly Haven 地址下载 10 个文件，共 73,557,236 字节。逐项核对大小和 SHA-256。已有文件可用 `python tools/build.py assets --from-dir PATH` 离线导入。
- `build` 分 19 步构建。先把林泉、建筑、画舫和室内分别搭好，再把摄影机、铜兽特写、灯光和水波放到时间轴上。请预留约 7 GiB 工作空间。默认输出 `build/Yuanmingyuan.blend`。用 `--output 新目录` 避免覆盖，用 `--keep` 保留中间工程。
- Windows 下优先读取已安装的楷体与华文行楷。其他系统可设置 `QIANLONG_FONT` 及 `QIANLONG_BRUSH` 为包含中日韩字符的本地字体文件。未找到字体时会省略对应的场景文字。预建版已把所有立体文字转成网格。
- `preview` 默认用 CPU，在 `build/preview` 保存 16 位 PNG。支持 `--device OPTIX` 和 `--open-gate --width 3840`。更换参数再次渲染时请指定另一处 `--output`。

The assets command fetches 73.56 MB and verifies each SHA-256. Use `assets --from-dir PATH` for a local copy. The remaining build runs offline. Allow 7 GiB of working space. The 19 stages save to `build/Yuanmingyuan.blend`. Use `--keep` to inspect intermediate projects. Supply locally licensed CJK fonts via `QIANLONG_FONT` and `QIANLONG_BRUSH` to include relief lettering when rebuilding. Missing fonts omit those details. Rendering defaults to CPU. Add `--device OPTIX` on a compatible GPU. Use a fresh output directory to repeat a preview.

## 制作记录 · Making the film

| 任务 | 源码入口 |
| --- | --- |
| 园区水系、院落与桥梁 · Garden layout | [main.py](../src/garden/main.py) · [timber.py](../src/garden/timber.py) |
| 临水阁与原福海天空 · Pavilion and sky | [pavilion.py](../src/fuhai/pavilion.py) · [cinema.py](../src/fuhai/cinema.py) |
| 湿石、木纹与置换 · Surface detail | [art.py](../src/garden/dream/rain/art.py) · [weather.py](../src/garden/dream/rain/weather.py) |
| 十二生肖与水束 · Bronze portraits | [casting.py](../src/garden/dream/rain/gold/casting.py) · [sculpt.py](../src/garden/dream/rain/gold/sculpt.py) |
| 运镜与焦点 · Camera choreography | [lens.py](../src/garden/dream/rain/gold/lens.py) · [dolly.py](../src/garden/dream/rain/gold/desk/dolly.py) |
| 书房与夜泊 · Study and lake | [desk](../src/garden/dream/rain/gold/desk) · [lake](../src/garden/dream/rain/gold/lake) |
| 调色与题字 · Colour and lettering | [grade.py](../post/grade.py) · [titles.py](../post/titles.py) |
| 乐器与环境声 · Sound | [instruments.py](../sound/instruments.py) · [score.py](../sound/score.py) |

## 配乐与合成 · Sound and finishing

以下独立步骤另需 NumPy、Pillow 和带 libx264、AAC 及 loudnorm 的 FFmpeg。将 FFmpeg 加入 PATH 或设置 `FFMPEG`。已测试 Python 3.12、NumPy 2.3.5、Pillow 13.0.0。

```sh
python -m pip install -r requirements.txt
python sound/score.py
```

输出 `build/sound` 包含从零秒开始、各长 2,880,000 个采样点的五条双声道分轨、合奏与 24 位混音。请单独使用混音，或将五条分轨对齐使用。

The score script generates the five synchronized stems, their premaster and a 24-bit 48 kHz stereo master in `build/sound`. Use FFmpeg on PATH or set `FFMPEG`. Install the Python dependencies only for sound and postproduction.

完成全片渲染后，合成工具读取 1–1440 帧的 1920 × 816、16 位 RGB PNG，文件名为 `0001.png` 到 `1440.png`。默认输出纯净版。增加 `--titles` 可同时生成题字版，需提供本机字体 `QIANLONG_BRUSH` 和 `QIANLONG_KAI`。渲染缓存和专用插件不随工程分发。

```sh
python post/film.py --frames path/to/frames --audio build/sound/混音.wav
```

The finishing tool expects the complete numbered RGB16 PNG sequence, 1920 × 816. Add `--titles` to make both editions. Use locally licensed Chinese fonts. The released film used three consecutive Cycles passes, with shot-specific set visibility and an optional depth and motion-vector pass in BlenDLSS5. There is no frame interpolation. The preview command renders selected frames without motion blur or neural processing. It does not recreate the final grade or encode.

## 复核 · Verification

- 发布副本含 10,869 个对象、315 个材质、20 台相机和 9 张内嵌图像。按网格数据块计有 12,973,958 个面。工程压缩包解压后用 CPU 渲染了第 734 帧。
- 核对每个镜头的首、中、尾帧，共检查 60 组焦距和对焦距离。重建工程与发布副本以 640 × 272、6 采样对照渲染第 74、218、586、734、927、1038、1174、1388 帧。
- 重建版保留的两件隐藏旧香炉网格与原工程有 72 个面的总差异。两件在成片中均已替换。重建与原工程的可见镜头不依赖这两件旧网格。
- 在制作机上用源码重做了音轨。七份 WAV 的 SHA-256 与交付文件一致。不同平台、字体和编码器版本可能产生差异。

The packaged scene passed a fresh CPU render and all 60 sampled lens and focus checks. Eight comparison renders covered all three sets. Two hidden, superseded burner meshes account for a 72-face difference between the source rebuild and the original. Both use the replacement for photography. The seven WAV files matched the originals byte for byte on the production machine.
