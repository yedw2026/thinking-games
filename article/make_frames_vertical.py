# -*- coding: utf-8 -*-
"""绘制 4 张 1080x1920 竖版视频帧（手机纵向观看），不依赖浏览器。"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

BASE = Path(__file__).parent
OUT = BASE / "video"
OUT.mkdir(exist_ok=True)
IMG = BASE / "images"

W, H = 1080, 1920
FONT = "C:/Windows/Fonts/msyh.ttc"
FONT_B = "C:/Windows/Fonts/msyhbd.ttc"
WHITE = (255, 255, 255)
MINT = (124, 240, 210)
PALE = (220, 239, 255)

def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)

def suit_font(size):
    return ImageFont.truetype("C:/Windows/Fonts/arial.ttf", size)

def gradient():
    """纵向渐变：上深蓝 → 下亮蓝。"""
    y = np.linspace(0, 1, H)[:, None]
    c1 = np.array([9, 52, 112])
    c2 = np.array([30, 134, 200])
    col = (c1[None, :] * (1 - y) + c2[None, :] * y).astype(np.uint8)
    arr = np.repeat(col[:, None, :], W, axis=1)
    yy, xx = np.mgrid[0:H, 0:W]
    glow = np.clip(1 - np.sqrt(((xx - 900) / 620) ** 2 + ((yy - 300) / 620) ** 2), 0, 1) * 20
    arr = np.clip(arr.astype(float) + glow[:, :, None], 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB")

def tag(d, text, x, y, size=26):
    f = font(size)
    b = d.textbbox((0, 0), text, font=f)
    w = b[2] - b[0] + 56
    d.rounded_rectangle([x, y, x + w, y + size + 28], radius=(size + 28) // 2,
                        outline=(198, 232, 255), width=2)
    d.ellipse([x + 22, y + (size + 24) // 2 - 5, x + 32, y + (size + 24) // 2 + 5], fill=MINT)
    d.text((x + 42, y + 9), text, font=f, fill=(198, 232, 255))

def center_text(d, text, y, f, fill, x=W // 2):
    b = d.textbbox((0, 0), text, font=f)
    d.text((x - (b[2] - b[0]) // 2, y), text, font=f, fill=fill)

def bullets(d, items, x, y, gap=104, size=44):
    f = font(size)
    for i, t in enumerate(items):
        yy = y + i * gap
        d.rounded_rectangle([x, yy + 16, x + 28, yy + 44], radius=7, fill=MINT)
        d.text((x + 52, yy), t, font=f, fill=(232, 244, 255))

def paste_shot(canvas, path, target_w, cx, cy, cap=None, cap_size=28):
    im = Image.open(path).convert("RGB")
    # 自动裁掉截图底部大片纯色空白（游戏页内容不到整屏高）
    arr = np.array(im)
    bg = np.median(arr[-10:].reshape(-1, 3), axis=0)
    diff = np.abs(arr.astype(int) - bg).mean(axis=(1, 2))
    rows = np.where(diff > 8)[0]
    if len(rows):
        im = im.crop((0, 0, im.width, min(int(rows.max()) + 8, im.height)))
    ratio = target_w / im.width
    im = im.resize((target_w, int(im.height * ratio)), Image.LANCZOS)
    pad = 18
    card_h = im.height + pad * 2 + (58 if cap else 0)
    card = Image.new("RGB", (target_w + pad * 2, card_h), WHITE)
    card.paste(im, (pad, pad))
    if cap:
        d = ImageDraw.Draw(card)
        f = font(cap_size)
        b = d.textbbox((0, 0), cap, font=f)
        d.text(((card.width - (b[2] - b[0])) // 2, im.height + pad + 12), cap, font=f, fill=(90, 122, 154))
    x0 = cx - card.width // 2
    y0 = cy - card.height // 2
    canvas.paste(card, (x0 + 7, y0 + 9))
    canvas.paste(card, (x0, y0))
    return card

def draw_cards(d):
    """片头图形：两张扑克牌 + 数独九宫格（居中偏下）。"""
    # 红桃 K（后）
    d.rounded_rectangle([560, 1180, 760, 1440], radius=14, fill=WHITE, outline=(203, 220, 240), width=3)
    d.text((578, 1196), "K", font=font(30, True), fill=(220, 74, 82))
    d.text((580, 1234), "♥", font=suit_font(26), fill=(220, 74, 82))
    d.text((672, 1370), "♥", font=suit_font(54), fill=(220, 74, 82))
    # 黑桃 A（前）
    d.rounded_rectangle([480, 1250, 680, 1510], radius=14, fill=WHITE, outline=(188, 207, 230), width=3)
    d.text((498, 1266), "A", font=font(30, True), fill=(23, 55, 94))
    d.text((500, 1304), "♠", font=suit_font(26), fill=(23, 55, 94))
    d.text((548, 1418), "♠", font=suit_font(62), fill=(23, 55, 94))
    # 数独九宫格
    gx, gy, gs = 690, 1360, 120
    d.rounded_rectangle([gx, gy, gx + gs, gy + gs], radius=10,
                        fill=WHITE, outline=(210, 232, 250), width=3)
    for k in (1, 2):
        d.line([gx + gs * k // 3, gy + 6, gx + gs * k // 3, gy + gs - 6], fill=(150, 190, 225), width=3)
        d.line([gx + 6, gy + gs * k // 3, gx + gs - 6, gy + gs * k // 3], fill=(150, 190, 225), width=3)
    digits = {5:(0,0), 3:(1,0), 8:(2,0), 9:(0,1), 2:(2,1), 6:(1,2), 4:(2,2)}
    for val, (cx, cy) in digits.items():
        d.text((gx + cx * gs // 3 + gs // 6 - 8, gy + cy * gs // 3 + gs // 6 - 14),
               str(val), font=font(24, True), fill=(23, 55, 94))

# ---------- 帧1 片头 ----------
im = gradient()
d = ImageDraw.Draw(im)
tag(d, "离线 · 单机 · 无广告", 90, 300)
center_text(d, "没网也能玩", 420, font(96, True), WHITE)
center_text(d, "两款智力游戏", 560, font(96, True), MINT)
center_text(d, "24 点 × 数独闯关", 760, font(40), PALE)
center_text(d, "一个文件，双击就玩", 830, font(40), PALE)
draw_cards(d)
center_text(d, "适合小学生的课外智力练习", 1660, font(34), (188, 217, 245))
im.save(OUT / "frame_v1.png")

# ---------- 帧2 24点 ----------
im = gradient()
paste_shot(im, IMG / "p24_main.png", 520, W // 2, 900, "A=1  J=11  Q=12  K=13", 26)
d = ImageDraw.Draw(im)
center_text(d, "24 点", 160, font(84, True), WHITE)
center_text(d, "四张牌凑出 24", 290, font(56, True), MINT)
bullets(d, ["练四则运算、先后顺序、括号", "每题有解，看全部解法",
            "四档难度，循序渐进", "历史战绩只存本机"], 110, 1380, 108, 42)
center_text(d, "52 张矢量牌面 · 精确分数运算", 1855, font(30), (188, 217, 245))
im.save(OUT / "frame_v2.png")

# ---------- 帧3 数独 ----------
im = gradient()
paste_shot(im, IMG / "sudoku_main.png", 900, W // 2, 820, "十级难度 · 标准 / 极限双档", 30)
d = ImageDraw.Draw(im)
center_text(d, "数独闯关", 160, font(84, True), WHITE)
center_text(d, "十级逐级解锁", 290, font(56, True), MINT)
bullets(d, ["练逻辑推理与专注力", "随机生成，唯一解校验",
            "撤销、笔记、提示、检查", "自动存盘，随时接着玩"], 110, 1390, 112, 42)
im.save(OUT / "frame_v3.png")

# ---------- 帧4 片尾 ----------
im = gradient()
d = ImageDraw.Draw(im)
tag(d, "下载之后，永远不需要网络", 230, 360)
center_text(d, "两条路", 620, font(96, True), WHITE)
center_text(d, "拿到本地", 760, font(96, True), MINT)
url = "github.com/yedw2026/thinking-games"
uf = font(38)
b = d.textbbox((0, 0), url, font=uf)
uw = b[2] - b[0]
d.rounded_rectangle([(W - uw) // 2 - 34, 1020, (W + uw) // 2 + 34, 1110], radius=16, fill=WHITE)
center_text(d, url, 1038, uf, (21, 89, 180))
for i, line in enumerate(["① 单文件：Raw → Ctrl+S 另存", "② 整包：Code → Download ZIP"]):
    f = font(38)
    center_text(d, line, 1200 + i * 84, f, PALE)
mail = "网址打不开？"
center_text(d, mail, 1480, font(38), WHITE)
mail2 = "留言区留言并私信留邮箱"
center_text(d, mail2, 1550, font(38), WHITE)
mail3 = "我统一发送"
center_text(d, mail3, 1620, font(38), MINT)
im.save(OUT / "frame_v4.png")

print("已生成竖版 4 帧：")
for p in sorted(OUT.glob('frame_v*.png')):
    print(" ", p.name, Image.open(p).size)
