#!/usr/bin/env python3
"""Develop the G7 X Mark III RAW example sources into web-size sRGB JPEGs.

The looks expect a Neutral-like sRGB rendering as input. Canon's own software
is not used: LibRaw (via rawpy) develops each RAW with the camera's white
balance and colour matrix into sRGB with an sRGB-like tone curve, then the
result is reduced to at most 1920 px on the longest edge. Metadata is not
copied, so no EXIF/GPS from the RAW files ends up in the JPEGs. The RAW files
stay local and are not committed or packaged.
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import re

import numpy as np
import rawpy
from PIL import Image, ImageCms

from stable_jpeg import save_jpeg

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "examples/source"
LONG_EDGE = 1920
QUALITY = 90

CAMERA = "Canon PowerShot G7 X Mark III"
# One entry per photo: RAW file, title, role (one "main", one "colour", the
# rest "gallery"), brighten (EV) and crop (centre fraction kept per side).
CONFIG = ROOT / "examples/photos.json"
RECORD = ROOT / "research/example-sources.json"
PARAMS = dict(use_camera_wb=True, output_color=rawpy.ColorSpace.sRGB, output_bps=16,
              gamma=(2.4, 12.92), no_auto_bright=False, auto_bright_thr=0.01,
              highlight_mode=rawpy.HighlightMode.Blend)


def photo_id(photo):
    """File and link name: IMG_9549.CR3 -> img-9549."""
    return re.sub(r"[^a-z0-9]+", "-", Path(photo["raw"]).stem.lower()).strip("-")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def adjust_exposure(rgb: np.ndarray, ev: float) -> np.ndarray:
    """Scale linear light by 2**ev, rolling highlights off smoothly instead of clipping."""
    v = rgb.astype(np.float64) / 65535
    lin = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4) * 2 ** ev
    knee = .8
    over = np.maximum(lin - knee, 0)
    lin = np.where(lin > knee, knee + (1 - knee) * over / (over + (1 - knee)), lin)
    v = np.where(lin <= .0031308, lin * 12.92, 1.055 * np.maximum(lin, 0) ** (1 / 2.4) - .055)
    return (v * 65535).clip(0, 65535)


def main():
    icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    records = []
    previous = {x["id"]: x for x in json.loads(RECORD.read_text())["images"]} if RECORD.exists() else {}
    for photo in json.loads(CONFIG.read_text(encoding="utf-8")):
        image_id, raw_name, title, role = photo_id(photo), photo["raw"], photo["title"], photo["role"]
        keep, ev = photo["crop"], photo["brighten"]
        raw_path, out = SOURCE / raw_name, SOURCE / f"{image_id}.jpg"
        old = previous.get(image_id)
        same = (old and out.exists() and old["output_sha256"] == sha(out)
                and (old["centre_crop_fraction"], old["exposure_adjustment_ev"]) == (keep, ev))
        # A checkout without the RAW files keeps using the committed JPEGs.
        if same and (not raw_path.exists() or old["raw_sha256"] == sha(raw_path)):
            records.append({**old, "name": title, "role": role})
            continue
        if not raw_path.exists():
            raise SystemExit(f"{raw_name} is needed in {SOURCE.relative_to(ROOT)} to develop {image_id}.jpg again")
        with rawpy.imread(str(raw_path)) as raw:
            rgb = raw.postprocess(**PARAMS)
        if ev:
            rgb = adjust_exposure(rgb, ev)
        image = Image.fromarray((rgb.astype(np.float64) / 257 + .5).clip(0, 255).astype(np.uint8))
        original = image.size
        if keep < 1:
            w, h = image.size
            dw, dh = round(w * (1 - keep) / 2), round(h * (1 - keep) / 2)
            image = image.crop((dw, dh, w - dw, h - dh))
        image.thumbnail((LONG_EDGE, LONG_EDGE), Image.Resampling.LANCZOS)
        save_jpeg(image, out, quality=QUALITY, optimize=True, icc_profile=icc)
        records.append({
            "id": image_id, "name": title, "role": role,
            "camera": CAMERA,
            "raw_file": raw_name, "raw_sha256": sha(raw_path),
            "raw_redistributed": False, "developed_dimensions": list(original), "centre_crop_fraction": keep,
            "exposure_adjustment_ev": ev,
            "path": str(out.relative_to(ROOT)), "output_dimensions": list(image.size),
            "output_sha256": sha(out), "output_bytes": out.stat().st_size,
        })
        print(out.name, image.size, f"{out.stat().st_size / 1e6:.1f} MB", flush=True)
    RECORD.write_text(json.dumps({
        "schema_version": 2,
        "purpose": "Identical-input comparisons of every look on G7 X Mark III RAW files.",
        "development": "LibRaw via rawpy: camera white balance and matrix, sRGB primaries, sRGB-like tone curve "
                       "(gamma 2.4, toe 12.92), automatic brightness with 1% highlight clipping, blended highlight "
                       f"recovery; reduced to {LONG_EDGE} px longest edge, JPEG quality {QUALITY}, embedded sRGB, "
                       "no metadata. Per-image exposure adjustments (exposure_adjustment_ev) are applied in linear light "
                       "with a soft highlight roll-off. Approximates a Neutral-like input; not Canon Picture Style Neutral.",
        "images": records,
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
