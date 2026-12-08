# -*- coding: utf-8 -*-
"""把已截好的 850px 切片按"含深色内容"判定拼接成整页长图（不重复截图）。"""
import os
import glob
import numpy as np
from PIL import Image

ROOT = r"E:\deepseek\web-final-project"
SHOTS = os.path.join(ROOT, "build", "shots")
TOUR = os.path.join(ROOT, "build", "tour")
STEP = 850
W = 1440

os.makedirs(TOUR, exist_ok=True)


def dark_fraction(im):
    a = np.asarray(im.convert("L"), dtype=np.uint8)
    return float((a < 185).mean())


for page in ["index", "jieqi", "shici", "hudong"]:
    files = sorted(glob.glob(os.path.join(SHOTS, "tile_%s_*.png" % page)))
    tiles = [Image.open(f).convert("RGB").crop((0, 0, W, STEP)) for f in files]
    keep = 0
    for i, t in enumerate(tiles):
        df = dark_fraction(t)
        if df > 0.0015:
            keep = i + 1
    tiles = tiles[:max(1, keep)]
    canvas = Image.new("RGB", (W, STEP * len(tiles)), (246, 241, 228))
    for i, t in enumerate(tiles):
        canvas.paste(t, (0, i * STEP))
    a = np.asarray(canvas.convert("L"), dtype=np.uint8)
    rows_with_ink = np.where((a < 185).sum(axis=1) > 0)[0]
    if len(rows_with_ink):
        bottom = min(canvas.size[1], int(rows_with_ink[-1]) + 70)
        canvas = canvas.crop((0, 0, W, bottom))
    out = os.path.join(TOUR, page + ".png")
    canvas.save(out)
    print(page, "tiles=%d" % len(tiles), canvas.size, "%.2fMB" % (os.path.getsize(out) / 1e6))
