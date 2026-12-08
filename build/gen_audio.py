# -*- coding: utf-8 -*-
"""原创古琴风格背景音乐合成（无版权素材，程序化生成）。"""
import os, wave
import numpy as np

ROOT = r"E:\deepseek\web-final-project"
OUT = os.path.join(ROOT, "audio")
SR = 44100
DUR = 42.0
rng = np.random.default_rng(24)

# 五声音阶（D 宫）：宫商角徵羽
base = {"D3": 146.83, "E3": 164.81, "F#3": 185.00, "A3": 220.00, "B3": 246.94,
        "D4": 293.66, "E4": 329.63, "F#4": 369.99, "A4": 440.00, "B4": 493.88, "D5": 587.33}


def pluck(freq, dur, amp=0.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    # 拨弦：谐波叠加 + 指数衰减 + 轻微失谐
    sig = np.zeros(n)
    for h, a in [(1, 1.0), (2, 0.45), (3, 0.22), (4, 0.12), (5, 0.06), (6, 0.03)]:
        det = 1 + rng.normal(0, 0.0006)
        sig += a * np.sin(2 * np.pi * freq * h * det * t)
    env = np.exp(-t / (dur * 0.32))
    # 起音
    atk = int(0.012 * SR)
    env[:atk] *= np.linspace(0, 1, atk)
    # 轻微揉弦
    vib = 1 + 0.0035 * np.sin(2 * np.pi * 4.5 * t) * np.clip(t / 0.25, 0, 1)
    sig = sig * env * vib * amp
    return sig


buf = np.zeros(int(DUR * SR))

# 低音持续声（气声）
t_all = np.arange(len(buf)) / SR
drone = 0.05 * np.sin(2 * np.pi * base["D3"] * 0.5 * t_all) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t_all))
drone += 0.025 * np.sin(2 * np.pi * base["A3"] * 0.5 * t_all) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.037 * t_all + 1))
buf += drone

# 旋律安排（音名，起始秒，时值）
melody = [
    ("D4", 0.0, 4.0), ("A3", 1.6, 4.0), ("F#4", 3.2, 4.5),
    ("E4", 5.4, 3.5), ("D4", 7.0, 4.5), ("B3", 9.0, 4.0),
    ("A3", 11.0, 4.5), ("D4", 13.0, 4.0), ("F#4", 15.0, 4.5),
    ("A4", 17.2, 4.0), ("F#4", 19.0, 4.5), ("E4", 21.0, 4.0),
    ("D4", 23.2, 4.5), ("B3", 25.4, 4.0), ("A3", 27.4, 4.5),
    ("D4", 29.6, 4.5), ("F#4", 31.8, 4.0), ("A4", 33.6, 4.5),
    ("B4", 35.8, 4.2), ("A4", 37.4, 5.0), ("D5", 39.2, 5.5),
]
for name, st, du in melody:
    s = pluck(base[name], du, amp=0.42 if base[name] > 300 else 0.5)
    i = int(st * SR)
    j = min(len(buf), i + len(s))
    buf[i:j] += s[:j - i]
    # 五度泛音装饰（低八度）
    if rng.random() < 0.4:
        s2 = pluck(base[name] / 2, du * 0.8, amp=0.16)
        k = min(len(buf), i + len(s2))
        buf[i:k] += s2[:k - i]

# 简易混响：指数衰减噪声作为脉冲响应（FFT 快速卷积）
ir_len = int(1.6 * SR)
ir_t = np.arange(ir_len) / SR
ir = rng.normal(0, 1, ir_len) * np.exp(-ir_t / 0.45)
ir[:int(0.02 * SR)] = 0
ir = ir / np.sqrt(np.sum(ir ** 2))
n = len(buf) + ir_len - 1
N = 1 << (n - 1).bit_length()
wet = np.fft.irfft(np.fft.rfft(buf, N) * np.fft.rfft(ir, N), N)[:len(buf)]
buf = buf + 0.30 * wet

# 淡入淡出
fade = int(1.5 * SR)
buf[:fade] *= np.linspace(0, 1, fade)
buf[-int(3 * SR):] *= np.linspace(1, 0, int(3 * SR))

buf = buf / (np.max(np.abs(buf)) + 1e-9) * 0.86
stereo = np.stack([buf, np.roll(buf, int(0.008 * SR))], axis=1)  # 轻微立体声
data = (np.clip(stereo, -1, 1) * 32767).astype("<i2")

os.makedirs(OUT, exist_ok=True)
with wave.open(os.path.join(OUT, "guqin.wav"), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(data.tobytes())
print("WAV OK", os.path.getsize(os.path.join(OUT, "guqin.wav")))
