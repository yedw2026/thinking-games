# -*- coding: utf-8 -*-
"""程序合成原创轻快背景音乐（C大调五声音阶，八音盒/钢片琴音色）。
纯数学波形，无采样、无第三方素材，版权零风险。
"""
import numpy as np
import wave
from pathlib import Path

SR = 44100
OUT = Path(__file__).parent / "video" / "bgm.wav"

def note(freq, dur, kind="bell", amp=0.5):
    """生成一个音符波形。kind: bell(八音盒) / bass(低音) / pluck(拨弦)"""
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    if kind == "bell":
        # 基频 + 高次谐波，指数衰减 → 八音盒音色
        wave_ = (np.sin(2 * np.pi * freq * t)
                 + 0.45 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-3 * t)
                 + 0.22 * np.sin(2 * np.pi * freq * 3 * t) * np.exp(-6 * t))
        env = np.exp(-3.2 * t) * (1 - np.exp(-400 * t))
    elif kind == "pluck":
        wave_ = (np.sin(2 * np.pi * freq * t)
                 + 0.3 * np.sin(2 * np.pi * freq * 2 * t))
        env = np.exp(-5 * t) * (1 - np.exp(-300 * t))
    else:  # bass
        wave_ = np.sin(2 * np.pi * freq * t) + 0.2 * np.sin(2 * np.pi * freq * 2 * t)
        env = np.exp(-2.5 * t) * (1 - np.exp(-200 * t))
    return wave_ * env * amp

def place(buf, sig, start_sec):
    i = int(start_sec * SR)
    j = min(i + len(sig), len(buf))
    if i < len(buf):
        buf[i:j] += sig[:j - i]

# C大调音高表
N = {"C4":261.63,"D4":293.66,"E4":329.63,"F4":349.23,"G4":392.00,
     "A4":440.00,"B4":493.88,"C5":523.25,"D5":587.33,"E5":659.25,
     "G5":783.99,"A5":880.00,"C3":130.81,"F3":174.61,"G3":196.00,"A3":220.00}

DUR = 16.0
buf = np.zeros(int(SR * DUR), dtype=np.float64)

# ---- 主旋律：五声音阶轻快跳跃，每音 0.25 秒（八分音符 @120BPM）----
# 4 小节 × 4 拍，每拍两个八分音符
melody = [
    "C5","E5","G5","E5", "D5","E5","G5","A5",
    "G5","E5","C5","D5", "E5","G5","E5","C5",
    "D5","F4","A4","D5", "C5","E5","G5","E5",
    "G5","A5","G5","E5", "D5","C5","D5","E5",
]
step = 0.25
for i, m in enumerate(melody):
    place(buf, note(N[m], 0.45, "bell", 0.42), i * step)

# ---- 伴奏分解和弦：C-Am-F-G 循环，每拍一个音 ----
chords = [
    ["C4","E4","G4"],   # C
    ["A3","C4","E4"],   # Am
    ["F3","A3","C4"],   # F
    ["G3","B4","D5"],   # G
]
beat = 0.5
for bar in range(8):
    ch = chords[bar % 4]
    for k, m in enumerate(ch):
        place(buf, note(N[m], 0.7, "pluck", 0.16), bar * 2.0 + k * beat)

# ---- 低音：每小节根音 ----
roots = ["C3","A3","F3","G3"]
for bar in range(8):
    place(buf, note(N[roots[bar % 4]], 0.9, "bass", 0.3), bar * 2.0)

# ---- 首尾淡入淡出，避免爆音 ----
fade = int(SR * 0.6)
buf[:fade] *= np.linspace(0, 1, fade)
buf[-fade:] *= np.linspace(1, 0, fade)

# 归一化防削波
peak = np.abs(buf).max()
buf = buf / peak * 0.88

# 转 16-bit PCM 立体声（左右完全相同，兼容性最好）
stereo = np.stack([buf, buf], axis=1)
pcm = (stereo * 32767).astype(np.int16)

OUT.parent.mkdir(exist_ok=True)
with wave.open(str(OUT), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())

print("已生成:", OUT)
print("时长: %.1f 秒, 采样率: %d, 峰值: %.3f" % (DUR, SR, np.abs(buf).max()))
print("字节:", OUT.stat().st_size)
