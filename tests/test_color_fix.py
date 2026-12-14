"""Smoke tests for color_fix.py. Run: python tests/test_color_fix.py"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from color_fix import enhance, gray_world_white_balance, auto_exposure_gain


def make_arr(color, size=(60, 60)):
    arr = np.zeros((size[0], size[1], 3), dtype=np.float64)
    arr[:] = color
    return arr


def luma(arr):
    return float((0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]).mean())


def test_neutral_stays_neutral():
    gray = make_arr((128, 128, 128))
    out = gray_world_white_balance(gray)
    assert np.allclose(out.mean(axis=(0, 1)), 128, atol=2), out.mean(axis=(0, 1))


def test_cast_is_reduced():
    scene = make_arr((180, 150, 60))  # warm-cast gray
    out = gray_world_white_balance(scene)
    means = out.mean(axis=(0, 1))
    spread_before = scene.mean(axis=(0, 1)).max() - scene.mean(axis=(0, 1)).min()
    spread_after = means.max() - means.min()
    assert spread_after < spread_before * 0.5, (spread_before, spread_after)


def test_dark_photo_brightened():
    dark = Image.fromarray(make_arr((60, 60, 60)).astype(np.uint8), "RGB")
    assert auto_exposure_gain(np.asarray(dark).astype(np.float64)) > 1.05
    out = np.asarray(enhance(dark)).astype(np.float64)
    assert luma(out) > luma(np.asarray(dark).astype(np.float64))


def test_bright_photo_not_darkened():
    bright = Image.fromarray(make_arr((190, 190, 190)).astype(np.uint8), "RGB")
    gain = auto_exposure_gain(np.asarray(bright).astype(np.float64))
    assert 0.99 <= gain <= 1.01, gain


def test_strength_blend():
    cast = Image.fromarray(make_arr((180, 150, 60)).astype(np.uint8), "RGB")
    full = np.asarray(enhance(cast, strength=1.0)).astype(np.float64)
    half = np.asarray(enhance(cast, strength=0.5)).astype(np.float64)
    orig = np.asarray(cast).astype(np.float64)
    d_full = np.abs(full - orig).mean()
    d_half = np.abs(half - orig).mean()
    assert d_half < d_full


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print(f"PASS {t.__name__}")
    print(f"{len(tests)} tests passed")
