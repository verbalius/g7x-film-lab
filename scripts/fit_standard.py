#!/usr/bin/env python3
"""Fit a Canon Standard comparison baseline for the example photos.

The looks take Canon Neutral as input and are compared against what the
camera would otherwise produce: its default Standard Picture Style. A
DPReview G7 X Mark III studio RAW shot in Standard carries the camera's own
full-size Standard JPEG. Developing the same RAW exactly like the example
sources and pairing its pixels with that JPEG gives a smooth Neutral-to-
Standard colour table. Only the table, fit statistics and the RAW's SHA-256
are stored; the RAW and its JPEG are never committed or packaged.
"""
from __future__ import annotations
import hashlib
import io
import json
from pathlib import Path
import sys

import numpy as np
import rawpy
import scipy.sparse as sp
from scipy.sparse.linalg import lsqr
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from develop_examples import PARAMS

RAW = ROOT / "examples/source/G7X3hSLI00125NR0.CR3"
RAW_SHA256 = "9d37e72b410f50396f066adb2b03eb03b47ef0840c0b7d1217b0c63f56620351"
OUTPUT = ROOT / "research/standard-baseline.json"
N = 17          # table grid per axis
SMOOTH = 3.0    # second-difference smoothness weight
FIT_EDGE = 684  # pixel pairs are compared at this width to absorb misalignment


def trilinear(points):
    f = np.clip(points, 0, 1) * (N - 1)
    i = np.minimum(f.astype(int), N - 2)
    t = f - i
    rows, cols, vals = [], [], []
    for corner in range(8):
        o = [(corner >> k) & 1 for k in range(3)]
        w = np.prod([t[:, k] if o[k] else 1 - t[:, k] for k in range(3)], 0)
        rows.append(np.arange(len(points)))
        cols.append(((i[:, 0] + o[0]) * N + i[:, 1] + o[1]) * N + i[:, 2] + o[2])
        vals.append(w)
    return sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                         shape=(len(points), N ** 3))


def smoothness():
    index = np.arange(N ** 3).reshape(N, N, N)
    blocks = []
    for axis in range(3):
        a, b, c = (np.take(index, range(s, N - 2 + s), axis).ravel() for s in range(3))
        r = np.arange(len(a))
        blocks.append(sp.csr_matrix((np.r_[np.ones(len(a)), -2 * np.ones(len(a)), np.ones(len(a))],
                                     (np.r_[r, r, r], np.r_[a, b, c])), shape=(len(a), N ** 3)))
    return sp.vstack(blocks)


def main():
    raw_bytes = RAW.read_bytes()
    if hashlib.sha256(raw_bytes).hexdigest() != RAW_SHA256:
        raise SystemExit(f"{RAW} is not the expected DPReview Standard RAW")
    with rawpy.imread(str(RAW)) as raw:
        neutral = raw.postprocess(**PARAMS)
        standard = Image.open(io.BytesIO(raw.extract_thumb().data)).convert("RGB")
    neutral = Image.fromarray((neutral / 257 + .5).clip(0, 255).astype(np.uint8))
    # LibRaw keeps a few border pixels the camera JPEG crops away.
    dx, dy = (neutral.width - standard.width) // 2, (neutral.height - standard.height) // 2
    neutral = neutral.crop((dx, dy, dx + standard.width, dy + standard.height))
    size = (FIT_EDGE, round(FIT_EDGE * standard.height / standard.width))

    def small(image):
        return np.asarray(image.filter(ImageFilter.GaussianBlur(3)).resize(size, Image.Resampling.BOX), float) / 255
    x, y = small(neutral), small(standard)
    luma = np.asarray(neutral.convert("L").resize(size, Image.Resampling.BOX), float) / 255
    gy, gx = np.gradient(luma)
    keep = (np.hypot(gx, gy) < .02) & (x.max(-1) < .98) & (y.max(-1) < .99)
    X, Y = x[keep], y[keep]
    # Anchor black and white so unclipped extremes stay reachable.
    anchors = np.array([[1., 1., 1.], [0., 0., 0.]]).repeat(len(X) // 50, 0)
    X, Y = np.r_[X, anchors], np.r_[Y, anchors]
    weights = trilinear(X)
    scale = 30 / np.sqrt(len(X))
    system = sp.vstack([weights * scale, smoothness() * SMOOTH, sp.identity(N ** 3) * .02])
    grid = np.stack(np.meshgrid(*[np.linspace(0, 1, N)] * 3, indexing="ij"), -1).reshape(-1, 3)
    offset = np.zeros((N ** 3, 3))
    zeros = np.zeros(system.shape[0] - len(X))
    for c in range(3):
        offset[:, c] = lsqr(system, np.r_[(Y[:, c] - X[:, c]) * scale, zeros],
                            atol=1e-10, btol=1e-10, iter_lim=20000)[0]
    table = np.clip(grid + offset, 0, 1)
    pred = weights @ table
    OUTPUT.write_text(json.dumps({
        "purpose": "Comparison baseline only: approximates the camera's default Standard Picture Style from a Neutral-like development. Not used by any look.",
        "source_raw": "DPReview Canon PowerShot G7 X Mark III studio scene, ISO 125, shot in Standard (G7X3hSLI00125NR0.CR3); not redistributed",
        "source_raw_sha256": RAW_SHA256,
        "method": "LibRaw development identical to the example sources, paired with the RAW's embedded camera Standard JPEG at "
                  f"{size[0]} px; smooth {N}^3 table by regularised least squares (second differences {SMOOTH}), black and white anchored.",
        "fit_pixels": int(keep.sum()),
        "fit_mean_abs_error_8bit": float(np.abs(pred - Y).mean() * 255),
        "identity_mean_abs_error_8bit": float(np.abs(X - Y).mean() * 255),
        "grid": N,
        "table_rgb_r_outer": np.round(table, 6).reshape(N, N, N, 3).tolist(),
    }) + "\n")
    print(f"Wrote {OUTPUT.relative_to(ROOT)}: mean error {np.abs(pred - Y).mean() * 255:.2f}/255 "
          f"(identity {np.abs(X - Y).mean() * 255:.2f}/255)")


if __name__ == "__main__":
    main()
