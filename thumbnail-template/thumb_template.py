#!/usr/bin/env python3
"""Channel thumbnail renderer.

Reference layout: big 3D Arabic title with glow (top-left), tool cards with icons,
optional gold «١٠٠٪ مجانية» seal, dark navy gradient with bokeh and light streaks,
and the recurring presenter on the right pointing at the title.

The presenter is one fixed AI-generated character (presenter/README.md). Every
thumbnail reuses the same face/build/outfit/lighting.

Usage:
  python3 thumb_render.py            # renders the single CONFIG below
  python3 thumb_batch.py             # renders the whole channel list
"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "frames")
PRESENTER_RAW = os.path.join(HERE, "presenter_base.png")
PRESENTER_CUT = os.path.join(HERE, "presenter_cut.png")
W, H = 1280, 720

AR_BLACK = "/usr/share/fonts/truetype/noto/NotoKufiArabic-Black.ttf"
AR_SANS = "/usr/share/fonts/truetype/noto/NotoSansArabic-Black.ttf"
LA_BLACK = "/usr/share/fonts/truetype/noto/NotoSans-Black.ttf"
GOLD = (255, 197, 61)

ARABIC = set("ابتثجحخدذرزسشصضطظعغفقكلمنهويىءأإآؤئةًٌٍَُِّْـ")


def has_ar(s):
    return any(c in ARABIC for c in s)


def f(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- background
def background():
    y = np.linspace(0, 1, H)[:, None]
    top = np.array([12, 30, 58]); mid = np.array([7, 16, 32]); bot = np.array([4, 9, 18])
    grad = np.where(y < 0.45, top + (mid - top) * (y / 0.45), mid + (bot - mid) * ((y - 0.45) / 0.55))
    base = np.repeat(grad[:, None, :], W, axis=1)
    img = Image.fromarray(base.astype(np.uint8), "RGB").convert("RGBA")
    yy, xx = np.mgrid[0:H, 0:W]

    def radial(cx, cy, r, colour, strength):
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
        a = np.clip(1 - d, 0, 1) ** 2 * strength
        layer = np.zeros((H, W, 4), dtype=np.uint8)
        layer[..., 0] = colour[0]; layer[..., 1] = colour[1]; layer[..., 2] = colour[2]
        layer[..., 3] = (a * 255).astype(np.uint8)
        return Image.fromarray(layer, "RGBA")

    img = Image.alpha_composite(img, radial(1120, 260, 640, (30, 132, 190), 1.0))
    img = Image.alpha_composite(img, radial(90, 720, 560, (206, 112, 26), 0.62))
    img = Image.alpha_composite(img, radial(600, 300, 760, (20, 46, 88), 0.55))

    st = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    for x0, y0, ang, ln, col, wd in [
            (250, 780, -56, 950, (110, 220, 255), 4),
            (430, 830, -48, 950, (255, 190, 90), 3),
            (1010, 800, -72, 760, (110, 220, 255), 3),
            (110, 660, -38, 760, (255, 190, 90), 2),
            (700, 850, -60, 900, (150, 225, 255), 2),
            (860, 150, -35, 600, (90, 200, 255), 2)]:
        a = math.radians(ang)
        sd.line([x0, y0, x0 + ln * math.cos(a), y0 + ln * math.sin(a)], fill=col + (60,), width=wd)
    img = Image.alpha_composite(img, st.filter(ImageFilter.GaussianBlur(7)))

    random.seed(11)
    bok = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bok)
    for _ in range(70):
        cx = random.randint(-60, W + 60); cy = random.randint(-60, H + 60)
        r = random.randint(4, 30)
        c = random.choice([(110, 210, 255), (255, 196, 100), (130, 165, 255), (255, 255, 255)])
        a = random.randint(14, 55)
        bd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c + (a,))
    img = Image.alpha_composite(img, bok.filter(ImageFilter.GaussianBlur(4)))
    return img


# ---------------------------------------------------------------- presenter
def person(target_h):
    if os.path.exists(PRESENTER_CUT):
        cut = Image.open(PRESENTER_CUT).convert("RGBA")
        scale = target_h / cut.height
        return cut.resize((int(cut.width * scale), target_h), Image.LANCZOS)
    im = Image.open(PRESENTER_RAW).convert("RGB")
    a = np.asarray(im).astype(np.int16)
    near_white = (a.min(axis=2) > 238)
    lab, n = ndimage.label(~near_white)
    sizes = ndimage.sum(~near_white, lab, range(1, n + 1))
    mask = (lab == (np.argmax(sizes) + 1))
    mask = ndimage.binary_fill_holes(mask)
    mask = ndimage.binary_closing(mask, np.ones((5, 5)))
    mask = ndimage.binary_opening(mask, np.ones((3, 3)))
    mask = ndimage.binary_erosion(mask, np.ones((5, 5)), iterations=1)
    soft = ndimage.gaussian_filter(mask.astype(np.float32), 1.1)
    alpha = np.clip((soft - 0.25) / 0.45, 0, 1)
    cut = im.convert("RGBA")
    cut.putalpha(Image.fromarray((alpha * 255).astype(np.uint8), "L"))
    cut = cut.crop(cut.getbbox())
    cut.save(PRESENTER_CUT)
    scale = target_h / cut.height
    return cut.resize((int(cut.width * scale), target_h), Image.LANCZOS)


# ---------------------------------------------------------------- text
def parse_runs(spec):
    """Split a mixed string into script runs by character class.
    Braces are stripped; ASCII chars go to the Latin font, the rest to Arabic."""
    if isinstance(spec, list):
        return spec
    spec = spec.replace("{", "").replace("}", "")
    runs, buf, cur = [], "", None
    for c in spec:
        if c.isspace():
            cls = cur or "ar"
        elif ord(c) < 128:
            cls = "la"
        else:
            cls = "ar"
        if cur is None:
            cur = cls
        if cls != cur and not c.isspace():
            runs.append((buf, cur))
            buf, cur = "", cls
        buf += c
    if buf:
        runs.append((buf, cur or "ar"))
    return runs


def draw_runs(runs, fonts, pad=10, tracking=0):
    """Lay runs right-to-left with an explicit gap at every run boundary, so raqm
    cannot trim a space that lands on a paragraph edge."""
    gap = max(fonts[k].size for k in fonts) * 0.30
    items = []
    for text, kind in runs:
        core = text.strip()
        if not core:
            continue
        w = fonts[kind].getlength(core, direction="rtl" if kind == "ar" else "ltr",
                                  language="ar" if kind == "ar" else None)
        items.append((core, kind, w))
    asc = max(fonts[k].getmetrics()[0] for k in fonts)
    desc = max(fonts[k].getmetrics()[1] for k in fonts)
    total = int(sum(i[2] for i in items) + gap * max(0, len(items) - 1)) + pad * 2
    img = Image.new("L", (total, asc + desc + pad * 2), 0)
    d = ImageDraw.Draw(img)
    x = total - pad
    for i, (core, kind, w) in enumerate(items):
        x -= w
        d.text((x, pad + asc), core, font=fonts[kind], fill=255, anchor="ls",
               direction="rtl" if kind == "ar" else "ltr",
               language="ar" if kind == "ar" else None)
        x -= gap
    return img


def fit_runs(spec, fontspec, max_w, start, floor=22):
    runs = parse_runs(spec)
    size = start
    while size > floor:
        fonts = {k: f(p, size) for k, p in fontspec.items()}
        m = draw_runs(runs, fonts, pad=0)
        if m.size[0] <= max_w:
            return m, size
        size -= 2
    return m, size


def three_d(mask, accent, face_top, face_bottom, depth=10, glow=1.0):
    w, h = mask.size
    pad = 80
    canvas = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    gm = Image.new("L", canvas.size, 0); gm.paste(mask, (pad, pad))
    for radius, alpha in ((40, 0.5), (16, 0.85)):
        g = gm.filter(ImageFilter.GaussianBlur(radius))
        col = Image.new("RGBA", canvas.size, accent + (0,))
        col.putalpha(g.point(lambda v, a=alpha: int(v * a * glow)))
        canvas = Image.alpha_composite(canvas, col)
    dark = tuple(int(c * 0.30) for c in face_bottom)
    ext = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    for i in range(depth, 0, -1):
        layer = Image.new("RGBA", canvas.size, dark + (0,))
        layer.putalpha(gm)
        ext.alpha_composite(layer, (0, i))
    canvas = Image.alpha_composite(canvas, ext)
    grad = Image.new("RGB", canvas.size, (0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(canvas.size[1]):
        t = y / canvas.size[1]
        gd.line([(0, y), (canvas.size[0], y)],
                fill=tuple(int(face_top[i] + (face_bottom[i] - face_top[i]) * t) for i in range(3)))
    face = grad.convert("RGBA"); face.putalpha(gm)
    canvas = Image.alpha_composite(canvas, face)
    return canvas, pad


# ---------------------------------------------------------------- cards
ICON_COLOURS = {
    "grid": ((52, 211, 153), (5, 150, 105)),
    "db": ((96, 165, 250), (29, 78, 216)),
    "chart": ((251, 191, 36), (217, 119, 6)),
    "code": ((167, 139, 250), (109, 40, 217)),
    "gear": ((244, 114, 182), (147, 51, 234)),
    "table": ((56, 189, 248), (2, 132, 199)),
    "search": ((45, 212, 191), (13, 148, 136)),
    "spark": ((248, 113, 113), (185, 28, 28)),
}

TOOL_STYLE = {
    "julius ai": ("spark", (167, 139, 250), (109, 40, 217)),
    "powerdrill bloom": ("gear", (96, 165, 250), (29, 78, 216)),
    "quadratic": ("grid", (52, 211, 153), (5, 150, 105)),
    "gigasheet": ("table", (244, 114, 182), (147, 51, 234)),
    "excel": ("grid", (52, 211, 153), (5, 150, 105)),
    "power bi": ("chart", (251, 191, 36), (217, 119, 6)),
    "tableau": ("chart", (56, 189, 248), (2, 132, 199)),
    "python": ("code", (96, 165, 250), (29, 78, 216)),
    "sql": ("db", (96, 165, 250), (29, 78, 216)),
    "n8n": ("gear", (244, 114, 182), (147, 51, 234)),
    "gemini": ("spark", (96, 165, 250), (29, 78, 216)),
    "claude": ("spark", (251, 146, 60), (194, 65, 12)),
    "pivot table": ("table", (56, 189, 248), (2, 132, 199)),
    "داشبورد": ("chart", (251, 191, 36), (217, 119, 6)),
    "charts": ("chart", (251, 191, 36), (217, 119, 6)),
    "إحصاء": ("chart", (52, 211, 153), (5, 150, 105)),
    "متوسط": ("chart", (52, 211, 153), (5, 150, 105)),
    "انحراف معياري": ("chart", (56, 189, 248), (2, 132, 199)),
    "ارتباط": ("chart", (167, 139, 250), (109, 40, 217)),
    "توزيع": ("chart", (251, 191, 36), (217, 119, 6)),
    "عينة": ("search", (45, 212, 191), (13, 148, 136)),
    "بيانات": ("db", (96, 165, 250), (29, 78, 216)),
    "أنواع البيانات": ("db", (96, 165, 250), (29, 78, 216)),
    "تنضيف بيانات": ("gear", (244, 114, 182), (147, 51, 234)),
    "ماكرو": ("gear", (244, 114, 182), (147, 51, 234)),
    "خريطة": ("search", (45, 212, 191), (13, 148, 136)),
    "نشر": ("gear", (56, 189, 248), (2, 132, 199)),
    "أمان": ("gear", (248, 113, 113), (185, 28, 28)),
    "مقابلة": ("search", (251, 191, 36), (217, 119, 6)),
    "cv": ("search", (52, 211, 153), (5, 150, 105)),
    "مجاني": ("spark", (251, 191, 36), (217, 119, 6)),
    "looker studio": ("chart", (56, 189, 248), (2, 132, 199)),
    "google sheets": ("grid", (52, 211, 153), (5, 150, 105)),
    "make": ("gear", (244, 114, 182), (147, 51, 234)),
    "pandas": ("code", (96, 165, 250), (29, 78, 216)),
    "smollm2": ("code", (167, 139, 250), (109, 40, 217)),
    "lora": ("code", (251, 146, 60), (194, 65, 12)),
    "api": ("code", (96, 165, 250), (29, 78, 216)),
    "sort": ("table", (56, 189, 248), (2, 132, 199)),
    "filter": ("search", (45, 212, 191), (13, 148, 136)),
    "if": ("code", (52, 211, 153), (5, 150, 105)),
    "vlookup": ("table", (52, 211, 153), (5, 150, 105)),
    "sumifs": ("table", (251, 191, 36), (217, 119, 6)),
    "database": ("db", (96, 165, 250), (29, 78, 216)),
}

TOOL_ICONS = {
    "excel": "grid", "calc": "grid", "libreoffice calc": "grid", "google sheets": "grid",
    "sheets": "grid", "pivot table": "grid", "tableau": "chart", "power bi": "chart",
    "dax": "chart", "power query": "gear", "looker studio": "chart", "داشبورد": "chart",
    "charts": "chart", "sql": "db", "database": "db", "select": "db", "where": "db",
    "join": "db", "group by": "db", "cte": "db", "views": "db", "subquery": "db",
    "window functions": "db", "over": "db", "python": "code", "pandas": "code",
    "smollm2": "code", "lora": "code", "api": "code", "n8n": "gear", "make": "gear",
    "gemini": "spark", "claude": "spark", "copilot": "spark", "rag": "search",
    "memory": "gear", "open-meteo": "search", "أمان": "gear", "نشر": "gear",
}


def icon(kind, size=52, colours=None):
    c1, c2 = colours or ICON_COLOURS.get(kind, ICON_COLOURS["grid"])
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y in range(size):
        t = y / size
        d.line([(0, y), (size, y)],
               fill=tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)) + (255,))
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], radius=12, fill=255)
    im.putalpha(mask)
    d = ImageDraw.Draw(im)
    cx = cy = size / 2
    s = size
    if kind == "grid":
        d.rounded_rectangle([s * .19, s * .19, s * .81, s * .81], radius=5, outline=(255, 255, 255, 255), width=3)
        d.line([cx, s * .19, cx, s * .81], fill=(255, 255, 255, 255), width=3)
        d.line([s * .19, cy, s * .81, cy], fill=(255, 255, 255, 255), width=3)
    elif kind == "db":
        d.ellipse([s * .24, s * .16, s * .76, s * .34], fill=(255, 255, 255, 255))
        d.rectangle([s * .24, s * .25, s * .76, s * .72], fill=(255, 255, 255, 255))
        d.ellipse([s * .24, s * .63, s * .76, s * .81], fill=(255, 255, 255, 255))
        for yy in (.45, .58):
            d.line([s * .24, s * yy, s * .76, s * yy], fill=c2 + (255,), width=2)
    elif kind == "chart":
        for i, h in enumerate((.30, .48, .64)):
            x = s * (.24 + i * .19)
            d.rounded_rectangle([x, s * (.82 - h), x + s * .13, s * .82], radius=2, fill=(255, 255, 255, 255))
    elif kind == "code":
        d.line([s * .38, s * .30, s * .22, s * .50, s * .38, s * .70], fill=(255, 255, 255, 255), width=4, joint="curve")
        d.line([s * .62, s * .30, s * .78, s * .50, s * .62, s * .70], fill=(255, 255, 255, 255), width=4, joint="curve")
    elif kind == "gear":
        for i in range(8):
            a = math.radians(i * 45)
            d.line([cx + 6 * math.cos(a), cy + 6 * math.sin(a),
                    cx + 16 * math.cos(a), cy + 16 * math.sin(a)], fill=(255, 255, 255, 255), width=3)
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(255, 255, 255, 255))
    elif kind == "table":
        d.rounded_rectangle([s * .18, s * .22, s * .82, s * .78], radius=4, outline=(255, 255, 255, 255), width=3)
        d.rectangle([s * .18, s * .22, s * .82, s * .38], fill=(255, 255, 255, 255))
        d.line([s * .18, s * .58, s * .82, s * .58], fill=(255, 255, 255, 255), width=2)
    elif kind == "search":
        d.ellipse([s * .22, s * .22, s * .64, s * .64], outline=(255, 255, 255, 255), width=4)
        d.line([s * .60, s * .60, s * .80, s * .80], fill=(255, 255, 255, 255), width=4)
    else:  # spark
        for i in range(6):
            a = math.radians(i * 60)
            d.line([cx, cy, cx + 17 * math.cos(a), cy + 17 * math.sin(a)], fill=(255, 255, 255, 255), width=3)
    return im


def card(img, box, label, label_size):
    x0, y0, x1, y1 = box
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=(255, 255, 255, 22),
                        outline=(255, 255, 255, 52), width=2)
    img.alpha_composite(lay)
    glass = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glass)
    hgt = y1 - y0
    for i in range(hgt):
        t = i / hgt
        a = int(46 * (1 - t) ** 1.6 + 6)
        gd.line([(x0 + 2, y0 + i), (x1 - 2, y0 + i)], fill=(255, 255, 255, a))
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], radius=15, fill=255)
    glass.putalpha(Image.composite(glass.getchannel("A"), Image.new("L", (W, H), 0), m))
    img.alpha_composite(glass)
    ImageDraw.Draw(img).rounded_rectangle([x0, y0, x1, y1], radius=16,
                                          outline=(255, 255, 255, 60), width=2)
    key = label.strip().lower()
    if key in TOOL_STYLE:
        kind, c1, c2 = TOOL_STYLE[key]
    else:
        kind = TOOL_ICONS.get(key, "grid")
        c1, c2 = ICON_COLOURS.get(kind, ICON_COLOURS["grid"])
    img.alpha_composite(icon(kind, 52, (c1, c2)), (x0 + 16, y0 + (y1 - y0 - 52) // 2))
    d2 = ImageDraw.Draw(img)
    ar = has_ar(label)
    path = AR_SANS if ar else LA_BLACK
    maxw = (x1 - 12) - (x0 + 82)
    ls = label_size
    while ls > 14 and f(path, ls).getlength(label, direction="rtl" if ar else "ltr",
                                            language="ar" if ar else None) > maxw:
        ls -= 1
    d2.text((x0 + 82, (y0 + y1) // 2 + 1), label, font=f(path, ls),
            fill=(255, 255, 255, 255), anchor="lm",
            direction="rtl" if ar else "ltr", language="ar" if ar else None)


# ---------------------------------------------------------------- seal
def seal(img, cx, cy, r, text):
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], fill=(255, 176, 32, 110))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(16)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    pts = []
    for i in range(48):
        a = math.pi * i / 24 - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.9
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=(255, 206, 96, 255), outline=(178, 116, 14, 255))
    d.ellipse([cx - r * 0.84, cy - r * 0.84, cx + r * 0.84, cy + r * 0.84],
              fill=(255, 188, 52, 255), outline=(255, 228, 156, 255), width=3)
    img.alpha_composite(lay)
    d2 = ImageDraw.Draw(img)
    d2.text((cx, cy - r * 0.24), text[0], font=f(AR_SANS, int(r * 0.60)),
            fill=(74, 42, 6, 255), anchor="mm", direction="rtl", language="ar")
    d2.text((cx, cy + r * 0.34), text[1], font=f(AR_SANS, int(r * 0.42)),
            fill=(74, 42, 6, 255), anchor="mm", direction="rtl", language="ar")


# ---------------------------------------------------------------- compose
def build(cfg):
    img = background()
    pc = cfg.get("presenter", dict(height=940, x=700, y=4))
    p = person(pc["height"])
    px, py = pc["x"], pc["y"]
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dark = Image.new("RGBA", p.size, (2, 6, 14, 190))
    dark.putalpha(p.getchannel("A"))
    sh.alpha_composite(dark, (px - 18, py + 4))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(30)))
    img.alpha_composite(p, (px, py))

    # title line 1
    m1, s1 = fit_runs(cfg["t1"], {"ar": AR_BLACK, "la": LA_BLACK}, 632, cfg.get("s1", 92))
    t1, pad1 = three_d(m1, (60, 190, 255), (255, 255, 255), (168, 208, 242), glow=1.45)
    img.alpha_composite(t1, (688 - m1.size[0] - pad1, cfg.get("y1", 26) - pad1))

    # title line 2
    t2 = cfg.get("t2")
    if t2:
        m2, s2 = fit_runs(t2, {"ar": AR_BLACK, "la": LA_BLACK}, 632, cfg.get("s2", 108))
        lay, pad2 = three_d(m2, (255, 152, 40), (255, 230, 150), (238, 152, 28))
        img.alpha_composite(lay, (688 - m2.size[0] - pad2, cfg.get("y2", 168) - pad2))

    # subtitle pill
    sub = cfg.get("sub")
    if sub:
        fs = f(AR_SANS, 26)
        d = ImageDraw.Draw(img)
        tw = d.textlength(sub, font=fs, direction="rtl", language="ar")
        pill = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(pill).rounded_rectangle([688 - tw - 30, 322, 690, 374], radius=26,
                                               fill=(8, 20, 38, 180), outline=GOLD + (150,), width=2)
        img.alpha_composite(pill)
        d = ImageDraw.Draw(img)
        d.text((688 - 16, 348), sub, font=fs, fill=(255, 246, 220, 255), anchor="rm",
               direction="rtl", language="ar")

    cards = cfg["cards"]
    n = len(cards)
    if n == 4:
        slots = [(56, 398, 346, 504), (358, 398, 648, 504),
                 (56, 518, 346, 624), (358, 518, 648, 624)]
    elif n == 3:
        slots = [(56, 398, 648, 504), (56, 518, 346, 624), (358, 518, 648, 624)]
    elif n == 2:
        slots = [(56, 398, 648, 500), (56, 516, 648, 618)]
    else:
        slots = [(56, 398, 648, 512)]
    for box, label in zip(slots, cards):
        card(img, box, label, cfg.get("card_size", 30))

    if cfg.get("seal"):
        seal(img, 726, 596, 74, cfg["seal"])

    bar = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar)
    bd.rectangle([0, 662, W, H], fill=(4, 9, 18, 232))
    bd.line([0, 662, W, 662], fill=(255, 200, 61, 110), width=2)
    img.alpha_composite(bar)
    d = ImageDraw.Draw(img)
    d.text((1250, 691), cfg.get("channel", "حمدي المصري - تحليل البيانات من الصفر"), font=f(AR_SANS, 26),
           fill=GOLD + (255,), anchor="rm", direction="rtl", language="ar")

    path = cfg.get("path") or os.path.join(OUT, cfg.get("output", "poster.png"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.convert("RGB").save(path)
    return path, s1, (s2 if t2 else None)


CONFIG = dict(
    output="poster_v3.png",
    t1=[("أربع أدوات ", "ar"), ("AI", "la"), (" مجانية", "ar")],
    t2=[("لتحليل البيانات", "ar")],
    sub="كل واحدة بتعمل حاجة واحدة - من جوه الحساب المجاني",
    cards=["Julius AI", "Powerdrill Bloom", "Quadratic", "Gigasheet"],
    seal=("١٠٠٪", "مجانية"),
)

if __name__ == "__main__":
    print(build(CONFIG))
