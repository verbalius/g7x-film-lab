"""Fixed display-input calibration; its choices are authored, not film measurements."""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class DisplayShaper:
    axis: np.ndarray
    exposure: np.ndarray
    target_neutral: np.ndarray
    identity_share: float
    black: float
    white: float
    midtone_gamma: float = 1.0

    def apply(self, rgb):
        values = np.asarray(rgb, dtype=np.float64)
        if not np.isfinite(values).all() or values.min() < 0 or values.max() > 1:
            raise ValueError("The public input is encoded SDR sRGB in 0..1")
        return np.interp(values, self.axis, self.exposure)


def calibrate_display_shaper(model_axis, model_neutral, *, identity_share, black, white, midtone_gamma=1.0):
    """Invert an extended model gray ramp against an explicit display tone target.

    The nonlinear RGB pre-shaper fixes repeated tone rendering on processed
    images. It is neutral only on the gray axis; it can also change color ratios.
    The target retains a declared fraction of the stock's modeled tone response.
    No scene is metered, and no histogram or learned photo content is used.
    ``midtone_gamma`` above 1 lowers the target midtones while keeping both
    endpoints, which feeds the stock less exposure: a fixed, authored
    highlight-first placement as used for slide film. The default leaves the
    target unchanged.
    """
    x = np.asarray(model_axis, dtype=np.float64)
    y = np.asarray(model_neutral, dtype=np.float64)
    if y.shape != (len(x), 3) or x[0] != 0 or x[-1] <= 1 or not np.all(np.diff(x) > 0):
        raise ValueError("Need an increasing extended exposure domain and complete RGB gray ramp")
    if (not np.isfinite(y).all() or not 0 < identity_share < 1 or not 0 <= black < white <= 1
            or not 1 <= midtone_gamma <= 3):
        raise ValueError("Invalid finite calibration or display settings")
    neutral = y.mean(axis=1)
    if np.min(np.diff(neutral)) < -2e-6:
        raise ValueError("The stock gray response is not monotonic enough to invert")
    neutral = np.maximum.accumulate(neutral)
    # Reject unreachable targets. Silent inverse clamping made an early trial
    # flatten the top of the ramp; final bakes must retain its highlight detail.
    if black <= neutral[0] or white >= neutral[-1] - 1e-5:
        raise ValueError("Display black/white lie outside the sampled model range; extend calibration")
    axis = np.linspace(0, 1, 4097)
    normal_white = np.interp(1, x, neutral)
    stock_curve = (np.interp(axis, x, neutral) - neutral[0]) / (normal_white - neutral[0])
    blend = identity_share * axis + (1 - identity_share) * stock_curve
    if midtone_gamma != 1.0:
        blend = blend ** midtone_gamma
    target = black + (white - black) * blend
    levels, unique = np.unique(neutral, return_index=True)
    exposure = np.interp(target, levels, x[unique])
    if not np.all(np.diff(exposure) > 0) or not np.all(np.diff(target) > 0):
        raise ValueError("The display calibration introduced a flat or reversed interval")
    return DisplayShaper(axis, exposure, target, identity_share, black, white, midtone_gamma)


def neutral_print_timing(rgb, model_neutral):
    """Remove the modeled gray crossover, then softly contain its chroma.

    This is an authored, fixed print/scanner balancing decision. It is keyed
    only to the model's neutral axis, never to an individual photo's contents.
    Subtracting a zero-mean RGB cast keeps the mean gray tone target intact.
    """
    values = np.asarray(rgb, dtype=np.float64)
    gray = np.asarray(model_neutral, dtype=np.float64)
    if gray.ndim != 2 or gray.shape[1] != 3 or not np.isfinite(gray).all():
        raise ValueError("Need a complete finite model gray ramp")
    mean = gray.mean(axis=-1)
    levels, indices = np.unique(np.maximum.accumulate(mean), return_index=True)
    casts = gray[indices] - mean[indices, None]
    light = values.mean(axis=-1)
    correction = np.stack([np.interp(light, levels, casts[:, c]) for c in range(3)], axis=-1)
    corrected = values - correction
    # Contain any new out-of-gamut colors introduced by neutral balancing.
    chroma = corrected - light[..., None]
    room = np.where(chroma >= 0, 1 - light[..., None], light[..., None])
    distance = np.max(np.abs(chroma) / np.maximum(room, 1e-10), axis=-1)
    knee, ceiling = .90, .995
    mapped = np.where(distance <= knee, distance,
                      knee + (ceiling - knee) * -np.expm1(-np.maximum(distance-knee, 0)/(ceiling-knee)))
    scale = np.divide(mapped, distance, out=np.ones_like(distance), where=distance > 0)
    return np.clip(light[..., None] + chroma * scale[..., None], 0, 1)


