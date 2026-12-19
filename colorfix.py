"""Color fix before AI, numpy port of Pipeline.swift restore2 idea (2026-12-19 brain spec):
per channel stretch 2.5%/97.5% to a shared black/white point, each channel's mid (low+high)/2 mapped to neutral mid,
gain capped at 2.5. Usage: python colorfix.py <in.jpg> <out.jpg>"""
import sys
import numpy as np
from PIL import Image


def colorfix(img):
    a = np.asarray(img.convert("RGB"), dtype=np.float64) / 255
    lows = np.percentile(a.reshape(-1, 3), 2.5, axis=0)
    highs = np.percentile(a.reshape(-1, 3), 97.5, axis=0)
    rg, bg = a[..., 0] - a[..., 1], a[..., 2] - a[..., 1]
    mono = rg.var() * 255 * 255 < 125 and bg.var() * 255 * 255 < 125
    if mono:
        lows, highs = np.repeat(lows[1], 3), np.repeat(highs[1], 3)
    black, white = 0.055, min(0.94, highs.max() + 0.04)
    gains = np.clip((white - black) / np.maximum(0.12, highs - lows), 0.8, 2.5)
    mid = (black + white) / 2
    bias = mid - gains * (lows + highs) / 2
    out = np.clip(a * gains + bias, 0, 1)
    return Image.fromarray((out * 255 + 0.5).astype(np.uint8)), dict(low=lows.round(3).tolist(), high=highs.round(3).tolist(), gain=gains.round(3).tolist(), mono=bool(mono))


if __name__ == "__main__":
    im, info = colorfix(Image.open(sys.argv[1]))
    im.save(sys.argv[2], quality=95)
    print(sys.argv[1], info)
