# Dreaming of Qianlong · Procedural Yuanmingyuan

[简体中文](README.md)　·　**English**　　[Source ZIP · 1.4 MB](https://github.com/wslguit/Dreaming-of-Qianlong/archive/refs/heads/main.zip)　·　[Original film · 154 MB](https://github.com/wslguit/Dreaming-of-Qianlong/releases/download/v1.0.0/Dreaming.of.Qianlong.mp4)　·　[Light · 56 MB](https://github.com/wslguit/Dreaming-of-Qianlong/releases/download/v1.0.0/Dreaming.of.Qianlong.Light.mp4)　·　[MIT](LICENSE)

Build a miniature journey through the imperial gardens of Yuanmingyuan from an empty Blender scene. Python generates the architecture, waterworks, tea table, barge and camera moves. No prebuilt .blend is required.

[![Lanterns on the island of Haiyue Kaijin](docs/gallery/15-haiyue-kaijin.webp)](docs/gallery/15-haiyue-kaijin.webp)

Rain has lifted over Yuanmingyuan, the Old Summer Palace in Beijing. Twelve bronze animals mark the passage of time. Inside the study, a painted plum branch slides into focus. The camera rises over an incense burner and a cut carries its circular silhouette across the lake.

A one-minute interpretation of the Qing imperial gardens in Blender. Twenty camera moves, 1,440 frames and an original soundscape. The layouts, ornaments, waterworks and interiors include artistic conjecture.

## Build the garden

Use Python 3.12 and Blender 5.2.1 LTS. Set BLENDER to its executable if Blender is not on PATH. From a source ZIP, start with the last three commands in the extracted directory.

~~~sh
git clone https://github.com/wslguit/Dreaming-of-Qianlong.git
cd Dreaming-of-Qianlong
python tools/build.py assets
python tools/build.py build
python tools/build.py preview --frame 74 734 1174
~~~

The assets command verifies approximately 74 MB of CC0 textures. The 19-stage build produces **build/Yuanmingyuan.blend**, reopens it and verifies camera timing and packed images. Sample renders appear in **build/preview/**. The source archive includes camera data, music synthesis, finishing code and a WebP gallery. Large render caches and built scenes stay local.

[Build guide](docs/build.md) · [Shot list and gallery](docs/film.md) · [Garden plan](src/garden/main.py) · [Camera moves](src/garden/dream/rain/gold/lens.py) · [Score](sound/score.py) · [Credits](THIRD_PARTY.md)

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

## Explore the result

Open the generated file and press Numpad 0. Scrub to frames 74, 734 and 1174 for the fountain, a tea setting and the painted boat. The reference rebuild contains 10,869 objects, 315 materials and 20 animated cameras. The 60-second film has 1,440 frames at 24 fps. The active frame is 1920 × 816 within a 1920 × 1080 presentation.

Original code and documentation text are available under the [MIT License](LICENSE). Poly Haven assets are CC0. See [credits and usage](THIRD_PARTY.md) for the rendered media and other material.
