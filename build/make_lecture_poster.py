# -*- coding: utf-8 -*-
"""生成「口播讲解」视频封面 lecture-poster.jpg（1280x720）。
沿用全站水墨底与字体，保证风格一致。
用法：python build/make_lecture_poster.py
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG = os.path.join(ROOT, "images")
FDIR = r"C:\Windows\Fonts"


def main(w=1280, h=720):
    base = Image.open(os.path.join(IMG, "hero.jpg")).convert("RGB").resize((w, h), Image.LANCZOS)
    base = Image.blend(base, Image.new("RGB", (w, h), (18, 22, 18)), 0.46)

    # 暗角
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse([-w * 0.25, -h * 0.35, w * 1.25, h * 1.35], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(120))
    base = Image.composite(base, Image.new("RGB", (w, h), (10, 14, 10)), mask)

    dr = ImageDraw.Draw(base)
    dr.rectangle([0, 0, w, 4], fill=(168, 50, 45))  # 顶部朱线
    f = ImageFont.truetype(os.path.join(FDIR, "simkai.ttf"), int(h * 0.033))
    dr.text((w - 26, h - 22), "四时有序 · 节气里的中国", font=f, fill=(214, 205, 188), anchor="rs")

    out = os.path.join(IMG, "lecture-poster.jpg")
    base.save(out, quality=90)
    print("OK", out, os.path.getsize(out))


if __name__ == "__main__":
    main()
