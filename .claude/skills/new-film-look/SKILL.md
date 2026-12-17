---
name: new-film-look
description: Create, rename, retune or remove a G7X Film Lab look (PF3 Picture Style + CUBE LUT) — from a Fotufilm stock, a datasheet, or a personal Picture Style grade. Use when asked for a new film profile/look/variant, or to rename/remove one.
---

# Creating a film look in G7X Film Lab

Read `CLAUDE.md` first for the pipeline, environment and rules. This is the
order of work that has proven fast and safe.

## 1. Decide the recipe

Pick the simplest one that answers the request:

| Goal | Recipe (keys in a `LOOKS` entry in `scripts/bake.py`) |
|---|---|
| New stock | Add the Fotufilm profile to `data/film-profiles/` and `research/film-sources.json`. Set `identity_share`, `black`, `white`. |
| Variant of a stock | `"stock": "<existing id>"`, plus a new `id`, `name`, `title` and `filename`. |
| Denser or lighter exposure placement | `midtone_gamma` (1 to 3), applied before the film model. |
| Keep the stock's own grey tint | `timing_strength` below 1. |
| Apply someone's Picture Style on top | `personal_grade: {"env": VAR, "sha256": ...}`. The style file stays outside the repo. |
| Stronger or stylised colour | `grade: {...}`: fixed Oklab creative grade with `midtones` (lightness gamma, below 1 brightens), `fade`, `saturation`, `hues` ([hue°, width°, chroma scale, hue turn°] bands) and `shadows`/`highlights` (a, b) tints. Prototype on the example photos against `examples/standard/` before baking. |

Always set `"sharpness": 5` and `"native_canon_validated": False`, and add
`extra_comments` describing the look for the CUBE header. Keep the title at
31 characters or fewer and the filename the look name with hyphens, such as `Portra-400+.PF3`.

Prototype before wiring anything: apply candidate settings to the example
renders in the scratchpad. Then show
a side-by-side image (source | existing | candidate) and measurements.

## 2. Check against a datasheet, when one exists

- For a datasheet, see `scripts/check_datasheet.py` (E-55 example).

## 3. Wire it in

1. Add or edit the entry in `LOOKS`.
2. Update the looks set in `scripts/validate.py` and the `looks == N`
   assertion in `scripts/package.py`.
3. For a rename or removal: delete the old `luts/`, `profiles/`,
   `examples/rendered/<id>/`, `research/shapers/` and
   `research/camera-fits/` files. Purge the old id from
   `research/bake-manifest.json`, `research/quality.json` and
   `research/example-renders.json`.

## 4. Build and render

```sh
.venv/bin/python scripts/bake.py --only <id>
.venv/bin/python scripts/fit_camera.py --only <id>
.venv/bin/python scripts/quality.py --only <id>
.venv/bin/python scripts/examples.py
```

Unchanged photos keep their files. Check the new look with pixel statistics or
one small contact sheet before going on; do not load full images into the chat.

## 5. Document

- **README:** table row, a `###` section with a link to the look on the example page, and the
  Sources table if a new reference was used. Update the look counts.
- **`docs/FILM_MODELS.md`:** the method, the settings table row,
  measurements and limits.
- **`docs/VALIDATION.md`, `docs/BUILD.md`, `docs/INSTALL.md`:** lists of
  natively unchecked looks, and re-bake commands.
- **`examples/source/CREDITS.md`, `docs/PF3_FORMAT.md`,
  `scripts/site.py`:** counts and the look's `SUMMARY` line, then run
  `scripts/site.py`.
- **`CHANGELOG.txt`:** the "unreleased" section.

State honestly what is measured and what is authored. Never name or link
private reference files.

## 6. Verify

Run the unit tests, `validate.py`, `check_docs.py` and `package.py`. All four
must pass. Do not commit unless asked.
