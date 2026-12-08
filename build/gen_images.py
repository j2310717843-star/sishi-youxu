# -*- coding: utf-8 -*-
"""原创水墨风格素材生成器（PIL + numpy）。
输出到 web-final-project/images。全部素材为程序化原创绘制。
"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops, ImageEnhance

ROOT = r"E:\deepseek\web-final-project"
IMG = os.path.join(ROOT, "images")
FDIR = r"C:\Windows\Fonts"
RNG = np.random.default_rng(20261204)


def F(name, size):
    return ImageFont.truetype(os.path.join(FDIR, name), size)


def paper_base(w, h, top, bot, grain=3.2):
    yy = np.linspace(0.0, 1.0, h).reshape(h, 1, 1)
    arr = np.array(top, float) * (1 - yy) + np.array(bot, float) * yy
    arr = np.repeat(arr, w, axis=1)
    noise = RNG.normal(0, grain, (h, w, 1))
    # 低频云斑
    small = RNG.normal(0, 1, (max(2, h // 90), max(2, w // 90)))
    cloud = np.array(Image.fromarray(((small - small.min()) / (np.ptp(small) + 1e-9) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float)
    cloud = (cloud - cloud.mean()) * 0.04
    arr = arr + noise + cloud[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype("uint8"), "RGB")


def ridge(w, h, base, amps, freqs, phases):
    xs = np.arange(0, w + 1, 3)
    ys = np.full_like(xs, float(base))
    for A, f, p in zip(amps, freqs, phases):
        ys = ys - A * np.sin(xs / w * 2 * math.pi * f + p)
    return list(zip(xs, ys))


def fill_ridge(img, pts, color, alpha, blur=0.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    poly = pts + [(img.size[0], img.size[1]), (0, img.size[1])]
    d.polygon(poly, fill=color + (alpha,))
    if blur:
        lay = lay.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(lay)


def sun_glow(img, cx, cy, r, color, a=110):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i in range(6, 0, -1):
        rr = r * i * 0.55
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=color + (int(a * 0.16),))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (a,))
    lay = lay.filter(ImageFilter.GaussianBlur(r * 0.18))
    img.alpha_composite(lay)


def mist(img, y, thick, alpha):
    w, h = img.size
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rectangle([0, y - thick, w, y + thick], fill=(255, 255, 255, alpha))
    lay = lay.filter(ImageFilter.GaussianBlur(thick * 0.85))
    img.alpha_composite(lay)


def vignette(img, strength=0.28):
    w, h = img.size
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = w / 2, h / 2
    r = np.sqrt(((xx - cx) / (w * 0.62)) ** 2 + ((yy - cy) / (h * 0.62)) ** 2)
    v = np.clip(1 - strength * np.clip(r - 0.45, 0, None) ** 1.4, 0, 1)
    arr = np.array(img.convert("RGB"), float) * v[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype("uint8"), "RGB")


def watermark(img, ch, xy, size, alpha, fontname="STXINGKA.TTF", color=(60, 55, 45)):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.text(xy, ch, font=F(fontname, size), fill=color + (alpha,))
    img.alpha_composite(lay)


def blossoms(img, clusters, color, size=7, alpha=235):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for (bx, by, n, spread) in clusters:
        for _ in range(n):
            px = bx + RNG.normal(0, spread)
            py = by + RNG.normal(0, spread * 0.8)
            rr = size * RNG.uniform(0.55, 1.25)
            c = color + (int(alpha * RNG.uniform(0.55, 1.0)),)
            # 五瓣
            for k in range(5):
                a = math.radians(k * 72 + RNG.uniform(-8, 8))
                ex, ey = px + math.cos(a) * rr, py + math.sin(a) * rr
                d.ellipse([ex - rr * 0.62, ey - rr * 0.62, ex + rr * 0.62, ey + rr * 0.62], fill=c)
            d.ellipse([px - rr * 0.35, py - rr * 0.35, px + rr * 0.35, py + rr * 0.35],
                      fill=(214, 178, 90, int(alpha * 0.85)))
    img.alpha_composite(lay)


def _catmull(pts, steps=16):
    """Catmull-Rom 平滑，把折线变成自然曲线。"""
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(len(p) - 3):
        p0, p1, p2, p3 = p[i], p[i + 1], p[i + 2], p[i + 3]
        for s in range(steps):
            t = s / steps
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2*p1[0]) + (-p0[0]+p2[0])*t + (2*p0[0]-5*p1[0]+4*p2[0]-p3[0])*t2 + (-p0[0]+3*p1[0]-3*p2[0]+p3[0])*t3)
            y = 0.5 * ((2*p1[1]) + (-p0[1]+p2[1])*t + (2*p0[1]-5*p1[1]+4*p2[1]-p3[1])*t2 + (-p0[1]+3*p1[1]-3*p2[1]+p3[1])*t3)
            out.append((x, y))
    out.append(pts[-1])
    return out


def branch(img, pts, color=(58, 50, 44), width=3, alpha=220):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.line(_catmull(pts), fill=color + (alpha,), width=width, joint="curve")
    img.alpha_composite(lay)


def birds(img, pts, color=(70, 66, 60), size=9):
    d = ImageDraw.Draw(img)
    for (x, y, s) in pts:
        d.arc([x - s, y - s * 0.7, x, y + s * 0.7], 200, 340, fill=color, width=2)
        d.arc([x, y - s * 0.7, x + s, y + s * 0.7], 200, 340, fill=color, width=2)


# ---------------- HERO ----------------
def make_hero(w=1920, h=1080):
    img = paper_base(w, h, (250, 245, 233), (231, 220, 197)).convert("RGBA")
    sun_glow(img, int(w * 0.73), int(h * 0.30), int(h * 0.075), (198, 158, 74), 120)
    # 远山
    fill_ridge(img, ridge(w, h, h * 0.52, [h * .085, h * .035, h * .015], [1.0, 2.3, 4.1], [0.6, 1.8, 3.1]),
               (156, 172, 158), 135, blur=6)
    mist(img, int(h * 0.55), int(h * 0.045), 150)
    fill_ridge(img, ridge(w, h, h * 0.63, [h * .085, h * .04, h * .018], [0.8, 2.1, 3.7], [2.2, 0.4, 1.2]),
               (94, 122, 102), 165, blur=4)
    mist(img, int(h * 0.68), int(h * 0.05), 160)
    fill_ridge(img, ridge(w, h, h * 0.79, [h * .07, h * .03, h * .012], [0.7, 1.9, 3.3], [1.1, 2.7, 0.2]),
               (52, 74, 60), 195, blur=2)
    mist(img, int(h * 0.84), int(h * 0.045), 110)
    fill_ridge(img, ridge(w, h, h * 0.88, [h * .05, h * .022], [0.8, 2.2], [0.5, 1.6]),
               (34, 52, 42), 205, blur=2)
    fill_ridge(img, ridge(w, h, h * 0.99, [h * .04, h * .015], [0.9, 2.5], [0.3, 1.9]),
               (20, 34, 28), 235, blur=1)
    img = vignette(img.convert("RGB"), 0.30)
    img.save(os.path.join(IMG, "hero.jpg"), quality=92)
    return img


# ---------------- SEASON CARDS ----------------
SEASONS = {
    "spring": dict(top=(249, 248, 238), bot=(226, 235, 220), far=(176, 198, 178), mid=(126, 158, 136), near=(80, 110, 92),
                   accent=(210, 138, 152), water=(206, 226, 214), ch="春", char_col=(74, 120, 92), plum=False),
    "summer": dict(top=(241, 247, 243), bot=(208, 228, 220), far=(146, 186, 176), mid=(88, 138, 128), near=(48, 92, 88),
                   accent=(198, 108, 112), water=(196, 226, 218), ch="夏", char_col=(40, 100, 96), plum=False),
    "autumn": dict(top=(249, 242, 224), bot=(232, 216, 184), far=(202, 184, 140), mid=(170, 140, 84), near=(112, 84, 48),
                   accent=(176, 88, 58), water=(232, 218, 186), ch="秋", char_col=(150, 96, 44), plum=False),
    "winter": dict(top=(242, 245, 248), bot=(214, 223, 232), far=(196, 208, 218), mid=(146, 162, 180), near=(92, 108, 128),
                   accent=(168, 52, 48), water=(224, 232, 240), ch="冬", char_col=(86, 108, 132), plum=True),
}


def make_season(key, w=1000, h=700):
    s = SEASONS[key]
    img = paper_base(w, h, s["top"], s["bot"]).convert("RGBA")
    sun_glow(img, int(w * .74), int(h * .28), int(h * .09),
             (200, 160, 80) if key in ("spring", "autumn") else (176, 190, 200), 70)
    fill_ridge(img, ridge(w, h, h * .53, [h * .09, h * .03], [1.1, 2.6], [0.6, 2.0]), s["far"], 120, blur=5)
    mist(img, int(h * .56), int(h * .05), 140)
    fill_ridge(img, ridge(w, h, h * .66, [h * .085, h * .032], [0.9, 2.2], [2.0, 0.5]), s["mid"], 155, blur=3)
    mist(img, int(h * .72), int(h * .045), 130)
    # 水面
    water = ImageDraw.Draw(img)
    water.rectangle([0, int(h * .82), w, h], fill=s["water"] + (255,))
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dd = ImageDraw.Draw(lay)
    for i in range(5):
        yy = int(h * .86 + i * h * .028)
        inset = int(w * .18 + i * 30)
        dd.line([inset, yy, w - inset, yy], fill=(255, 255, 255, 46), width=2)
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.4)))
    fill_ridge(img, ridge(w, h, h * .99, [h * .04, h * .015], [1.2, 3.0], [0.4, 1.4]), s["near"], 200, blur=1)

    if key == "spring":
        branch(img, [(int(w*.06), int(h*.30)), (int(w*.20), int(h*.34)), (int(w*.33), int(h*.28)), (int(w*.44), int(h*.33))], width=4)
        blossoms(img, [(int(w*.20), int(h*.30), 14, h*.035), (int(w*.31), int(h*.27), 12, h*.03),
                       (int(w*.42), int(h*.31), 10, h*.028), (int(w*.12), int(h*.33), 8, h*.025)], s["accent"], size=8)
    elif key == "summer":
        d = ImageDraw.Draw(img)
        for (cx, cy, rx, ry) in [(w*.22, h*.80, 120, 34), (w*.36, h*.86, 140, 40), (w*.10, h*.87, 110, 30)]:
            d.ellipse([cx-rx, cy-ry, cx+rx, cy+ry], fill=(70, 120, 104, 235))
        # 荷花
        for k in range(7):
            a = math.radians(-90 + (k-3)*20)
            px = w*.30 + math.cos(a)*42; py = h*.74 + math.sin(a)*42
            d.ellipse([px-16, py-30, px+16, py+30], fill=(226, 176, 182, 235), outline=(190, 120, 130, 235))
        d.ellipse([w*.30-14, h*.74-14, w*.30+14, h*.74+14], fill=(212, 168, 90, 240))
    elif key == "autumn":
        branch(img, [(int(w*.80), int(h*.05)), (int(w*.71), int(h*.24)), (int(w*.75), int(h*.42))], width=5)

        def maple(cx, cy, r, ang, col):
            dd = ImageDraw.Draw(img)
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            pts = []
            for k in range(24):
                t = k / 24 * 2 * math.pi
                ex, ey = r * 0.62 * math.cos(t), r * math.sin(t)  # 椭圆叶形
                pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
            dd.polygon(pts, fill=col + (232,))
            # 叶脉
            dd.line([(cx - r*0.55*ca, cy - r*0.55*sa), (cx + r*0.55*ca, cy + r*0.55*sa)], fill=(126, 62, 40, 160), width=2)

        for (px, py, r, ang) in [(w*.72, h*.24, 16, -20), (w*.755, h*.33, 13, 40), (w*.71, h*.40, 15, 10), (w*.775, h*.43, 12, -50)]:
            maple(px, py, r, ang, s["accent"])
        for _ in range(7):
            maple(RNG.uniform(w*.10, w*.95), RNG.uniform(h*.15, h*.78), RNG.uniform(8, 13), RNG.uniform(0, 360),
                  (176, 88, 58))
    elif key == "winter":
        # 雪山留白 + 雪点
        d = ImageDraw.Draw(img)
        for _ in range(140):
            px = RNG.uniform(0, w); py = RNG.uniform(0, h*.82); r = RNG.uniform(1.2, 3.0)
            d.ellipse([px-r, py-r, px+r, py+r], fill=(255, 255, 255, int(RNG.uniform(90, 200))))
        branch(img, [(int(w*.18), int(h*.62)), (int(w*.30), int(h*.48)), (int(w*.42), int(h*.42))], width=4, color=(48, 44, 42))
        blossoms(img, [(int(w*.30), int(h*.49), 8, h*.02), (int(w*.40), int(h*.43), 7, h*.018),
                       (int(w*.20), int(h*.61), 5, h*.015)], s["accent"], size=6)

    img = vignette(img.convert("RGB"), 0.20)
    # 压深整体墨色（顶部更暗），让卡片上的白色文字有足够对比度
    arr = np.asarray(img).astype("float32")
    grad = np.linspace(0.68, 0.90, img.size[1]).reshape(-1, 1, 1)
    arr = arr * grad
    img = Image.fromarray(np.clip(arr, 0, 255).astype("uint8"), "RGB")
    # 适度提升彩度，避免压暗后发灰
    img = ImageEnhance.Color(img).enhance(1.22)
    img.save(os.path.join(IMG, "season-%s.jpg" % key), quality=92)


# ---------------- POEM ILLUSTRATIONS ----------------
def make_poem(name, kind, w=1100, h=720):
    if kind == "spring":
        img = paper_base(w, h, (250, 248, 240), (228, 236, 222)).convert("RGBA")
        sun_glow(img, int(w*.78), int(h*.24), int(h*.08), (200, 160, 80), 70)
        fill_ridge(img, ridge(w, h, h*.56, [h*.07, h*.025], [1.0, 2.4], [1.0, 2.2]), (170, 194, 174), 110, blur=6)
        mist(img, int(h*.60), int(h*.05), 150)
        branch(img, [(0, int(h*.22)), (int(w*.16), int(h*.30)), (int(w*.30), int(h*.24))], width=4)
        blossoms(img, [(int(w*.16), int(h*.28), 12, h*.03), (int(w*.27), int(h*.23), 9, h*.025)], (214, 146, 158), size=8)
        birds(img, [(int(w*.55), int(h*.20), 10), (int(w*.60), int(h*.17), 8)], (90, 84, 74))
        d = ImageDraw.Draw(img); d.rectangle([0, int(h*.78), w, h], fill=(226, 232, 212, 255))
    elif kind == "autumn":
        img = paper_base(w, h, (246, 240, 226), (228, 214, 186)).convert("RGBA")
        sun_glow(img, int(w*.22), int(h*.22), int(h*.075), (222, 214, 180), 90)
        fill_ridge(img, ridge(w, h, h*.50, [h*.10, h*.03], [0.9, 2.2], [2.0, 0.6]), (196, 178, 136), 130, blur=5)
        mist(img, int(h*.54), int(h*.05), 150)
        fill_ridge(img, ridge(w, h, h*.68, [h*.085, h*.03], [0.8, 2.6], [0.4, 1.8]), (150, 122, 76), 170, blur=3)
        # 松
        d = ImageDraw.Draw(img)
        d.line([(int(w*.62), int(h*.86)), (int(w*.64), int(h*.55))], fill=(60, 56, 46, 230), width=6)
        for k in range(4):
            yy = h*.58 + k*h*.07
            d.polygon([(w*.64, yy-h*.05), (w*.64-w*.055, yy), (w*.64+w*.055, yy)], fill=(58, 84, 62, 220))
    else:  # snow
        img = paper_base(w, h, (244, 247, 250), (216, 226, 236)).convert("RGBA")
        fill_ridge(img, ridge(w, h, h*.52, [h*.10, h*.03], [1.0, 2.3], [0.8, 2.0]), (198, 210, 222), 140, blur=6)
        mist(img, int(h*.56), int(h*.05), 180)
        fill_ridge(img, ridge(w, h, h*.70, [h*.08, h*.025], [0.9, 2.8], [2.2, 0.3]), (150, 166, 184), 160, blur=3)
        d = ImageDraw.Draw(img); d.rectangle([0, int(h*.80), w, h], fill=(226, 234, 242, 255))
        # 孤舟渔翁
        bx, by = w*.5, h*.855
        d.polygon([(bx-90, by), (bx+90, by), (bx+58, by+22), (bx-58, by+22)], fill=(64, 56, 46, 245))
        d.line([(bx-10, by), (bx-40, by-46)], fill=(50, 44, 38, 245), width=3)
        d.ellipse([bx-6, by-26, bx+10, by-10], fill=(70, 60, 50, 245))
        for _ in range(160):
            px = RNG.uniform(0, w); py = RNG.uniform(0, h*.8); r = RNG.uniform(1.2, 3.0)
            d.ellipse([px-r, py-r, px+r, py+r], fill=(255, 255, 255, int(RNG.uniform(100, 210))))
    img = vignette(img.convert("RGB"), 0.20)
    img.save(os.path.join(IMG, name), quality=92)


# ---------------- TEXTURE / SEAL / POSTER ----------------
def make_paper_tile(w=800, h=800):
    """无缝宣纸纹理：均匀底色 + 细颗粒 + 低频云斑（4x4 镜像平铺保证无接缝）。"""
    xs = np.arange(w).reshape(1, w)
    ys = np.arange(h).reshape(h, 1)
    # 低频云斑：用低频正弦叠加，天然周期化，铺贴无接缝
    cloud = (
        2.2 * np.sin(2 * math.pi * xs / w * 2 + 0.4)
        + 1.8 * np.sin(2 * math.pi * ys / h * 3 + 1.1)
        + 1.2 * np.sin(2 * math.pi * (xs / w + ys / h) * 2 + 2.0)
        + 0.9 * np.sin(2 * math.pi * (xs / w - ys / h) * 3 + 0.7)
    )
    grain = RNG.normal(0, 2.2, (h, w))
    base = np.array([246, 241, 229], float).reshape(1, 1, 3)
    arr = base + (cloud + grain)[:, :, None]
    img = Image.fromarray(np.clip(arr, 0, 255).astype("uint8"), "RGB")

    # 纸纤维：跨边界重复绘制，保证接缝处连续（色差极小，避免出现"排线"感）
    d = ImageDraw.Draw(img)
    for _ in range(110):
        x1, y1 = RNG.uniform(0, w), RNG.uniform(0, h)
        dx, dy = RNG.uniform(-40, 40), RNG.uniform(-4, 4)
        col = (238, 233, 220) if RNG.random() < 0.7 else (241, 236, 224)
        for ox in (-w, 0, w):
            for oy in (-h, 0, h):
                d.line([(x1 + ox, y1 + oy), (x1 + ox + dx, y1 + oy + dy)], fill=col, width=1)
    img.save(os.path.join(IMG, "paper.jpg"), quality=90)


def make_seal(size=240):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    red = (166, 48, 40)
    d.rounded_rectangle([8, 8, size-8, size-8], radius=18, outline=red + (255,), width=7)
    d.rounded_rectangle([22, 22, size-22, size-22], radius=10, outline=red + (170,), width=3)
    chars = "四时有序"
    fnt = F("simkai.ttf", int(size*0.30))
    # 传统印章读法：右列上→下，左列上→下
    pos = [(size*0.58, size*0.14), (size*0.58, size*0.49), (size*0.24, size*0.14), (size*0.24, size*0.49)]
    order = ["四", "时", "有", "序"]
    for (px, py), ch in zip(pos, order):
        d.text((px, py), ch, font=fnt, fill=red + (255,))
    img.save(os.path.join(IMG, "seal.png"))


def make_poster(w=1280, h=720):
    base = Image.open(os.path.join(IMG, "hero.jpg")).convert("RGB").resize((w, h), Image.LANCZOS)
    base = Image.blend(base, Image.new("RGB", (w, h), (20, 24, 20)), 0.30)
    d = ImageDraw.Draw(base)
    d.text((int(w*0.5), int(h*0.30)), "四时有序", font=F("STXINGKA.TTF", int(h*0.16)), fill=(244, 236, 218), anchor="mm")
    d.text((int(w*0.5), int(h*0.52)), "节 气 里 的 中 国", font=F("simkai.ttf", int(h*0.07)), fill=(226, 214, 190), anchor="mm")
    d.line([(w*0.32, h*0.61), (w*0.68, h*0.61)], fill=(198, 168, 112, 255), width=2)
    d.text((int(w*0.5), int(h*0.70)), "二十四节气 · 传统文化主题网站", font=F("simkai.ttf", int(h*0.045)), fill=(206, 196, 176), anchor="mm")
    base.save(os.path.join(IMG, "video-poster.jpg"), quality=92)


def make_header_bg(w=1600, h=420):
    img = paper_base(w, h, (247, 242, 230), (236, 228, 210)).convert("RGBA")
    fill_ridge(img, ridge(w, h, h*.72, [h*.10, h*.03], [1.1, 2.6], [0.8, 2.2]), (168, 186, 170), 70, blur=8)
    mist(img, int(h*.75), int(h*.06), 150)
    fill_ridge(img, ridge(w, h, h*.92, [h*.08, h*.02], [0.8, 2.2], [2.0, 0.5]), (110, 136, 120), 120, blur=3)
    img = vignette(img.convert("RGB"), 0.14)
    img.save(os.path.join(IMG, "header-bg.jpg"), quality=90)


if __name__ == "__main__":
    os.makedirs(IMG, exist_ok=True)
    make_hero()
    for k in SEASONS:
        make_season(k)
    make_poem("poem-spring.jpg", "spring")
    make_poem("poem-autumn.jpg", "autumn")
    make_poem("poem-snow.jpg", "snow")
    make_paper_tile()
    make_seal()
    make_poster()
    make_header_bg()
    print("IMAGES OK")
    for f in sorted(os.listdir(IMG)):
        print(f, os.path.getsize(os.path.join(IMG, f)))
