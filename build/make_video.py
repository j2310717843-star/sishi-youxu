# -*- coding: utf-8 -*-
"""合成演示视频：片头卡 + 四页滚动镜头 + 片尾卡 + 古琴背景乐。
依赖 build/tour/*.png（stitch_tour.py 产出）。
输出 video/demo.mp4（1280x720, 30fps, H.264, ≤10MB）。
"""
import os
import subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT = r"E:\deepseek\web-final-project"
TOUR = os.path.join(ROOT, "build", "tour")
TMP = os.path.join(ROOT, "build", "video_tmp")
OUT = os.path.join(ROOT, "video")
FF = r"C:\Users\蒋国豪\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe"
FDIR = r"C:\Windows\Fonts"
PAPER = (246, 241, 228)
INK = (34, 40, 34)
INK_SOFT = (86, 92, 80)
CINNABAR = (168, 50, 45)
GOLD = (176, 141, 87)

W, H = 1440, 810          # 卡片/长图工作尺寸
VW, VH = 1280, 720        # 成片尺寸
FPS = 30
SPEED = 200.0             # 滚动速度 px/s

os.makedirs(TMP, exist_ok=True)
os.makedirs(OUT, exist_ok=True)


def F(name, size):
    return ImageFont.truetype(os.path.join(FDIR, name), size)


def center_text(d, box, text, font, fill, gap=0.0):
    x0, y0, x1, y1 = box
    w = d.textlength(text, font=font)
    asc, desc = font.getmetrics()
    h = asc + desc
    d.text(((x0 + x1 - w) / 2, (y0 + y1 - h) / 2), text, font=font, fill=fill)


def make_intro():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # 上下细线
    d.line([(W * 0.28, 150), (W * 0.72, 150)], fill=(198, 188, 168), width=2)
    d.line([(W * 0.28, H - 150), (W * 0.72, H - 150)], fill=(198, 188, 168), width=2)
    seal = Image.open(os.path.join(ROOT, "images", "seal.png")).convert("RGBA")
    seal = seal.resize((132, 132), Image.LANCZOS)
    img.paste(seal, (int(W / 2 - 66), 186), seal)
    center_text(d, (0, 336, W, 470), "四 时 有 序", F("STXINGKA.TTF", 132), INK)
    center_text(d, (0, 486, W, 540), "节 气 里 的 中 国", F("simkai.ttf", 46), CINNABAR)
    center_text(d, (0, 566, W, 606), "二 十 四 节 气 · 传 统 文 化 主 题 网 站", F("simkai.ttf", 26), INK_SOFT)
    center_text(d, (0, 612, W, 646), "前端课程期末考核作品 · 演示视频", F("simkai.ttf", 20), INK_SOFT)
    p = os.path.join(TMP, "intro.png")
    img.save(p)
    return p


def make_outro():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.line([(W * 0.24, 160), (W * 0.76, 160)], fill=(198, 188, 168), width=2)
    d.line([(W * 0.24, H - 80), (W * 0.76, H - 80)], fill=(198, 188, 168), width=2)
    center_text(d, (0, 200, W, 280), "四 时 有 序", F("STXINGKA.TTF", 76), INK)
    center_text(d, (0, 286, W, 330), "— 感 谢 观 看 —", F("simkai.ttf", 30), CINNABAR)
    lines = [
        "在线预览：https://j2310717843-star.github.io/sishi-youxu/",
        "源码仓库：https://github.com/j2310717843-star/sishi-youxu",
        "",
        "纯手写 HTML5 + CSS3 + 原生 JavaScript · 无任何框架",
        "插图与配乐均由 Python 程序化原创生成",
        "制作人：蒋国豪　｜　17 班　｜　学号 243817311710",
    ]
    y = 380
    for i, ln in enumerate(lines):
        f = F("simkai.ttf", 26 if i < 2 else 22)
        center_text(d, (0, y, W, y + 40), ln, f, INK if i < 2 else INK_SOFT)
        y += 52
    p = os.path.join(TMP, "outro.png")
    img.save(p)
    return p


