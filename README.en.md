# Dreaming of Qianlong · Golden Light

[简体中文](README.md)　·　**English**　　[Watch the one-minute film · 56 MB](https://github.com/wslguit/Dreaming-of-Qianlong/releases/download/v1.0.0/Dreaming.of.Qianlong.Light.mp4)　·　[All downloads](https://github.com/wslguit/Dreaming-of-Qianlong/releases/tag/v1.0.0)

[![Lanterns on the island of Haiyue Kaijin](docs/gallery/15-haiyue-kaijin.webp)](docs/gallery/15-haiyue-kaijin.webp)

Rain has lifted over Yuanmingyuan, the Old Summer Palace in Beijing. Twelve bronze animals mark the passage of time. Inside the study, a painted plum branch slides into focus. The camera rises over an incense burner and a cut carries its circular silhouette across the lake.

A one-minute interpretation of the Qing imperial gardens in Blender. Twenty camera moves, 1,440 frames and an original soundscape. The layouts, ornaments, waterworks and interiors include artistic conjecture.

## Downloads

| Edition | Contents |
| --- | --- |
| [Lightweight source](https://github.com/wslguit/Dreaming-of-Qianlong/archive/refs/tags/v1.0.0.zip) | Rebuild the scene with Python and Blender. The ten CC0 images are fetched separately. |
| [Editable scene · 412 MB](https://github.com/wslguit/Dreaming-of-Qianlong/releases/download/v1.0.0/Dreaming.of.Qianlong.Blender.zip) | Ready to open offline. All 20 camera moves and nine packed images. |
| [Titled · 154 MB](https://github.com/wslguit/Dreaming-of-Qianlong/releases/download/v1.0.0/Dreaming.of.Qianlong.mp4) · [Clean · 158 MB](https://github.com/wslguit/Dreaming-of-Qianlong/releases/download/v1.0.0/Dreaming.of.Qianlong.Clean.mp4) | 60 s · 24 fps · 1080p H.264 · 48 kHz stereo |
| [Fifteen 4K stills · 141 MB](https://github.com/wslguit/Dreaming-of-Qianlong/releases/download/v1.0.0/Dreaming.of.Qianlong.Stills.4K.zip) | Separate open-gate Cycles renders, 3840 × 2160 PNG |
| [Sound · 60 MB](https://github.com/wslguit/Dreaming-of-Qianlong/releases/download/v1.0.0/Dreaming.of.Qianlong.Audio.zip) | Five synchronized stems, premaster and 24-bit stereo master |

[Gallery and shot list](docs/film.md) · [Build and verification](docs/build.md) · [Provenance and rights](THIRD_PARTY.md) · [SHA-256](manifests/SHA256SUMS.txt)

## Water clock

[![Haiyantang beyond the fountain](docs/gallery/01-haiyantang.webp)](docs/gallery/01-haiyantang.webp)

<p>
<a href="docs/gallery/03-tiger.webp"><img src="docs/gallery/03-tiger.webp" width="49%" alt="The bronze tiger"></a>
<a href="docs/gallery/04-dragon.webp"><img src="docs/gallery/04-dragon.webp" width="49%" alt="A pair of dragon horns"></a>
</p>

The camera lifts from the wet courtyard to the façade of Haiyantang. Each portrait begins with a [different head profile](src/garden/dream/rain/gold/casting.py). Whiskers and horns follow the surface. The fountain streams meet the newly shaped mouths.

## Through the lattice

[![Books and a lamp in the study](docs/gallery/07-study.webp)](docs/gallery/07-study.webp)

<p>
<a href="docs/gallery/08-teapot.webp"><img src="docs/gallery/08-teapot.webp" width="49%" alt="A branch of plum blossom on celadon glaze"></a>
<a href="docs/gallery/10-incense.webp"><img src="docs/gallery/10-incense.webp" width="49%" alt="An enamelled bronze incense burner"></a>
</p>

A pool of lamplight on the desk draws the eye to a [painted teapot](src/garden/dream/rain/gold/desk/tea.py). Incense threads through the [openwork lid](src/garden/dream/rain/gold/desk/firebird.py). At 39 seconds the round roof of Haiyue Kaijin takes its place.

## Crossing the lake

[![The barge crosses a path of light behind the lotus leaves](docs/gallery/13-lotus.webp)](docs/gallery/13-lotus.webp)

The camera drops between [lotus leaves](src/garden/dream/rain/gold/lake/lotus.py). A boat crosses close enough to hear the wood creak. In the last eight seconds the camera draws back from the water and the island lights take over.

## Open or rebuild

Unzip the editable scene and open `Yuanmingyuan.blend` in Blender 5.2.1 LTS. Press Numpad 0 for camera view. Try frames 74, 734 and 1174.

To rebuild from source, use Python 3.12 with Blender on PATH or set `BLENDER` to its executable. Run from the repository root.

```sh
python tools/build.py assets
python tools/build.py build
python tools/build.py preview --frame 74 734 1174
```

The film uses a 1920 × 816 active picture inside a 1920 × 1080 frame. The separate UHD stills show more above and below that crop. Final grading, lettering and audio are external. Stock Cycles previews run without the optional neural finishing pass.

Published by [wslguit](https://github.com/wslguit) · [Credits and usage](THIRD_PARTY.md)
