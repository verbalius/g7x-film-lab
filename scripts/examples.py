#!/usr/bin/env python3
"""Render licensed photographs through the exact released CUBE files."""
from pathlib import Path
import json
import hashlib
import sys
import numpy as np
from PIL import Image, ImageCms

ROOT = Path(__file__).resolve().parents[1]
RENDER_EDGE = 1920
sys.path.insert(0, str(ROOT / "src"))
from g7xfilm.cli import load_srgb, apply_image
from g7xfilm.lut import LUT, read_cube
from stable_jpeg import save_jpeg


def main():
    manifest = json.loads((ROOT / "research/bake-manifest.json").read_text())
    sources = json.loads((ROOT / "research/example-sources.json").read_text())["images"]
    icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    rows, source_images = [], {}
    for item in sources:
        image = load_srgb(ROOT / item["path"]).convert("RGB")
        # Rendered examples are web previews: at most RENDER_EDGE px.
        image.thumbnail((RENDER_EDGE, RENDER_EDGE), Image.Resampling.LANCZOS)
        source_images[item["id"]] = image
    # "Before" images: the same sources through the fitted Canon Standard
    # baseline (scripts/fit_standard.py), i.e. what the camera shows by default.
    standard = json.loads((ROOT / "research/standard-baseline.json").read_text())
    standard_lut = LUT("Canon Standard baseline", np.asarray(standard["table_rgb_r_outer"]))
    baseline = []
    (ROOT / "examples/standard").mkdir(parents=True, exist_ok=True)
    for name, image in source_images.items():
        out = apply_image(image, standard_lut)
        target = ROOT / "examples/standard" / (name + ".jpg")
        save_jpeg(out, target, quality=88, optimize=True, icc_profile=icc)
        baseline.append({"source": name, "output": str(target.relative_to(ROOT)),
                         "sha256": hashlib.sha256(target.read_bytes()).hexdigest()})
    for look in manifest["looks"]:
        lut = read_cube(ROOT / look["cube"])
        folder = ROOT / "examples/rendered" / look["id"]
        folder.mkdir(parents=True, exist_ok=True)
        for name, image in source_images.items():
            out = apply_image(image, lut)
            target = folder / (name + ".jpg")
            save_jpeg(out, target, quality=88, optimize=True, icc_profile=icc)
            rows.append({"look": look["id"], "source": name,
                         "lut_sha256": look["cube_sha256"],
                         "output": str(target.relative_to(ROOT)),
                         "sha256": hashlib.sha256(target.read_bytes()).hexdigest()})
    (ROOT / "research/example-renders.json").write_text(json.dumps({
        "method": "Tetrahedral interpolation of the exact released CUBE; no extra grading, grain, sharpening or per-image auto settings.",
        "scope": "Desktop LUT previews; not physical film scans or camera JPEGs.",
        "baseline": {"description": "Comparison images: the same neutral sources through the fitted Canon Standard baseline.",
                     "table": "research/standard-baseline.json", "renders": baseline},
        "renders": rows
    }, indent=2) + "\n")
    print("Rendered", len(rows), "photo examples.")


if __name__ == "__main__": main()
