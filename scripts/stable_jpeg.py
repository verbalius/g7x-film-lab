"""Save JPEGs without rewriting files whose picture has not changed."""
import io
from pathlib import Path
import struct

import numpy as np
from PIL import Image


def save_jpeg(image, target, **options):
    """Write ``image`` unless ``target`` already decodes to the same pixels.

    The embedded ICC profile carries its creation time, which would change the
    bytes (and the Git diff) on every save, so a fixed date is written instead.
    Returns True if written.
    """
    if options.get("icc_profile"):
        icc = options["icc_profile"]
        options["icc_profile"] = icc[:24] + struct.pack(">6H", 2026, 1, 1, 0, 0, 0) + icc[36:]
    target = Path(target)
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", **options)
    if target.exists():
        with Image.open(target) as old, Image.open(io.BytesIO(buffer.getvalue())) as new:
            if old.size == new.size and np.array_equal(np.asarray(old.convert("RGB")), np.asarray(new.convert("RGB"))):
                return False
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(buffer.getvalue())
    return True
