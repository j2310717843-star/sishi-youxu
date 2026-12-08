# -*- coding: utf-8 -*-
"""把四个页面按 850px 步长切片截图，再纵向拼成整页长图，供演示视频做滚动镜头。
用法：python make_tour.py
"""
import os
import subprocess
import numpy as np
from PIL import Image, ImageStat

ROOT = r"E:\deepseek\web-final-project"
SHOTS = os.path.join(ROOT, "build", "shots")
TOUR = os.path.join(ROOT, "build", "tour")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
STEP = 850
W, H = 1440, 900

os.makedirs(SHOTS, exist_ok=True)
os.makedirs(TOUR, exist_ok=True)


def shoot(page, y, path):
    url = "file:///E:/deepseek/web-final-project/%s.html?flat=1&bare=1&y=%d" % (page, y)
    cmd = [
        CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
        "--window-size=%d,%d" % (W, H), "--virtual-time-budget=5000",
        "--screenshot=" + path, url,
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)


def row_is_blank(im, y0, y1):
    a = np.asarray(im.convert("L"), dtype=np.float32)[y0:y1]
    return a.std() < 1.2 or (a.mean() > 232 and a.std() < 5.0)


def row_is_paper(arr_row):
    return float(arr_row.mean()) > 232 and float(arr_row.std()) < 5.0


def build(page, max_tiles=14):
    tiles = []
    blanks = 0
    prev = None
    for k in range(max_tiles):
        y = k * STEP
        p = os.path.join(SHOTS, "tile_%s_%02d.png" % (page, k))
        shoot(page, y, p)
        im = Image.open(p).convert("RGB")
        tile = im.crop((0, 0, W, STEP))
        cur = np.asarray(tile.convert("L"), dtype=np.float32)
        blank = row_is_blank(tile, 0, STEP)
        # 已到页面底部时滚动会被钳制，后一屏与前一屏几乎完全一致
        same = prev is not None and float(np.abs(cur - prev).mean()) < 0.6
        blanks = blanks + 1 if blank else 0
        if not (blank and k > 0) and not same:
            tiles.append(tile)
        prev = cur
        print("  %s y=%-6d blank=%s same=%s" % (page, y, blank, same))
        if blanks >= 2 or same:
            break
    h = STEP * len(tiles)
    canvas = Image.new("RGB", (W, h), (246, 241, 228))
    for i, t in enumerate(tiles):
        canvas.paste(t, (0, i * STEP))
    # 去掉底部纯纸色行（宣纸纹理有细微噪点，用均值+方差判定）
    arr = np.asarray(canvas.convert("L"), dtype=np.float32)
    last = h
    for yy in range(h - 1, 0, -1):
        if not row_is_paper(arr[yy]):
            last = min(h, yy + 40)
            break
    canvas = canvas.crop((0, 0, W, last))
    out = os.path.join(TOUR, page + ".png")
    canvas.save(out)
    print("  -> %s  %dx%d" % (out, canvas.size[0], canvas.size[1]))
    return canvas.size


if __name__ == "__main__":
    for pg in ["index", "jieqi", "shici", "hudong"]:
        print("[tour]", pg)
        build(pg)
