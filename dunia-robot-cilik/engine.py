"""Dunia Robot Cilik - render engine (timeline, sprites, frames)."""
import math, os, random, wave, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from config import SCENES, VOICES, WORK, EPDIR

ROOT = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1920, 1080, 24
FONT = os.path.join(ROOT, "assets/fonts/baloo-2-latin-800-normal.woff")
FONT7 = os.path.join(ROOT, "assets/fonts/baloo-2-latin-700-normal.woff")

COLORS = {"bimo": (255, 70, 70), "lumo": (90, 255, 90), "tiko": (255, 205, 40),
          "zetta": (200, 110, 255), "pipo": (255, 150, 40), "N": (255, 255, 255)}
SPK = {"B": "bimo", "L": "lumo", "T": "tiko", "Z": "zetta", "P": "pipo", "N": None}
NAMES = {"bimo": "BIMO", "lumo": "LUMO", "tiko": "TIKO", "zetta": "ZETTA", "pipo": "PIPO"}
ORDER = ["bimo", "lumo", "tiko", "zetta"]
BG_TOP = {"city_day": 0.27, "hq": 0.22, "crystal_room": 0.36, "park": 0.30, "forest": 0.36,
          "cave": 0.36, "city_night": 0.30, "hill": 0.26}

HOLD = {"intro": 3.0, "splash": 1.0, "bonk": 0.6, "build": 1.2, "lamp_on": 0.9, "lights_on": 1.0,
        "pipo_in": 0.6, "outro": 4.5, "shadow": 0.3, "blackout": 0.5, "flicker": 0.7, "cheer": 0.3}
SFX_AT = {"splash": 0.75, "bonk": 0.0}


def font(size, bold=True):
    return ImageFont.truetype(FONT if bold else FONT7, size)


# ---------------------------------------------------------------- timeline
def wav_info(lid):
    p = os.path.join(WORK, "voice", f"{lid}.wav")
    with wave.open(p) as w:
        n = w.getnframes(); sr = w.getframerate()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    hop = sr // FPS
    env = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a), hop)])
    env = env / (env.max() + 1e-6)
    env = np.convolve(env, [0.25, 0.5, 0.25], mode="same")
    return n / sr, env


def build_timeline():
    k = 0; T = 0.0; scenes = []
    for s in SCENES:
        lead = 0.8 if s["id"] != "s01" else 0.8
        cur = lead; lines = []
        for i, (sp, text, opts) in enumerate(s["lines"]):
            k += 1; lid = f"l{k:03d}"
            dur, env = wav_info(lid)
            pre = opts.get("pre", 0.45)
            if s["id"] == "s01" and i == 1:
                pre = 4.6  # title card before intro
            start = cur + pre
            act = opts.get("act")
            end = start + dur
            cur = end + 0.25 + HOLD.get(act, 0)
            lines.append(dict(lid=lid, sp=sp, text=text, opts=opts, act=act, start=start, end=end, dur=dur,
                              env=env.tolist(), next=cur))
        dur = cur + 0.9
        if s["id"] == "s01":
            dur = max(dur, 8.0)
        dur = math.ceil(dur * FPS) / FPS
        scenes.append(dict(scene=s["id"], start=T, dur=dur, lines=lines))
        T += dur
    return scenes, T


# ---------------------------------------------------------------- sprites
_cache = {}


def char_img(name):
    if name not in _cache:
        if name == "pipo":
            _cache[name] = make_pipo("happy")
        elif name == "pipo_shy":
            _cache[name] = make_pipo("shy")
        else:
            _cache[name] = Image.open(os.path.join(ROOT, "assets/chars", f"{name}.png")).convert("RGBA")
    return _cache[name]


def sprite(name, h, bright=1.0):
    h = int(round(h / 4) * 4); b = round(bright, 1)
    key = (name, h, b)
    if key not in _cache:
        im = char_img(name)
        w = int(im.width * h / im.height)
        sp = im.resize((w, h), Image.LANCZOS)
        if b < 1.0:
            r, g, bl, a = sp.split()
            rgb = Image.merge("RGB", (r, g, bl)).point(lambda v: int(v * b))
            sp = Image.merge("RGBA", (*rgb.split(), a))
        _cache[key] = sp
    return _cache[key]


