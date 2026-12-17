#!/usr/bin/env python3
"""Add, change or remove example photos and rebuild the page in one step.

Put your G7 X Mark III RAW files (IMG_1234.CR3) in examples/source and run:

    .venv/bin/python scripts/update_photos.py

Titles, order, brightness and crop live in examples/photos.json.
Instructions: docs/ADD_PHOTOS.md
"""
from __future__ import annotations
import io
import json
from pathlib import Path
import re

import numpy as np
import rawpy
from PIL import Image, ImageOps

import check_docs
import develop_examples
import examples
import validate
from develop_examples import CONFIG, PARAMS, ROOT, SOURCE, photo_id

CAMERA = "PowerShot G7 X Mark III"
OWN_NAME = re.compile(r"IMG_\d{4}", re.IGNORECASE)
RAW_SUFFIXES = {".cr3", ".cr2", ".dng"}
CREDITS = ROOT / "examples/source/CREDITS.md"
START, END = "<!-- photos:start -->", "<!-- photos:end -->"


def load_page_generator():
    """Load scripts/site.py by path: its name is also a standard library module."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("page_generator", ROOT / "scripts/site.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def suggested_brightening(ours: float, camera: float) -> float:
    """EV that lifts a dark development towards 0.40, never past the camera's own JPEG.

    LibRaw has no Auto Lighting Optimizer, so backlit scenes come out darker
    than in camera. Both arguments are median encoded brightness (0 to 1).
    """
    target = min(.40, camera)
    if ours >= .35 or ours <= 0 or target <= ours:
        return 0
    linear = lambda v: ((v + .055) / 1.055) ** 2.4 if v > .04045 else v / 12.92
    return float(min(1.5, round(np.log2(linear(target) / linear(ours)) * 4) / 4))


def inspect(path: Path):
    """Return (camera model, suggested settings) for one RAW file."""
    with rawpy.imread(str(path)) as raw:
        preview = Image.open(io.BytesIO(raw.extract_thumb().data))
        exif = preview.getexif()
        model = str(exif.get(272, "")).strip()
        if CAMERA not in model:
            return model, {}
        focal = float(exif.get_ifd(0x8769).get(37386) or 99)
        ours = raw.postprocess(half_size=True, **PARAMS) / 65535
    grey = ours @ np.array([.299, .587, .114])
    camera = np.asarray(ImageOps.exif_transpose(preview).convert("L")) / 255
    return model, {"brighten": suggested_brightening(float(np.median(grey)), float(np.median(camera))),
                   # LibRaw has no lens correction; the widest zoom has black corners.
                   "crop": .72 if focal < 10 else 1.0}


def update_list(photos):
    """Drop removed photos, append new RAW files and keep the main and colour roles filled."""
    kept = []
    for photo in photos:
        if (SOURCE / photo["raw"]).exists() or (SOURCE / f"{photo_id(photo)}.jpg").exists():
            kept.append(photo)
        else:
            print(f"- Removed {photo['title']} ({photo['raw']} and its JPEG are gone)")
    known = {p["raw"].lower() for p in kept}
    for path in sorted(SOURCE.iterdir()):
        if path.suffix.lower() not in RAW_SUFFIXES or path.name.lower() in known:
            continue
        if not OWN_NAME.fullmatch(path.stem):
            print(f"  Skipped {path.name}: only IMG_1234.CR3 names are added, so other people's samples stay out")
            continue
        try:
            model, settings = inspect(path)
        except (rawpy.LibRawError, OSError, ValueError) as error:
            print(f"  Skipped {path.name}: cannot read it ({error})")
            continue
        if not settings:
            print(f"  Skipped {path.name}: taken with {model or 'an unknown camera'}, not a G7 X Mark III")
            continue
        title = "Photo " + path.stem[-4:]
        kept.append({"raw": path.name, "title": title, "role": "gallery", **settings})
        print(f'+ Added {path.name} as "{title}" (brighten {settings["brighten"]:+g} EV, crop {settings["crop"]:g})')
    if len(kept) < 2:
        raise SystemExit("At least two photos are needed: the page opens with a main and a colour scene.")
    for role in ("main", "colour"):
        holders = [p for p in kept if p["role"] == role]
        for extra in holders[1:]:
            extra["role"] = "gallery"
        if not holders:
            chosen = next(p for p in kept if p["role"] == "gallery")
            chosen["role"] = role
            print(f"  {chosen['title']} is now the {role} scene")
    return kept


def write_list(photos):
    CONFIG.write_text("[\n" + ",\n".join("  " + json.dumps(p, ensure_ascii=False) for p in photos) + "\n]\n",
                      encoding="utf-8")


def remove_outputs(photo_ids):
    for name in photo_ids:
        for path in [SOURCE / f"{name}.jpg", ROOT / f"examples/standard/{name}.jpg",
                     *(ROOT / "examples/rendered").glob(f"*/{name}.jpg")]:
            path.unlink(missing_ok=True)


def write_credits(photos):
    lines = []
    for p in photos:
        notes = [{"main": "main comparison scene", "colour": "colour comparison scene"}.get(p["role"])]
        notes += [f"brightened {p['brighten']:+g} EV" if p["brighten"] else None,
                  "centre crop" if p["crop"] < 1 else None]
        notes = ", ".join(n for n in notes if n)
        lines.append(f"- `{photo_id(p)}.jpg`: {p['title']}" + (f" ({notes})" if notes else ""))
    text = CREDITS.read_text(encoding="utf-8")
    head, rest = text.split(START)
    CREDITS.write_text(head + START + "\n" + "\n".join(lines) + "\n" + END + rest.split(END)[1], encoding="utf-8")


def main():
    record = ROOT / "research/example-sources.json"
    before = {x["id"] for x in json.loads(record.read_text())["images"]}
    photos = update_list(json.loads(CONFIG.read_text(encoding="utf-8")))
    write_list(photos)
    develop_examples.main()
    remove_outputs(before - {photo_id(p) for p in photos})
    print("Rendering every look; this takes a moment.", flush=True)
    examples.main()
    write_credits(photos)
    load_page_generator().main()
    validate.validate()
    check_docs.check()
    print(f"\nDone: {len(photos)} photos. Open index.html to check the page, then commit and push to publish it.")
    if any(p["title"].startswith("Photo ") for p in photos):
        print("New photos have placeholder titles. Edit examples/photos.json and run this again to name them.")


if __name__ == "__main__":
    main()