def make_caption(text, sub):
    img = Image.new("RGBA", (760, 96), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, 759, 95], radius=16, fill=(28, 33, 27, 168))
    d.text((26, 12), text, font=F("simkai.ttf", 34), fill=(245, 240, 226))
    d.text((28, 58), sub, font=F("simkai.ttf", 18), fill=(210, 200, 180))
    p = os.path.join(TMP, "cap_%s.png" % text.replace(" ", "_"))
    img.save(p)
    return p


def run(args):
    print(" ".join(args[:6]), "...")
    subprocess.run(args, check=True)


def clip_from_image(img_path, dur, out_path, vf):
    run([FF, "-y", "-loop", "1", "-framerate", str(FPS), "-i", img_path,
         "-t", "%.2f" % dur, "-vf", vf, "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "26", "-pix_fmt", "yuv420p", "-r", str(FPS), out_path])


def page_clip(page, dur_hold=0.9):
    strip = os.path.join(TOUR, page + ".png")
    im = Image.open(strip)
    ih = im.size[1]
    travel = max(1, ih - VH)
    dur = travel / SPEED + dur_hold
    out = os.path.join(TMP, "clip_%s.mp4" % page)
    vf = ("crop=%d:%d:0:'min(t*%.1f,%d)',scale=%d:%d,setsar=1,format=yuv420p"
          % (W, VH, SPEED, ih - VH, VW, VH))
    clip_from_image(strip, dur, out, vf)
    return out, dur


def main():
    intro = make_intro()
    outro = make_outro()
    segs = []

    p = os.path.join(TMP, "seg_intro.mp4")
    run([FF, "-y", "-loop", "1", "-framerate", str(FPS), "-i", intro, "-t", "5.5",
         "-vf", "scale=%d:%d,fade=t=in:st=0:d=0.8,setsar=1,format=yuv420p" % (VW, VH),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-r", str(FPS), p])
    segs.append(p)

    caps = {
        "index": ("01  首页 · 四时有序", "首屏水墨 · 四季导览 · 文化板块 · 视频演示"),
        "jieqi": ("02  二十四节气 · 节气档案", "四季分组卡片 · 节气筛选 · 二十四节气时间表"),
        "shici": ("03  节气诗词 · 诗中有四时", "图文混排 · 六首节气诗 · 原创古琴配乐"),
        "hudong": ("04  节气互动 · 问答与留言", "知识测验 · 表单校验 · 本地留言板"),
    }
    for pg in ["index", "jieqi", "shici", "hudong"]:
        clip, dur = page_clip(pg)
        cap = make_caption(*caps[pg])
        out = os.path.join(TMP, "seg_%s.mp4" % pg)
        run([FF, "-y", "-i", clip, "-loop", "1", "-i", cap,
             "-filter_complex", "[1:v]scale=608:77[c];[0:v][c]overlay=40:624:format=auto",
             "-t", "%.2f" % dur, "-c:v", "libx264", "-preset", "veryfast", "-crf", "26",
             "-pix_fmt", "yuv420p", "-r", str(FPS), out])
        segs.append(out)

    p = os.path.join(TMP, "seg_outro.mp4")
    run([FF, "-y", "-loop", "1", "-framerate", str(FPS), "-i", outro, "-t", "7.5",
         "-vf", "scale=%d:%d,fade=t=out:st=6.2:d=1.3,setsar=1,format=yuv420p" % (VW, VH),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-r", str(FPS), p])
    segs.append(p)

    lst = os.path.join(TMP, "list.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for s in segs:
            f.write("file '%s'\n" % s.replace("\\", "/"))

    base = os.path.join(TMP, "base.mp4")
    run([FF, "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])

    music = os.path.join(ROOT, "audio", "guqin.mp3")
    final = os.path.join(OUT, "demo.mp4")
    run([FF, "-y", "-i", base, "-stream_loop", "-1", "-i", music,
         "-filter_complex", "[1:a]volume=0.85,afade=t=in:st=0:d=2[a]",
         "-map", "0:v", "-map", "[a]", "-shortest", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", final])

    d = subprocess.run([FF.replace("ffmpeg.exe", "ffprobe.exe"), "-v", "error",
                        "-show_entries", "format=duration,size:stream=width,height,r_frame_rate",
                        "-of", "default=nw=1", final], capture_output=True, text=True)
    print(d.stdout)
    print("size MB %.2f" % (os.path.getsize(final) / 1e6))


if __name__ == "__main__":
    main()