def halo(name, h):
    h = int(round(h / 4) * 4); key = ("halo", name, h)
    if key not in _cache:
        sp = sprite(name, h)
        pad = 60
        a = Image.new("L", (sp.width + 2 * pad, sp.height + 2 * pad), 0)
        a.paste(sp.split()[3], (pad, pad))
        a = a.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(min(255, v * 1.1)))
        col = COLORS.get(name.replace("_shy", ""), (255, 255, 255))
        im = Image.new("RGBA", a.size, col + (0,)); im.putalpha(a)
        _cache[key] = im
    return _cache[key]


def glow_dot(r, col):
    key = ("dot", r, col)
    if key not in _cache:
        s = r * 6
        im = Image.new("RGBA", (s, s), col + (0,))
        a = Image.new("L", (s, s), 0); d = ImageDraw.Draw(a)
        d.ellipse((s / 2 - r * 2.2, s / 2 - r * 2.2, s / 2 + r * 2.2, s / 2 + r * 2.2), fill=90)
        a = a.filter(ImageFilter.GaussianBlur(r))
        d = ImageDraw.Draw(a); d.ellipse((s / 2 - r * 0.6, s / 2 - r * 0.6, s / 2 + r * 0.6, s / 2 + r * 0.6), fill=255)
        a = a.filter(ImageFilter.GaussianBlur(max(1, r // 4)))
        im.putalpha(a)
        _cache[key] = im
    return _cache[key]


def make_pipo(mood):
    S = 2; Wd, Hd = 340 * S, 470 * S
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    o = (255, 145, 35); o2 = (255, 190, 90); dk = (40, 44, 58); wh = (236, 240, 248)
    # antenna
    d.line((170 * S, 70 * S, 170 * S, 20 * S), fill=(150, 150, 160), width=7 * S)
    d.ellipse((152 * S, 2 * S, 188 * S, 38 * S), fill=(255, 210, 90))
    # feet
    d.rounded_rectangle((95 * S, 410 * S, 160 * S, 462 * S), 20 * S, fill=dk)
    d.rounded_rectangle((180 * S, 410 * S, 245 * S, 462 * S), 20 * S, fill=dk)
    d.rounded_rectangle((95 * S, 440 * S, 160 * S, 462 * S), 10 * S, fill=o)
    d.rounded_rectangle((180 * S, 440 * S, 245 * S, 462 * S), 10 * S, fill=o)
    # arms
    d.ellipse((40 * S, 300 * S, 95 * S, 360 * S), fill=wh, outline=o, width=5 * S)
    d.ellipse((245 * S, 300 * S, 300 * S, 360 * S), fill=wh, outline=o, width=5 * S)
    # body
    d.rounded_rectangle((80 * S, 260 * S, 260 * S, 420 * S), 50 * S, fill=o)
    d.rounded_rectangle((95 * S, 270 * S, 245 * S, 330 * S), 30 * S, fill=o2)
    d.ellipse((150 * S, 325 * S, 190 * S, 365 * S), fill=(255, 240, 160))
    # head
    d.rounded_rectangle((20 * S, 60 * S, 320 * S, 290 * S), 110 * S, fill=wh)
    d.rounded_rectangle((20 * S, 60 * S, 320 * S, 120 * S), 60 * S, fill=o)
    d.rectangle((20 * S, 100 * S, 320 * S, 125 * S), fill=wh)
    d.ellipse((0, 140 * S, 50 * S, 220 * S), fill=o)
    d.ellipse((290 * S, 140 * S, 340 * S, 220 * S), fill=o)
    d.rounded_rectangle((55 * S, 115 * S, 285 * S, 265 * S), 70 * S, fill=(12, 14, 22))
    d.ellipse((75 * S, 125 * S, 140 * S, 150 * S), fill=(60, 64, 80))
    # eyes
    eye = Image.new("RGBA", im.size, (0, 0, 0, 0)); e = ImageDraw.Draw(eye)
    c = (110, 235, 255)
    if mood == "happy":
        e.arc((100 * S, 160 * S, 160 * S, 215 * S), 200, 340, fill=c, width=11 * S)
        e.arc((180 * S, 160 * S, 240 * S, 215 * S), 200, 340, fill=c, width=11 * S)
        e.arc((150 * S, 205 * S, 190 * S, 240 * S), 20, 160, fill=c, width=6 * S)
    else:
        e.ellipse((115 * S, 170 * S, 145 * S, 210 * S), fill=c)
        e.ellipse((195 * S, 170 * S, 225 * S, 210 * S), fill=c)
        e.arc((152 * S, 222 * S, 188 * S, 245 * S), 200, 340, fill=c, width=5 * S)
    g = eye.filter(ImageFilter.GaussianBlur(9 * S))
    im = Image.alpha_composite(im, g); im = Image.alpha_composite(im, g); im = Image.alpha_composite(im, eye)
    return im.resize((Wd // S, Hd // S), Image.LANCZOS)


def make_crystal(h=150):
    key = ("crystal", h)
    if key in _cache: return _cache[key]
    S = 3; w = int(h * 0.55)
    im = Image.new("RGBA", (w * S + 200, h * S + 200), (0, 0, 0, 0))
    ox, oy = 100, 100
    d = ImageDraw.Draw(im)
    W2, H2 = w * S, h * S
    pts = [(ox + W2 * .5, oy), (ox + W2, oy + H2 * .3), (ox + W2 * .8, oy + H2), (ox + W2 * .2, oy + H2), (ox, oy + H2 * .3)]
    d.polygon(pts, fill=(80, 220, 255, 255))
    d.polygon([pts[0], (ox + W2 * .5, oy + H2), pts[3], pts[4]], fill=(150, 240, 255, 255))
    d.polygon([pts[0], (ox + W2 * .62, oy + H2 * .4), (ox + W2 * .5, oy + H2)], fill=(220, 252, 255, 255))
    glow = Image.new("RGBA", im.size, (90, 230, 255, 0))
    ga = im.split()[3].filter(ImageFilter.GaussianBlur(40)); glow.putalpha(ga)
    out = Image.alpha_composite(glow, im)
    out = out.resize((out.width // S * 1, out.height // S * 1), Image.LANCZOS) if False else out.resize((out.width // S, out.height // S), Image.LANCZOS)
    _cache[key] = out
    return out


def make_lamp(on):
    key = ("lamp", on)
    if key in _cache: return _cache[key]
    S = 2; Wd, Hd = 260 * S, 420 * S
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((122 * S, 120 * S, 138 * S, 400 * S), fill=(120, 128, 140))
    d.rounded_rectangle((80 * S, 390 * S, 180 * S, 415 * S), 10 * S, fill=(80, 86, 100))
    # panel
    d.polygon([(20 * S, 40 * S), (240 * S, 10 * S), (240 * S, 70 * S), (20 * S, 100 * S)], fill=(30, 60, 150))
    for i in range(1, 4):
        x0 = 20 + 55 * i
        d.line(((x0) * S, (40 - 7.5 * i) * S, x0 * S, (100 - 7.5 * i) * S), fill=(140, 190, 255), width=2 * S)
    d.line((20 * S, 70 * S, 240 * S, 40 * S), fill=(140, 190, 255), width=2 * S)
    # bulb
    bc = (255, 240, 150) if on else (200, 205, 215)
    d.ellipse((95 * S, 140 * S, 165 * S, 210 * S), fill=bc)
    d.rectangle((115 * S, 200 * S, 145 * S, 225 * S), fill=(150, 150, 160))
    if on:
        g = Image.new("RGBA", im.size, (255, 230, 120, 0)); a = Image.new("L", im.size, 0)
        ImageDraw.Draw(a).ellipse((40 * S, 85 * S, 220 * S, 265 * S), fill=230)
        g.putalpha(a.filter(ImageFilter.GaussianBlur(30 * S))); im = Image.alpha_composite(g, im)
    im = im.resize((Wd // S, Hd // S), Image.LANCZOS)
    _cache[key] = im
    return im


# ---------------------------------------------------------------- text panels
def text_img(text, size, fill=(255, 255, 255), stroke=7, stroke_fill=(15, 15, 35), maxw=1500, align="center"):
    f = font(size)
    words = text.split(); lines = []; cur = ""
    dd = ImageDraw.Draw(Image.new("L", (10, 10)))
    for wd in words:
        t = (cur + " " + wd).strip()
        if dd.textlength(t, font=f) > maxw and cur:
            lines.append(cur); cur = wd
        else:
            cur = t
    lines.append(cur)
    lh = int(size * 1.12)
    wmax = int(max(dd.textlength(l, font=f) for l in lines)) + stroke * 2 + 10
    im = Image.new("RGBA", (wmax, lh * len(lines) + stroke * 2 + int(size * 0.35)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        lw = d.textlength(l, font=f)
        x = (wmax - lw) / 2 if align == "center" else stroke
        d.text((x, stroke + i * lh), l, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im


def subtitle_img(sp, text):
    key = ("sub", sp, text)
    if key in _cache: return _cache[key]
    body = text_img(text, 50, maxw=1500)
    name = SPK.get(sp)
    if name:
        col = COLORS[name]
        f = font(36); tw = int(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(NAMES[name], font=f))
        tag = Image.new("RGBA", (tw + 44, 54), (0, 0, 0, 0)); d = ImageDraw.Draw(tag)
        d.rounded_rectangle((0, 0, tw + 43, 53), 27, fill=col + (255,), outline=(255, 255, 255), width=3)
        d.text((22, 2), NAMES[name], font=f, fill=(20, 20, 30))
        im = Image.new("RGBA", (max(body.width, tag.width), body.height + 50), (0, 0, 0, 0))
        im.paste(tag, ((im.width - tag.width) // 2, 0), tag)
        im.paste(body, ((im.width - body.width) // 2, 46), body)
    else:
        im = body
    _cache[key] = im
    return im


def panel(w, h, col=(20, 30, 60), border=(120, 220, 255), alpha=215, r=34):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=col + (alpha,), outline=border + (255,), width=5)
    return im


def logo_img():
    key = "logo"
    if key in _cache: return _cache[key]
    parts = [("DUNIA ", (90, 230, 255)), ("ROBOT ", (255, 210, 60)), ("CILIK", (255, 110, 200))]
    f = font(150); d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    tw = sum(d0.textlength(t, font=f) for t, _ in parts)
    im = Image.new("RGBA", (int(tw) + 80, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = 40
    for t, c in parts:
        d.text((x, 10), t, font=f, fill=c, stroke_width=12, stroke_fill=(20, 16, 60))
        x += d.textlength(t, font=f)
    glow = Image.new("RGBA", im.size, (120, 200, 255, 0)); glow.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(18)))
    _cache[key] = Image.alpha_composite(glow, im)
    return _cache[key]


def fact_card(kind):
    key = ("fact", kind)
    if key in _cache: return _cache[key]
    if kind == "battery":
        p = panel(640, 300)
        d = ImageDraw.Draw(p)
        cr = make_crystal(130); p.alpha_composite(cr, (30, 300 // 2 - cr.height // 2 + 10))
        d.text((190, 60), "=", font=font(90), fill=(255, 255, 255))
        # battery icon
        d.rounded_rectangle((270, 95, 470, 185), 14, outline=(255, 255, 255), width=8)
        d.rectangle((470, 120, 488, 160), fill=(255, 255, 255))
        for i in range(3): d.rectangle((285 + i * 60, 108, 333 + i * 60, 172), fill=(90, 255, 120))
        d.text((235, 205), "Baterai raksasa!", font=font(48), fill=(255, 230, 90), stroke_width=4, stroke_fill=(20, 20, 40))
    else:  # solar chain
        p = panel(900, 300)
        d = ImageDraw.Draw(p)
        # sun
        d.ellipse((40, 70, 150, 180), fill=(255, 215, 60))
        for a in range(0, 360, 45):
            x, y = 95 + 75 * math.cos(math.radians(a)), 125 + 75 * math.sin(math.radians(a))
            d.line((95 + 60 * math.cos(math.radians(a)), 125 + 60 * math.sin(math.radians(a)), x, y), fill=(255, 215, 60), width=8)
        arrows = [200, 430, 660]
        for ax in arrows:
            d.polygon([(ax, 115), (ax + 40, 115), (ax + 40, 100), (ax + 65, 125), (ax + 40, 150), (ax + 40, 135), (ax, 135)], fill=(255, 255, 255))
        # panel
        d.polygon([(280, 160), (400, 160), (420, 90), (300, 90)], fill=(40, 80, 190), outline=(160, 200, 255), width=4)
        # battery
        d.rounded_rectangle((510, 90, 620, 160), 10, outline=(255, 255, 255), width=6)
        d.rectangle((620, 110, 632, 140), fill=(255, 255, 255))
        for i in range(3): d.rectangle((520 + i * 33, 100, 546 + i * 33, 150), fill=(90, 255, 120))
        # bulb
        d.ellipse((745, 70, 825, 150), fill=(255, 240, 140)); d.rectangle((770, 148, 800, 172), fill=(170, 170, 180))
        for i, t in enumerate(["Matahari", "Panel surya", "Baterai", "Lampu"]):
            cx = [95, 350, 570, 785][i]
            tw = d.textlength(t, font=font(36))
            d.text((cx - tw / 2, 200), t, font=font(36), fill=(255, 255, 255), stroke_width=3, stroke_fill=(20, 20, 40))
    _cache[key] = p
    return p


def alert_panel():
    key = "alert"
    if key in _cache: return _cache[key]
    tw = ImageDraw.Draw(Image.new("L", (1, 1))).textlength("KRISTAL ENERGI HILANG!", font=font(84))
    p = panel(int(tw) + 240, 170, col=(70, 10, 20), border=(255, 80, 80), alpha=225)
    d = ImageDraw.Draw(p)
    d.polygon([(60, 130), (110, 40), (160, 130)], fill=(255, 210, 60)); d.text((100, 52), "!", font=font(70), fill=(60, 10, 10))
    d.text((190, 30), "KRISTAL ENERGI HILANG!", font=font(84), fill=(255, 235, 235), stroke_width=5, stroke_fill=(120, 0, 0))
    _cache[key] = p
    return p


def detector_hud():
    key = "hud"
    if key in _cache: return _cache[key]
    p = panel(430, 120, col=(10, 40, 50), border=(90, 255, 200), alpha=200, r=30)
    d = ImageDraw.Draw(p); d.text((115, 22), "DETEKTOR", font=font(44), fill=(160, 255, 220))
    d.text((115, 62), "CAHAYA", font=font(30), fill=(160, 255, 220))
    _cache[key] = p
    return p


def bg_big(name):
    key = ("bg", name)
    if key in _cache: return _cache[key]
    im = Image.open(os.path.join(ROOT, "assets/bg", f"{name}.jpg")).convert("RGB")
    top = int(im.height * BG_TOP[name]); bh = int(im.width * 9 / 16)
    im = im.crop((0, top, im.width, top + bh)).resize((2112, 1188), Image.LANCZOS)
    im = vignette(im)
    _cache[key] = im
    return im


def vignette(im):
    w, h = im.size
    y, x = np.ogrid[0:h, 0:w]
    r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2)
    m = np.clip(1.0 - 0.32 * np.clip(r - 0.55, 0, None) ** 1.6, 0.55, 1)
    a = np.asarray(im).astype(np.float32) * m[..., None]
    return Image.fromarray(a.astype(np.uint8))


def ease(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def ease_out_back(x):
    x = min(1, max(0, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def bottom_shade():
    key = "shade"
    if key in _cache: return _cache[key]
    h = 300
    a = np.linspace(0, 1, h) ** 1.5 * 150
    a = np.repeat(a[:, None], W, axis=1).astype(np.uint8)
    im = Image.new("RGBA", (W, h), (5, 5, 20, 0)); im.putalpha(Image.fromarray(a))
    _cache[key] = im
    return im


def wall_light():
    key = "wall"
    if key in _cache: return _cache[key]
    w, h = 1300, 900
    a = Image.new("L", (w, h), 0); ImageDraw.Draw(a).ellipse((150, 120, w - 150, h - 120), fill=150)
    a = a.filter(ImageFilter.GaussianBlur(110))
    im = Image.new("RGBA", (w, h), (150, 230, 255, 0)); im.putalpha(a)
    _cache[key] = im
    return im
