"""Hilal-Hollow style brand art for The Bot Panel: maroon starry bg, gold serif title, cream pill tagline."""
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

B = "/workspace/projects/8766506d-0599-4d66-bc2e-df0e67ffa738/brand/"
SERIF = B + "PlayfairSC-Black.ttf"
PILLF = B + "Poppins-SemiBold.ttf"
MAROON_C = (110, 18, 42)
MAROON_E = (52, 6, 20)
CREAM = (250, 232, 214)


def maroon_bg(w, h, seed=7):
    bg = Image.new("RGB", (w, h), MAROON_E)
    # radial glow
    glow = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(glow)
    d.ellipse([w * 0.1, h * 0.05, w * 0.9, h * 1.0], fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(min(w, h) * 0.18))
    bg = Image.composite(Image.new("RGB", (w, h), MAROON_C), bg, glow)
    d = ImageDraw.Draw(bg)
    rnd = random.Random(seed)
    for _ in range(int(w * h / 9000)):
        x, y = rnd.randrange(w), rnd.randrange(h)
        r = rnd.choice([1, 1, 1, 2, 2, 3])
        a = rnd.randint(120, 255)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 235, 215, a))
    for _ in range(int(w * h / 120000)):
        x, y = rnd.randrange(w), rnd.randrange(h)
        s = rnd.randint(6, 14)
        d.polygon([(x, y - s), (x + s * 0.22, y - s * 0.22), (x + s, y), (x + s * 0.22, y + s * 0.22),
                   (x, y + s), (x - s * 0.22, y + s * 0.22), (x - s, y), (x - s * 0.22, y - s * 0.22)],
                  fill=(255, 240, 220))
    return bg


def gold_text(text, size, font=SERIF, stroke=None):
    f = ImageFont.truetype(font, size)
    stroke = stroke or max(3, size // 18)
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    l, t, r, b = tmp.textbbox((0, 0), text, font=f, stroke_width=stroke)
    pad = size // 3
    W, H = r - l + pad * 2, b - t + pad * 2
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).text((pad - l, pad - t), text, font=f, fill=255)
    omask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(omask).text((pad - l, pad - t), text, font=f, fill=255, stroke_width=stroke, stroke_fill=255)
    # vertical gold gradient
    grad = Image.new("RGB", (W, H))
    gd = ImageDraw.Draw(grad)
    stops = [(0.0, (255, 244, 200)), (0.45, (236, 190, 100)), (0.55, (196, 134, 52)), (1.0, (255, 214, 140))]
    for y in range(H):
        p = y / max(1, H - 1)
        for i in range(len(stops) - 1):
            if stops[i][0] <= p <= stops[i + 1][0]:
                a, ca = stops[i]; bb, cb = stops[i + 1]
                k = (p - a) / (bb - a)
                gd.line([(0, y), (W, y)], fill=tuple(int(ca[j] + (cb[j] - ca[j]) * k) for j in range(3)))
                break
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (W, H), (20, 0, 6, 0))
    shadow.putalpha(omask.filter(ImageFilter.GaussianBlur(size // 14)))
    out.alpha_composite(shadow, (size // 22, size // 14) if False else (0, 0))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (25, 2, 8, 255)); sh.putalpha(omask.filter(ImageFilter.GaussianBlur(size // 16)))
    sh2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh2.paste(sh, (size // 25, size // 18))
    out.alpha_composite(sh2)
    ol = Image.new("RGBA", (W, H), (58, 26, 8, 255)); ol.putalpha(omask)
    out.alpha_composite(ol)
    g = grad.convert("RGBA"); g.putalpha(mask)
    out.alpha_composite(g)
    return out


def pill(text, size, pad_x=None, pad_y=None):
    f = ImageFont.truetype(PILLF, size)
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    l, t, r, b = tmp.textbbox((0, 0), text, font=f)
    px = pad_x or int(size * 0.9); py = pad_y or int(size * 0.45)
    bw = max(3, size // 12)
    W, H = r - l + px * 2, b - t + py * 2
    im = Image.new("RGBA", (W + 8, H + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, W + 3, H + 3], radius=H // 2, fill=(92, 14, 36, 255), outline=CREAM, width=bw)
    d.text((4 + px - l, 4 + py - t), text, font=f, fill=CREAM)
    return im
