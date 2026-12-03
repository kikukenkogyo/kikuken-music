# 菊建ミュージックのアイコンを作る（キクペディア＋ヘッドホン＋音符）。python tools/make_icon.py
import os
from PIL import Image, ImageDraw, ImageFilter
K = os.path.expanduser('~/Documents/kikuken-line-bot/docs/chara3d/k5/k_wink.png')
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 2048


def main():
    bg = Image.new('RGB', (S, S), (24, 18, 34))
    d = ImageDraw.Draw(bg)
    for y in range(S):                                       # 上が濃い紫、下がピンク
        t = y / S
        d.line((0, y, S, y), fill=(int(52 + 180 * t), int(20 + 22 * t), int(78 + 52 * t)))
    for j, y in enumerate(range(-60, S + 200, 300)):          # 水玉
        for x in range(-100 + (150 if j % 2 else 0), S + 200, 300):
            r = 46
            o = Image.new('L', (2 * r, 2 * r), 0)
            ImageDraw.Draw(o).ellipse((0, 0, 2 * r, 2 * r), fill=38)
            bg.paste((255, 255, 255), (x - r, y - r), o)
    k = Image.open(K).convert('RGBA')
    k = k.crop(k.getbbox())
    w = int(S * 0.64)
    k = k.resize((w, int(k.height * w / k.width)), Image.LANCZOS)
    cx, cy = S // 2, int(S * 0.545)
    L = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    L.alpha_composite(k, (cx - k.width // 2, cy - k.height // 2))
    sh = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 150), (0, 40), L.split()[3].filter(ImageFilter.GaussianBlur(40)))
    out = bg.convert('RGBA')
    out.alpha_composite(sh)
    R = int(S * 0.365)                                       # ヘッドホンのバンド（顔の後ろ）
    by = cy + 10
    H = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    h = ImageDraw.Draw(H)
    h.arc((cx - R, by - R, cx + R, by + R), 182, 358, fill=(250, 250, 252, 255), width=92)
    h.arc((cx - R + 24, by - R + 24, cx + R - 24, by + R - 24), 182, 358, fill=(205, 205, 216, 255), width=22)
    out.alpha_composite(H)
    out.alpha_composite(L)
    C = Image.new('RGBA', (S, S), (0, 0, 0, 0))               # 耳あて（顔の前）
    c = ImageDraw.Draw(C)
    for s in (-1, 1):
        x = cx + s * (R - 40)
        c.rounded_rectangle((x - 112, by - 190, x + 112, by + 230), 110, fill=(250, 250, 252, 255))
        c.rounded_rectangle((x - 74, by - 146, x + 74, by + 186), 74, fill=(236, 38, 116, 255))
        c.rounded_rectangle((x - 46, by - 112, x - 14, by + 40), 16, fill=(255, 150, 190, 255))
    out.alpha_composite(C)
    n = ImageDraw.Draw(out)                                   # 音符
    x, y, u = int(S * .775), int(S * .115), 1.0
    for dx, dy in ((0, 0), (170, -30)):
        n.ellipse((x + dx - 70, y + dy + 190, x + dx + 50, y + dy + 285), fill=(255, 222, 60))
        n.rectangle((x + dx + 22, y + dy + 10, x + dx + 50, y + dy + 240), fill=(255, 222, 60))
    n.polygon([(x + 22, y + 10), (x + 220, y - 25), (x + 220, y + 40), (x + 22, y + 75)], fill=(255, 222, 60))
    out = out.convert('RGB')
    for z in (512, 192, 180):
        out.resize((z, z), Image.LANCZOS).save(os.path.join(HERE, f'icon-{z}.png'))


main()
