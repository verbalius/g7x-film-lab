#!/usr/bin/env python3
"""Compare Fotufilm's Kodachrome 64 curves with the vector curves in Kodak E-55.

The Kodak PDF is not redistributed. Pass a local copy of publication E-55
(June 2009). The script reads the characteristic-curve paths on printed page 4,
maps them through the graph's own tick marks, and compares them with the
reversed density records of the pinned Fotufilm profile. This checks the
profile's digitisation of that one graph; it is not a film-match measurement.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np
import pymupdf
from scipy.optimize import minimize_scalar

ROOT = Path(__file__).resolve().parents[1]
ENGINE_COMMIT = "3a789c436716c902654f248166ebb4f580611146"
# Page 4 characteristic-curve frame, in PDF points: x ticks at log E -3..1,
# y ticks at density 0..4 (read from the page's tick-mark drawings).
FRAME = {"x0": 72.1, "x1": 256.6, "logE0": -3.0, "logE1": 1.0, "y0": 302.0, "y1": 117.5, "d0": 0.0, "d1": 4.0}


def curve_points(drawing):
    points = []
    for item in drawing["items"]:
        if item[0] == "l":
            segment = [np.array([q.x, q.y]) for q in item[1:3]]
        elif item[0] == "c":
            p = [np.array([q.x, q.y]) for q in item[1:5]]
            t = np.linspace(0, 1, 24)[:, None]
            segment = list((1-t)**3*p[0] + 3*(1-t)**2*t*p[1] + 3*(1-t)*t**2*p[2] + t**3*p[3])
        else:
            continue
        points.extend(segment)
    xy = np.array(points)
    f = FRAME
    log_e = f["logE0"] + (xy[:, 0]-f["x0"]) * (f["logE1"]-f["logE0"]) / (f["x1"]-f["x0"])
    density = f["d0"] + (f["y0"]-xy[:, 1]) * (f["d1"]-f["d0"]) / (f["y0"]-f["y1"])
    order = np.argsort(log_e)
    return log_e[order], density[order]


def main(pdf: Path, engine_source: Path):
    raw = pdf.read_bytes()
    page = pymupdf.open(stream=raw, filetype="pdf")[3]
    text = page.get_text()
    if "KODACHROME 64" not in text or "CHARACTERISTIC CURVES" not in text:
        raise ValueError("Page 4 is not the Kodachrome 64 E-55 data page")
    # The three thick curves inside the characteristic-curve frame, ordered by
    # their top (highest density): R above G above B, as labelled on the graph.
    paths = [d for d in page.get_drawings()
             if len(d["items"]) > 8 and d["rect"].x1 < 260 and d["rect"].y1 < 305 and (d.get("width") or 0) > 1]
    if len(paths) != 3:
        raise ValueError(f"Expected three characteristic curves, found {len(paths)}")
    paths.sort(key=lambda d: d["rect"].y0)
    profile = json.loads(subprocess.check_output(
        ["git", "-C", str(engine_source), "show", f"{ENGINE_COMMIT}:Sources/FotufilmCore/Stocks/kodachrome64.json"]))
    records = {}
    for name, drawing, curve in zip("RGB", paths, profile["curves"]):
        sheet_x, sheet_d = curve_points(drawing)
        log_e = np.asarray(curve["sampled"]["logExposure"])
        stored = np.asarray(curve["sampled"]["density"])
        # Reversal: the profile stores density rising with exposure; the slide
        # density the sheet plots falls with exposure.
        positive = curve["dMin"] + stored.max() - stored
        loss = lambda offset: float(np.mean((np.interp(sheet_x + offset, log_e, positive) - sheet_d) ** 2))
        best = min((minimize_scalar(loss, bounds=(c-.5, c+.5), method="bounded") for c in np.arange(-9, 9.5, .5)),
                   key=lambda r: r.fun)
        error = np.interp(sheet_x + best.x, log_e, positive) - sheet_d
        records[name] = {"datasheet_samples": int(len(sheet_x)),
                         "datasheet_log_exposure_range": [round(float(sheet_x[0]), 3), round(float(sheet_x[-1]), 3)],
                         "datasheet_density_range": [round(float(sheet_d.min()), 3), round(float(sheet_d.max()), 3)],
                         "profile_log_exposure_offset": round(float(best.x), 4),
                         "rms_density_error": round(float(np.sqrt(np.mean(error**2))), 4),
                         "max_abs_density_error": round(float(np.max(np.abs(error))), 4)}
    offsets = [r["profile_log_exposure_offset"] for r in records.values()]
    report = {
        "scope": "Digitisation check of one published graph. Not a physical-film, scanner or camera measurement.",
        "publication": "Kodak E-55, KODACHROME 25, 64, and 200 Professional Film, June 2009, printed page 4",
        "publication_sha256": hashlib.sha256(raw).hexdigest(),
        "publication_redistributed": False,
        "graph": "Characteristic curves, daylight 1/50 s, Process K-14, Status A densitometry",
        "method": "Vector paths read from the PDF and mapped through the graph's tick marks; profile curves reversed to slide density and aligned with one fitted log-exposure offset per channel.",
        "profile": f"DhaliwalX/fotufilm-engine@{ENGINE_COMMIT}:Sources/FotufilmCore/Stocks/kodachrome64.json",
        "channels": records,
        "offset_spread_between_channels": round(max(offsets) - min(offsets), 4),
    }
    out = ROOT / "research/kodachrome64-datasheet-check.json"
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(records, indent=1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="Local copy of Kodak publication E-55")
    parser.add_argument("--engine-source", type=Path, default=ROOT / ".cache/fotufilm-engine")
    args = parser.parse_args()
    main(args.pdf, args.engine_source)
