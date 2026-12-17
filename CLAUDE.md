# G7X Film Lab: working notes

Canon G7 X Mark III Picture Styles (PF3) and sRGB LUTs (CUBE) baked from the
Fotufilm spectral film model. Fork of `Nielk74/g7x-film-lab`; `origin` is
`verbalius/g7x-film-lab`. To add or change a look, follow the
`new-film-look` skill in `.claude/skills/new-film-look/SKILL.md`.

## Pipeline

1. `scripts/bake.py`: the `LOOKS` list is the registry. For each look it
   samples the film model through the display shaper, applies `finish()`
   (neutral timing, then an optional personal grade) and writes `luts/<id>.cube` (65³) and `profiles/<FILE>.PF3`
   (33³, 12-bit). It also writes `research/shapers/<id>.json` and
   `research/bake-manifest.json`. The "+" looks (`<stock>plus`, name ending in "+",
   `stock` set to the plain look's stock) carry a `grade` dict: a fixed Oklab creative grade (`creative_grade` in `adaptation.py`) applied
   after timing.
2. `scripts/fit_camera.py`: fits the PF3's parametric DPP preview fields.
   Writes `research/camera-fits/<id>.json`.
3. `scripts/quality.py`: compares each LUT with the direct model on 8192
   random points, plus permutation and grey checks. Writes
   `research/quality.json`.
4. `scripts/fit_standard.py` (only when the baseline changes): fits the
   Canon Standard comparison table from the local DPReview ISO 125 Standard
   CR3 and writes `research/standard-baseline.json`. `examples.py` uses it
   for the "before" images in `examples/standard/` and the site.
5. `scripts/examples.py`: renders 7 photos per look into
   `examples/rendered/<id>/`.
6. `scripts/site.py`: regenerates `index.html`, the example page (GitHub Pages
   and offline). It holds each look's one-line `SUMMARY`.
7. Checks:
   ```sh
   .venv/bin/python -m unittest discover -s tests
   .venv/bin/python scripts/validate.py
   .venv/bin/python scripts/check_docs.py
   .venv/bin/python scripts/package.py
   ```

`bake.py`, `fit_camera.py` and `quality.py` accept `--only <id>`, which can be
repeated. With `--only`, records of other looks are kept, sorted by `LOOKS`
order. Before renaming or removing a look id, purge it from
`research/bake-manifest.json`, `research/quality.json` (`looks`) and
`research/example-renders.json` (`renders`). Otherwise sorting fails on the
missing id.

## Environment

- Python: `.venv/bin/python`. Packages include colour-science, rawpy, scipy,
  pymupdf and Pillow.
- Engine: `tools/FilmBake/.build/release/film-bake`. Build it with
  `HALIDE_ROOT=.cache/halide-dl/Halide-21.0.0-arm-64-osx swift build -c release --package-path tools/FilmBake`.
  Fotufilm is pinned at `3a789c436716c902654f248166ebb4f580611146` and
  checked out in `.cache/fotufilm-engine`.
- PF3 decoding uses the `resources/neutral-calibration.pf3` calibration:
  `parse_profile(raw, calibrate_identity(...))`, then `.lut_array()`,
  `.controls`, `.base_style` and `.title`.
- `gh` is not installed.

## Rules and constraints

- **PF3 limits:** titles are 1 to 31 printable ASCII characters. Filenames
  are the look name with hyphens (`Portra-400+.PF3`), the owner's preference. `build_profile` only supports the
  Neutral base (`0x84`); every look expects Canon Neutral as camera input.
- **Counts:** the looks set in `scripts/validate.py` and the `looks == N`
  assertion in `scripts/package.py` must change whenever a look is added or
  removed. Validation expects one render per look per example source. Doc counts ("fifteen
  looks") live in README, `docs/*`, `examples/source/CREDITS.md`
  and `scripts/site.py`.
- **Example sources:** `scripts/update_photos.py` is the one command for
  photos: it adds new `IMG_1234.CR3` files from `examples/source/`
  (git-ignored, never packaged), drops removed ones, and rebuilds renders,
  credits and site. Titles, order, roles (`main`, `colour`,
  `gallery`), brightening and crop are in `examples/photos.json`. User
  instructions: `docs/ADD_PHOTOS.md`. Do not type photo counts or scene
  names into docs. Renders are 1920 px (`RENDER_EDGE`).
  Use only the owner's own photos as examples; other RAWs in that folder
  (Photography Life samples, 273A6915) must not be published.
- **Checking images:** do not load full renders or sheets into the chat. Use
  pixel statistics or one small contact sheet.
- **Example re-renders:** `save_jpeg` in `scripts/stable_jpeg.py` keeps a
  file whose pixels did not change, so unchanged photos cause no git churn.
- **Native receipts:** the original five looks have Canon native receipts.
  Looks marked `native_canon_validated: False` must not appear in them.
  `native_receipt_pf3_sha256` covers the sharpness-0 versions.
- **Sharpness:** every PF3 uses sharpness 5, fineness 2, threshold 4, the
  owner's preference (`"sharpness": 5` in `LOOKS`).
- **Never commit or redistribute reference material:** the DPReview G7 X III CR3, the E-55 PDF, published Kodachrome scans,
  or the owner's personal Picture Style. Record only SHA-256 hashes and derived measurements in
  `research/`.
- **Owner preferences:** ask before touching user-added files (for example
  `examples/source/flowers.jpg`, `IMG_9367.CR3`). Downloads need explicit
  approval. Commit only when asked.

## What was learned

- Kodachrome 64 is a reversal stock: white is capped near 0.93 by the clear
  base, so `white` is 0.920. Tone share (`identity_share`) changes contrast
  but barely changes colour. Exposure placement before the model
  (`midtone_gamma`) does change colour density.
- Published film scans are enhanced; a v2 tuned to them was removed.
- The owner wants Kodachrome made like the other looks: no chart matching,
  no ColorChecker references, no engine-only mode. A slide-fitted Vintage
  look (K64V) was built and then removed at the owner's request.
- Hue-selective grades, such as personal Picture Styles, cannot be
  approximated by curves plus a matrix. Apply the dense table itself via
  `personal_grade`.
