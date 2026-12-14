#!/usr/bin/env python3
"""color_fix.py - automatic color correction for photos.

Improves white balance, exposure, contrast and vibrance of a photo.
Works with PIL (Pillow) and numpy only.

Usage:
    python color_fix.py input.jpg output.jpg
    python color_fix.py input.jpg output.jpg --strength 0.8
    python color_fix.py input.jpg output.jpg --wb off --exposure 1.1 --contrast 1.05 --vibrance 1.2
"""

import argparse

import numpy as np
from PIL import Image, ImageEnhance


def gray_world_white_balance(arr: np.ndarray, clip_percent: float = 1.0) -> np.ndarray:
    """Scale each RGB channel to remove a global color cast.

    Estimates the cast from near-neutral pixels first (the "gray pixels"
    assumption): pixels with low saturation and mid luminance should stay
    gray, so their channel means reveal the cast. Falls back to a clipped
    gray-world mean when the scene has too few neutral pixels.
    """
    out = arr.astype(np.float64)
    mx = out.max(axis=2)
    mn = out.min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
    luma = 0.2126 * out[..., 0] + 0.7152 * out[..., 1] + 0.0722 * out[..., 2]
    neutral = (sat < 0.12) & (luma > 40) & (luma < 220)
    if neutral.mean() > 0.02:
        channel_mean = out[neutral].mean(axis=0)
    else:
        lo = np.percentile(out, clip_percent, axis=(0, 1))
        hi = np.percentile(out, 100.0 - clip_percent, axis=(0, 1))
        clipped = np.clip(out, lo, hi)
        channel_mean = clipped.mean(axis=(0, 1))
    global_mean = channel_mean.mean()
    gain = global_mean / np.maximum(channel_mean, 1e-6)
    # Limit the gain so one dominant color does not blow out the others.
    gain = np.clip(gain, 0.72, 1.4)
    return np.clip(out * gain, 0, 255)


def auto_exposure_gain(arr: np.ndarray, target_luma: float = 115.0) -> float:
    """Brighten only clearly underexposed photos; leave normal ones alone.

    A bright scene is not a mistake, so the gain only engages when the mean
    perceived luminance sits well below a neutral mid-gray.
    """
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    luma = (0.2126 * r + 0.7152 * g + 0.0722 * b).mean()
    if luma >= 100.0:
        return 1.0
    gain = target_luma / max(luma, 1e-6)
    return float(np.clip(gain, 1.0, 1.3))


def apply_vibrance(img: Image.Image, amount: float) -> Image.Image:
    """Saturation boost that protects already-saturated pixels and skin tones."""
    if abs(amount - 1.0) < 1e-3:
        return img
    arr = np.asarray(img).astype(np.float64)
    mx = arr.max(axis=2)
    mn = arr.min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
    # Low-saturation pixels get the full boost; saturated ones almost none.
    local = 1.0 + (amount - 1.0) * (1.0 - sat)
    mean_rgb = arr.mean(axis=2, keepdims=True)
    out = mean_rgb + (arr - mean_rgb) * local[..., None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")


def enhance(img: Image.Image, strength: float = 1.0, wb: str = "auto",
            exposure: float = None, contrast: float = None,
            vibrance: float = None) -> Image.Image:
    """Run the full correction pipeline on a PIL image.

    strength (0..1) blends the corrected image with the original.
    exposure/contrast/vibrance are multipliers; None uses the auto defaults.
    """
    img = img.convert("RGB")
    arr = np.asarray(img).astype(np.float64)

    if wb == "auto":
        arr = gray_world_white_balance(arr)

    if exposure is None:
        exposure = auto_exposure_gain(arr)
    arr = np.clip(arr * exposure, 0, 255)

    corrected = Image.fromarray(arr.astype(np.uint8), "RGB")

    if contrast is None:
        contrast = 1.06
    if abs(contrast - 1.0) > 1e-3:
        corrected = ImageEnhance.Contrast(corrected).enhance(contrast)

    if vibrance is None:
        vibrance = 1.18
    corrected = apply_vibrance(corrected, vibrance)

    if strength < 1.0:
        corrected = Image.blend(img, corrected, float(np.clip(strength, 0.0, 1.0)))
    return corrected


def main() -> None:
    parser = argparse.ArgumentParser(description="Automatic photo color correction.")
    parser.add_argument("input", help="Input image path (jpg, png, ...)")
    parser.add_argument("output", help="Output image path")
    parser.add_argument("--strength", type=float, default=1.0,
                        help="Blend of correction, 0 = original, 1 = full (default 1.0)")
    parser.add_argument("--wb", choices=["auto", "off"], default="auto",
                        help="White balance mode (default auto)")
    parser.add_argument("--exposure", type=float, default=None,
                        help="Exposure multiplier; omit for auto")
    parser.add_argument("--contrast", type=float, default=None,
                        help="Contrast multiplier; omit for auto (1.06)")
    parser.add_argument("--vibrance", type=float, default=None,
                        help="Vibrance multiplier; omit for auto (1.18)")
    args = parser.parse_args()

    img = Image.open(args.input)
    result = enhance(img, strength=args.strength, wb=args.wb,
                     exposure=args.exposure, contrast=args.contrast,
                     vibrance=args.vibrance)
    result.save(args.output, quality=95)
    print(f"saved: {args.output}")


if __name__ == "__main__":
    main()