_LMS = np.array([[0.4122214708, 0.5363325363, 0.0514459929],
                 [0.2119034982, 0.6806995451, 0.1073969566],
                 [0.0883024619, 0.2817188376, 0.6299787005]])
_LAB = np.array([[0.2104542553, 0.7936177850, -0.0040720468],
                 [1.9779984951, -2.4285922050, 0.4505937099],
                 [0.0259040371, 0.7827717662, -0.8086757660]])


def _srgb_decode(v):
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def _srgb_encode(v):
    v = np.clip(v, 0, 1)
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - 0.055)


def creative_grade(rgb, grade):
    """Fixed, authored creative grade in Oklab, applied after print timing.

    Every control is a smooth function of lightness and hue only, so it acts
    the same on every photo. ``midtones`` is a lightness gamma (below 1
    brightens; eased in above the deepest shadows), ``fade`` lifts black
    (negative values deepen it), ``saturation`` scales chroma, ``hues``
    is a list of ``[hue_degrees, width_degrees, chroma_scale, hue_shift_degrees]``
    Gaussian hue bands, and ``shadows`` / ``highlights`` are Oklab (a, b)
    tints weighted towards each end of the tone scale.
    """
    values = np.asarray(rgb, dtype=np.float64)
    shape = values.shape
    lab = np.cbrt(_srgb_decode(np.clip(values.reshape(-1, 3), 0, 1)) @ _LMS.T) @ _LAB.T
    L, a, b = lab[:, 0], lab[:, 1], lab[:, 2]
    L = np.clip(L, 0, 1)
    # Midtone gamma, eased in above the deepest shadows so it does not lift
    # black (a plain power curve has an infinite slope at zero).
    shadow_guard = np.clip(L / 0.35, 0, 1) ** 2 * (3 - 2 * np.clip(L / 0.35, 0, 1))
    L = L + shadow_guard * (L ** grade.get("midtones", 1.0) - L)
    fade = grade.get("fade", 0.0)
    L = fade + (1 - fade) * L
    chroma, hue = np.hypot(a, b), np.arctan2(b, a)
    scale = np.full_like(chroma, grade.get("saturation", 1.0))
    shift = np.zeros_like(hue)
    for centre, width, gain, turn in grade.get("hues", []):
        distance = np.angle(np.exp(1j * (hue - np.radians(centre))))
        weight = np.exp(-0.5 * (distance / np.radians(width)) ** 2)
        scale *= 1 + (gain - 1) * weight
        shift += np.radians(turn) * weight
    # Ease chroma changes out towards black so shadows do not posterise.
    ease = np.clip(L / 0.2, 0, 1)
    chroma = chroma * (1 + (scale - 1) * ease)
    hue = hue + shift * ease
    a, b = chroma * np.cos(hue), chroma * np.sin(hue)
    for key, weight in (("shadows", (1 - L) ** 2), ("highlights", L ** 2)):
        tint = grade.get(key)
        if tint:
            a, b = a + tint[0] * weight, b + tint[1] * weight
    lms = np.stack([L, a, b], -1) @ np.linalg.inv(_LAB).T
    linear = (lms ** 3) @ np.linalg.inv(_LMS).T
    return _srgb_encode(linear).reshape(shape)
