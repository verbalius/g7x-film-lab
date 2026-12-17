# G7X Film Lab

**Fifteen film-inspired looks for the Canon G7 X Mark III**, as ready-made Picture Styles and sRGB LUTs: seven film-stock looks, one false-colour infrared look and seven stronger, graded "+" versions. Includes installation instructions, photo comparisons for every look, and reproducible source.

[**Download the ready-to-use pack**](https://github.com/verbalius/g7x-film-lab/releases) · [Install instructions](docs/INSTALL.md) · [Validation](docs/VALIDATION.md) · [Model and data sources](docs/FILM_MODELS.md)

**See the examples:** compare every look with Canon Standard, or with another look, on the [**example page**](https://verbalius.github.io/g7x-film-lab/). Offline, open `index.html` from the downloaded pack or a copy of this repository.

The original five camera files pass Canon’s actual parser and its G7 X III model compiler offline, and those five and Kodachrome 64 open and work in Canon Picture Style Editor. The looks model published film responses with an explicit display-input adaptation; matching a particular Portra scan still requires a controlled film/camera comparison. Grain and halation are not carried by a color LUT.

## Install without building anything

1. Download and extract the [release ZIP](https://github.com/verbalius/g7x-film-lab/releases). Double-click **index.html** to compare the looks offline, or use the [online page](https://verbalius.github.io/g7x-film-lab/).
2. Install Canon’s **Picture Style File Registration Tool**: [Mac](https://sg.canon/en/support/0200746802) or [Windows](https://sg.canon/en/support/0200746702).
3. Connect the G7 X III over a USB-C data cable in **P** mode. Select the camera, choose a **User Def.** slot, browse to one of the ready-made files in `profiles`, and click **Register**.
4. Select that User Def. Picture Style on camera. Try RAW + JPEG and fixed white balance for the first comparison.

The camera stores **three** user styles at once; choose any three of the fifteen. Suggested first set: Portra 400, Gold 200, Tri-X 400. No Python or source build is needed. Canon’s Mac registration-tool page lists macOS 13–15. On macOS 27.3 Canon's installer crashes, but the tool itself installs by hand and registers looks over USB; see [the workaround](docs/INSTALL.md#if-canons-mac-installer-crashes). See [the complete guide](docs/INSTALL.md) for labels, restore/swap guidance and troubleshooting.

## The looks

Each measured look keeps the film model's response close to a neutral rendition. Its **+** version keeps more of the film's own contrast and colour cast and adds a fixed creative grade, for a clearly visible film look. Infrared Color is a creative false-colour look rather than a model of a named film.

| Look | Intended rendering | Camera file | Desktop LUT |
| --- | --- | --- | --- |
| Kodachrome 64 inspired | Slide-film contrast, deep blacks and dense, saturated reds | [Kodachrome-64.PF3](profiles/Kodachrome-64.PF3) | [kodachrome64.cube](luts/kodachrome64.cube) |
| Kodachrome 64+ | Brighter, with rich reds, deep blues and warm highlights | [Kodachrome-64+.PF3](profiles/Kodachrome-64+.PF3) | [kodachrome64plus.cube](luts/kodachrome64plus.cube) |
| Kodak Portra 400 inspired | Restrained portrait contrast, natural skin and open highlights | [Portra-400.PF3](profiles/Portra-400.PF3) | [portra400.cube](luts/portra400.cube) |
| Kodak Portra 400+ | Warm, creamy highlights, soft shadows and softened greens | [Portra-400+.PF3](profiles/Portra-400+.PF3) | [portra400plus.cube](luts/portra400plus.cube) |
| Kodak Gold 200 inspired | Warm color separation and a familiar everyday negative feel | [Gold-200.PF3](profiles/Gold-200.PF3) | [gold200.cube](luts/gold200.cube) |
| Kodak Gold 200+ | Sunny golden cast, richer yellows and softer blues | [Gold-200+.PF3](profiles/Gold-200+.PF3) | [gold200plus.cube](luts/gold200plus.cube) |
| Kodak Ektar 100 inspired | More color and contrast, with soft gamut containment | [Ektar-100.PF3](profiles/Ektar-100.PF3) | [ektar100.cube](luts/ektar100.cube) |
| Kodak Ektar 100+ | More contrast, rich reds and blues, cool shadows | [Ektar-100+.PF3](profiles/Ektar-100+.PF3) | [ektar100plus.cube](luts/ektar100plus.cube) |
| Fujifilm Pro 400H inspired | Gentler tone and distinct color relationships, neutrally timed | [Pro-400H.PF3](profiles/Pro-400H.PF3) | [pro400h.cube](luts/pro400h.cube) |
| Fujifilm Pro 400H+ | Airy pastels with cool mint shadows | [Pro-400H+.PF3](profiles/Pro-400H+.PF3) | [pro400hplus.cube](luts/pro400hplus.cube) |
| Kodak Tri-X 400 inspired | Panchromatic black and white, referenced to D-76 development | [Tri-X-400.PF3](profiles/Tri-X-400.PF3) | [trix400.cube](luts/trix400.cube) |
| Ilford HP5 Plus inspired | Softer black and white than Tri-X, with darker reds and lighter blues | [HP5-Plus.PF3](profiles/HP5-Plus.PF3) | [hp5plus400.cube](luts/hp5plus400.cube) |
| Ilford HP5 Plus+ | Punchier black and white: deeper blacks and brighter highlights | [HP5-Plus+.PF3](profiles/HP5-Plus+.PF3) | [hp5plus400plus.cube](luts/hp5plus400plus.cube) |
| Infrared Color | False colour: green and autumn foliage turns red, blues turn teal | [Infrared-Color.PF3](profiles/Infrared-Color.PF3) | [infraredcolor.cube](luts/infraredcolor.cube) |
| Infrared Color+ | Stronger false colour: vivid red foliage, blue-teal skies and more contrast | [Infrared-Color+.PF3](profiles/Infrared-Color+.PF3) | [infraredcolorplus.cube](luts/infraredcolorplus.cube) |

The `.cube` files are 65³ **encoded SDR sRGB → sRGB**, range 0–1. They are not log conversion LUTs. Develop RAW or convert log/HDR into the declared input space first. The PF3 camera tables sample the same look at Canon’s 33³ / 12-bit representation. The file also contains an approximate parametric representation for Canon desktop preview; that preview is separately measured and can differ from the full table.

## Examples of every LUT

The [example page](https://verbalius.github.io/g7x-film-lab/) (`index.html` offline) compares what the camera shows by default, **Canon Standard**, with the exact released desktop LUT, on every example photo. The links below open it at each look. All sources are G7 X Mark III RAW files developed neutrally with LibRaw (camera white balance, sRGB, no style) and reduced to 1920 px (Full HD). Each look is applied to that neutral development, as the camera applies the Picture Style to its Neutral rendering. The Standard side is the same development through a colour table fitted to the camera's own Standard JPEG of a DPReview studio RAW ([fit](research/standard-baseline.json)). They are digital previews, not film scans or out-of-camera JPEGs. To add your own, see [Adding example photos](docs/ADD_PHOTOS.md). [Photo credits](examples/source/CREDITS.md).

### Kodachrome 64

[Compare with Canon Standard](https://verbalius.github.io/g7x-film-lab/#left=original&right=kodachrome64)

Kodachrome 64 is a slide film viewed directly, so it keeps more of the stock's own contrast than the negative looks, and its whites stop at the film base. Its PF3 loads and works in Canon Picture Style Editor. Its curves were checked against Kodak's E-55 datasheet: [datasheet comparison](research/kodachrome64-datasheet-check.json).

### Kodachrome 64+

[Compare with Canon Standard](https://verbalius.github.io/g7x-film-lab/#left=original&right=kodachrome64plus)

Same stock, keeping more of the slide film's contrast and cast, with brighter midtones, rich reds, deep blues and warm highlights. Its PF3 has not been checked with native Canon software.

### Portra 400

[Compare with Canon Standard](https://verbalius.github.io/g7x-film-lab/#left=original&right=portra400)

### Portra 400+

[Compare with Canon Standard](https://verbalius.github.io/g7x-film-lab/#left=original&right=portra400plus)

Warm, creamy highlights, soft shadows, natural skin and softened greens. Its PF3 has not been checked with native Canon software.

### Gold 200

[Compare with Canon Standard](https://verbalius.github.io/g7x-film-lab/#left=original&right=gold200)

### Gold 200+

[Compare with Canon Standard](https://verbalius.github.io/g7x-film-lab/#left=original&right=gold200plus)

Sunny golden warmth through the whole tone range, richer yellows and softer blues. Its PF3 has not been checked with native Canon software.

### Ektar 100

[Compare with Canon Standard](https://verbalius.github.io/g7x-film-lab/#left=original&right=ektar100)

### Ektar 100+

[Compare with Canon Standard](https://verbalius.github.io/g7x-film-lab/#left=original&right=ektar100plus)

Ektar's vivid colour with more contrast, slightly richer reds and blues, and cool shadows. Its PF3 has not been checked with native Canon software.

### Pro 400H

[Compare with Canon Standard](https://verbalius.github.io/g7x-film-lab/#left=original&right=pro400h)

### Pro 400H+

[Compare with Canon Standard](https://verbalius.github.io/g7x-film-lab/#left=original&right=pro400hplus)

Airy, bright pastels with mint greens and cool shadows. Its PF3 has not been checked with native Canon software.

### Tri-X 400

[Compare with Canon Standard](https://verbalius.github.io/g7x-film-lab/#left=original&right=trix400)

### HP5 Plus

[Compare with Canon Standard](https://verbalius.github.io/g7x-film-lab/#left=original&right=hp5plus400)

Ilford's 400-speed black and white film, from its ILFOTEC HC 1+31 development data. It has gentler contrast than the Tri-X look and renders reds and yellows darker and blues lighter. Its PF3 has not been checked with native Canon software.

### HP5 Plus+

[Compare with Canon Standard](https://verbalius.github.io/g7x-film-lab/#left=original&right=hp5plus400plus)

Same stock with most of the film's own contrast: deeper blacks, brighter highlights and slightly lifted midtones. It stays pure black and white. Its PF3 has not been checked with native Canon software.

### Infrared Color

[Compare with Canon Standard](https://verbalius.github.io/g7x-film-lab/#left=original&right=infraredcolor)

A false-colour look in the style of colour infrared slide film, from Fotufilm's creative `infraredcolor` stock. Green and autumn foliage turns red, reds turn orange and blues turn teal. The camera records no infrared light, so this is worked out from visible colour alone: a green wall turns red just as a leaf does, and bluish-green leaves change least. Its PF3 has not been checked with native Canon software.

### Infrared Color+

[Compare with Canon Standard](https://verbalius.github.io/g7x-film-lab/#left=original&right=infraredcolorplus)

More contrast, vivid red foliage and bluer teals. The same limit applies: it works from visible colour, not infrared. Its PF3 has not been checked with native Canon software.

All fifteen PF3s set camera **sharpness strength 5** (fineness 2, threshold 4). Sharpness is applied by the camera and is not part of the desktop LUTs; adjust it on camera if you prefer. Canon's native checks of the original five were run on versions at strength 0 that are otherwise byte-identical; see [Validation](docs/VALIDATION.md).

## How much of this is measured?

Film behavior starts with Fotufilm’s manufacturer-data-based profiles: spectral sensitivity, characteristic density curves and modeled dye behavior. The build uses a fixed 5500 K virtual light, fixed print placement, and no scene metering. An extended gray-ramp inverse adapts the model to already rendered digital inputs; fixed neutral timing and soft gamut compression prevent strong crossover tints and hard color-channel clipping. The + looks keep part of the stock's cast and end with a fixed creative grade in Oklab: brightness, a slight black lift, saturation, hue-specific shifts and shadow/highlight tints, the same for every photo. These finishing choices are authored and disclosed, not additional manufacturer measurements.

The retained [quality report](research/quality.json) measures interpolation against that specified numerical model. Canon parser/readback, native desktop rendering, and model-specific camera compilation are separate gates. None is a measurement of accuracy against physical Portra rolls. [Validation details](docs/VALIDATION.md).

## Optional desktop preview command

Run this from a source checkout of the repository:

```sh
python3 -m pip install .
g7x-film input.jpg --lut luts/portra400.cube --output portra-preview.jpg
```

The command converts an embedded color profile to sRGB, applies the LUT once, and refuses to overwrite the original or an existing output. It does not connect to the camera.

## Build and research

[Rebuild instructions](docs/BUILD.md) explain the pinned Fotufilm model, optional Swift/Halide baker, deterministic PF3 generation, numerical checks and release packaging. Prebuilt profiles, an original mathematical identity calibration asset and source data are included; no Canon software, firmware, private reference profiles or fixed cipher-key arrays are redistributed.

## Sources and references

This repository is a fork of [Nielk74/g7x-film-lab](https://github.com/Nielk74/g7x-film-lab), published at [verbalius/g7x-film-lab](https://github.com/verbalius/g7x-film-lab). The fork adds the Kodachrome 64, HP5 Plus and Infrared Color looks, the graded + looks, Canon Standard comparisons, new example photographs, a comparison website and camera sharpness 5.

| Source | Used for | In this repository |
|---|---|---|
| [Fotufilm engine](https://github.com/DhaliwalX/fotufilm-engine/tree/3a789c436716c902654f248166ebb4f580611146), MUAStudio Inc., revision `3a789c4` | Spectral film model and all eight stock profiles, including [Kodachrome 64](https://github.com/DhaliwalX/fotufilm-engine/blob/3a789c436716c902654f248166ebb4f580611146/Sources/FotufilmCore/Stocks/kodachrome64.json) | Profile data under `data/film-profiles`, CC BY-SA 4.0 |
| Kodak manufacturer datasheets, including Kodachrome E-55 (June 2009) | Characteristic and spectral data digitised by Fotufilm; E-55 curves re-checked here | Not redistributed; [datasheet check](research/kodachrome64-datasheet-check.json) and [film sources](research/film-sources.json) |
| DPReview studio-scene RAW at ISO 125, shot in Standard (CR3) | Fitting the Canon Standard comparison baseline from its embedded camera JPEG | RAW not redistributed; only the fitted table and its hash: [standard baseline](research/standard-baseline.json) |
| [Style Studio format research](https://github.com/LvClFER/Lut-to-Canon-Picture-Style) | Understanding the PF3 container | Independent implementation; nothing vendored |
| [spektrafilm](https://github.com/andreavolpato/spektrafilm/tree/3bb2c2d2801ff68b92019cf1dbcbb133d60832bc) | Comparison reference model | Not vendored |
| [Halide 21.0.0](https://github.com/halide/Halide/releases/tag/v21.0.0), LibRaw via rawpy, numpy, SciPy, Pillow, PyMuPDF | Bake engine build, RAW development, fitting, datasheet reading | Build and research dependencies |
| Example photographs (G7 X Mark III RAW) | Before/after comparisons | Developed JPEGs only; [photo credits](examples/source/CREDITS.md) |

## Credits and licenses

Film modeling uses **Fotufilm**, Copyright 2026 MUAStudio Inc., [fotufilm.com](https://fotufilm.com), pinned at `3a789c436716c902654f248166ebb4f580611146`. Film profile data and derived LUT/PF3 assets are **CC BY-SA 4.0**; project code is **MIT**. [Data license and modifications](DATA-LICENSE.md) · [Photo credits](examples/source/CREDITS.md).

The independent PF3 implementation was informed by the [Style Studio format research](https://github.com/LvClFER/Lut-to-Canon-Picture-Style); its source and profile files are not vendored. This project is not affiliated with Canon, Kodak, Fujifilm, Ilford or Fotufilm.
