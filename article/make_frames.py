# -*- coding: utf-8 -*-
"""用 PIL 绘制 4 张 1280x720 视频帧，不依赖浏览器。"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

BASE = Path(__file__).parent
OUT = BASE / "video"
OUT.mkdir(exist_ok=True)
IMG = BASE / "images"

W, H = 1280, 720
FONT = "C:/Windows/Fonts/msyh.ttc"
FONT_B = "C:/Windows/Fonts/msyhbd.ttc"
WHITE = (255, 255, 255)
MINT = (124, 240, 210)
PALE = (220, 239, 255)

def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)

def suit_font(size):
    """花色符号专用字体：微软雅黑 TTC 对 ♠♥ 渲染为方框，改用 Arial。"""
    return ImageFont.truetype("C:/Windows/Fonts/arial.ttf", size)

def gradient():
    """蓝绿渐变背景，与文章封面一致。"""
    y = np.linspace(0, 1, W)[None, :, None]
    c1 = np.array([11, 60, 125])
    c2 = np.array([30, 134, 200])
    row = (c1[None, None, :] * (1 - y) + c2[None, None, :] * y).astype(np.uint8)
    arr = np.repeat(row, H, axis=0)
    # 右下角光晕
    yy, xx = np.mgrid[0:H, 0:W]
    glow = np.clip(1 - np.sqrt(((xx - 1180) / 520) ** 2 + ((yy - 120) / 520) ** 2), 0, 1) * 22
    arr = np.clip(arr.astype(float) + glow[:, :, None], 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB")

def tag(d, text, x, y, size=20):
    f = font(size)
    box = d.textbbox((0, 0), text, font=f)
    w = box[2] - box[0] + 44
    d.rounded_rectangle([x, y, x + w, y + size + 22], radius=(size + 22) // 2,
                        outline=(198, 232, 255), width=2)
    d.ellipse([x + 18, y + (size + 18) // 2 - 4, x + 26, y + (size + 18) // 2 + 4], fill=MINT)
    d.text((x + 36, y + 7), text, font=f, fill=(198, 232, 255))

def bullets(d, items, x, y, gap=64, size=26):
    f = font(size)
    for i, t in enumerate(items):
        yy = y + i * gap
        d.rounded_rectangle([x, yy + 9, x + 16, yy + 25], radius=4, fill=MINT)
        d.text((x + 34, yy), t, font=f, fill=(232, 244, 255))

def paste_shot(canvas, path, box_w, cx, cy, cap=None):
    im = Image.open(path).convert("RGB")
    ratio = box_w / im.width
    im = im.resize((box_w, int(im.height * ratio)), Image.LANCZOS)
    pad = 14
    card_h = im.height + pad * 2 + (40 if cap else 0)
    card = Image.new("RGB", (box_w + pad * 2, card_h), WHITE)
    card.paste(im, (pad, pad))
    if cap:
        d = ImageDraw.Draw(card)
        f = font(17)
        b = d.textbbox((0, 0), cap, font=f)
        d.text(((card.width - (b[2] - b[0])) // 2, im.height + pad + 8), cap, font=f, fill=(90, 122, 154))
    # 阴影
    canvas.paste(card, (cx - card.width // 2 + 5, cy - card.height // 2 + 7))
    canvas.paste(card, (cx - card.width // 2, cy - card.height // 2))
    return card

def draw_cards(d):
    """右侧扑克牌与数独九宫格图形。"""
    # 红桃 K（后，旋转不易，直接倾斜排布）
    d.rounded_rectangle([610, 150, 740, 320], radius=10, fill=WHITE, outline=(203, 220, 240), width=2)
    d.text((622, 160), "K", font=font(22, True), fill=(220, 74, 82))
    d.text((624, 190), "♥", font=suit_font(18), fill=(220, 74, 82))
    d.text((690, 270), "♥", font=suit_font(40), fill=(220, 74, 82))
    # 黑桃 A（前）
    d.rounded_rectangle([560, 190, 690, 360], radius=10, fill=WHITE, outline=(188, 207, 230), width=2)
    d.text((572, 200), "A", font=font(22, True), fill=(23, 55, 94))
    d.text((574, 230), "♠", font=suit_font(18), fill=(23, 55, 94))
    d.text((615, 305), "♠", font=suit_font(46), fill=(23, 55, 94))
    # 数独九宫格
    gx, gy, gs = 735, 300, 92
    d.rounded_rectangle([gx, gy, gx + gs, gy + gs], radius=8,
                        fill=(255, 255, 255), outline=(210, 232, 250), width=2)
    for k in (1, 2):
        x = gx + gs * k // 3
        y = gy + gs * k // 3
        d.line([x, gy + 4, x, gy + gs - 4], fill=(150, 190, 225), width=2)
        d.line([gx + 4, y, gx + gs - 4, y], fill=(150, 190, 225), width=2)
    digits = {5: (0, 0), 3: (1, 0), 8: (2, 0), 9: (0, 1), 2: (2, 1), 6: (1, 2), 4: (2, 2)}
    for val, (cx, cy) in digits.items():
        d.text((gx + cx * gs // 3 + gs // 6 - 6, gy + cy * gs // 3 + gs // 6 - 10),
               str(val), font=font(18, True), fill=(23, 55, 94))

# ---------- 帧1 片头 ----------
im = gradient()
d = ImageDraw.Draw(im)
tag(d, "离线 · 单机 · 无广告", 78, 150)
d.text((78, 220), "没网也能玩", font=font(80, True), fill=WHITE)
d.text((78, 330), "两款智力游戏", font=font(80, True), fill=MINT)
d.text((82, 470), "24 点 × 数独闯关　一个文件，双击就玩", font=font(28), fill=PALE)
draw_cards(d)
im.save(OUT / "frame1.png")

# ---------- 帧2 24点 ----------
im = gradient()
paste_shot(im, IMG / "p24_main.png", 360, 1010, 360, "A=1  J=11  Q=12  K=13")
d = ImageDraw.Draw(im)
d.text((78, 150), "24 点：", font=font(50, True), fill=WHITE)
d.text((78 + 150, 150), "四张牌凑出 24", font=font(50, True), fill=MINT)
bullets(d, ["练四则运算、先后顺序、括号", "每题保证有解，不浪费时间",
            "看答案：列出全部不同解法", "四档难度，循序渐进", "历史战绩只存本机"], 82, 265, 70, 26)
d.text((82, 640), "52 张矢量牌面 · 精确分数运算", font=font(21), fill=(188, 217, 245))
im.save(OUT / "frame2.png")

# ---------- 帧3 数独 ----------
im = gradient()
paste_shot(im, IMG / "sudoku_main.png", 560, 340, 370, "十级难度 · 标准 / 极限双档")
d = ImageDraw.Draw(im)
d.text((650, 150), "数独闯关：", font=font(46, True), fill=WHITE)
d.text((650, 215), "十级逐级解锁", font=font(46, True), fill=MINT)
bullets(d, ["练逻辑推理与专注力", "题目随机生成，唯一解校验",
            "撤销、笔记、提示、检查", "自动存盘，随时接着玩", "极限档最高仅 17 个已知数"],
        654, 320, 66, 24)
im.save(OUT / "frame3.png")

# ---------- 帧4 片尾 ----------
im = gradient()
d = ImageDraw.Draw(im)
tag(d, "下载之后，永远不需要网络", 400, 120)
b = d.textbbox((0, 0), "两条路，拿到本地", font=font(60, True))
d.text(((W - (b[2] - b[0])) // 2, 195), "两条路，拿到本地", font=font(60, True), fill=WHITE)
url = "github.com/yedw2026/thinking-games"
uf = font(26)
b = d.textbbox((0, 0), url, font=uf)
uw = b[2] - b[0]
d.rounded_rectangle([(W - uw) // 2 - 26, 305, (W + uw) // 2 + 26, 365],
                    radius=12, fill=(255, 255, 255))
d.text(((W - uw) // 2, 315), url, font=uf, fill=(21, 89, 180))
for i, line in enumerate(["① 单文件：点进游戏 → Raw → Ctrl+S 另存",
                          "② 整包：Code → Download ZIP → 解压双击"]):
    f = font(24)
    bb = d.textbbox((0, 0), line, font=f)
    d.text(((W - (bb[2] - bb[0])) // 2, 395 + i * 46), line, font=f, fill=(220, 239, 255))
mail = "网址打不开？留言区留言并私信留邮箱，我统一发送"
mf = font(20)
mb = d.textbbox((0, 0), mail, font=mf)
mw = mb[2] - mb[0]
d.rounded_rectangle([(W - mw) // 2 - 22, 510, (W + mw) // 2 + 22, 562],
                    radius=10, fill=(8, 50, 110))
d.text(((W - mw) // 2, 522), mail, font=mf, fill=(207, 230, 255))
im.save(OUT / "frame4.png")

print("已生成 4 帧：", [p.name for p in sorted(OUT.glob('frame*.png'))])
for p in sorted(OUT.glob('frame*.png')):
    print(p.name, Image.open(p).size)
