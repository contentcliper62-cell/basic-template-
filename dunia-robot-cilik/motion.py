"""Paket motion graphic Dunia Robot Cilik.

Isi:
  1. intro channel (7 detik)          -> render_intro()
  2. transisi iris antar-adegan       -> iris()
  3. teks efek suara gaya komik       -> comic_word(), COMIC
  4. label nama karakter (lower third)-> lower_third()
  5. subtitle karaoke                 -> karaoke()
  6. layar akhir / end screen 20 dtk  -> render_endscreen()
  7. garis kecepatan & impact         -> speed_radial(), speed_streaks()

Pakai:  EP=ep01_asli python motion.py intro | endscreen | rakit a03,a04
"""
import os, sys, math, wave, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import engine as E
import audiolib as A
from config import ROOT, WORK, OUT

W, H, FPS = 1920, 1080, 24
PAKET = os.path.join(ROOT, "output", "_paket")
NAVY = (12, 12, 40)
ROBOT_COL = [E.COLORS[n] for n in ("bimo", "lumo", "tiko", "zetta")]
ROLES = {"bimo": "Si Pemimpin Pemberani", "lumo": "Si Jenius Teknologi", "tiko": "Si Robot Kocak",
         "zetta": "Si Cerdas & Penyayang", "pipo": "Robot Kecil Pemberani"}
_C = {}


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def ease_back(x):
    x = min(1, max(0, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def bounce(x):
    x = min(1, max(0, x)); n, d = 7.5625, 2.75
    if x < 1 / d: return n * x * x
    if x < 2 / d: x -= 1.5 / d; return n * x * x + .75
    if x < 2.5 / d: x -= 2.25 / d; return n * x * x + .9375
    x -= 2.625 / d; return n * x * x + .984375


def scaled(im, s, rot=0):
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
    return im.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else im


def alpha(im, a):
    if a >= 0.99: return im
    im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * max(0, min(1, a))))); return im


def put(fr, im, cx, cy):
    fr.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)


# ------------------------------------------------------------------ 2. transisi iris
def iris(fr, t, dur, col_seed=0, d_in=0.7, d_out=0.7):
    """lingkaran terbuka di awal adegan dan menutup di akhir, dengan cincin warna robot"""
    if t < d_in: u = ease(t / d_in)
    elif t > dur - d_out: u = 1 - ease((t - (dur - d_out)) / d_out)
    else: return fr
    R = math.hypot(W, H) / 2 * 1.05; r = R * u
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse((W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r), fill=255)
    out = Image.composite(fr, Image.new("RGB", (W, H), NAVY), m)
    d = ImageDraw.Draw(out)
    for i in range(3):
        rr = r + 22 + i * 26; c = ROBOT_COL[(i + col_seed) % 4]
        if rr > 4: d.ellipse((W / 2 - rr, H / 2 - rr, W / 2 + rr, H / 2 + rr), outline=c, width=12)
    if r < 120:  # bintang di tengah saat tertutup
        s = 1 - r / 120; st = star(int(90 * s) + 2, (255, 230, 80))
        put(out, st, W / 2, H / 2)
    return out


def star(r, col, n=5, inner=0.45):
    im = Image.new("RGBA", (2 * r + 4, 2 * r + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = []
    for k in range(2 * n):
        rad = r if k % 2 == 0 else r * inner; a = -math.pi / 2 + k * math.pi / n
        pts.append((r + 2 + rad * math.cos(a), r + 2 + rad * math.sin(a)))
    d.polygon(pts, fill=col, outline=(255, 255, 255))
    return im


# ------------------------------------------------------------------ 3. teks efek suara komik
COMIC = {  # sfx -> [(kata, detik setelah bunyi mulai, warna)]
    "beep3": [("BIP!", 0.0, (90, 230, 255)), ("BIP!", 0.45, (90, 230, 255)), ("BIP!", 0.9, (90, 230, 255))],
    "powerdown": [("ZZZT...", 0.3, (255, 210, 60))],
    "flicker": [("BZZT!", 0.0, (255, 230, 80))],
    "kaget": [("DEG!", 0.0, (255, 90, 90))],
    "scan": [("BIP-BIP!", 0.4, (110, 255, 140))],
    "holo": [("WIUUUNG!", 0.2, (120, 230, 255))],
    "holo_small": [("TRING!", 0.0, (200, 150, 255))],
    "gadget": [("TRING!", 0.1, (110, 255, 140))],
    "pop": [("POP!", 0.0, (255, 120, 120))],
    "boing": [("BOING!", 0.0, (255, 220, 60))],
    "whoosh_late": [("WUSSH!", 1.4, (120, 220, 255))],
    "whoosh": [("WUSSH!", 0.0, (120, 220, 255))],
    "ranting": [("KRAK!", 0.0, (255, 170, 80))],
    "sparkle": [("WAAAH!", 0.1, (255, 140, 210))],
    "hutan": [("CIP! CIP!", 0.4, (140, 240, 140))],
    # Episode 2
    "mesin": [("BRRRMM!", 0.1, (255, 190, 70))],
    "wuush": [("WUUUSHHH!", 0.2, (120, 220, 255))],
    "tools": [("TOK!", 0.0, (255, 200, 80)), ("BZZT!", 1.2, (120, 230, 255)), ("CTAK!", 2.4, (255, 160, 80))],
    "taraa": [("TARAA!", 0.1, (255, 220, 60))],
    "ide": [("TING!", 0.0, (255, 240, 120))],
    "pusing": [("WEEEE!", 0.1, (200, 150, 255))],
    "sedih": [("YAAAH...", 0.2, (150, 170, 230))],
    "cek": [("BERES!", 0.0, (110, 230, 140))],
    "dadah": [("DADAAAH!", 0.2, (255, 140, 210))],
    # Episode 3
    "hum": [("NGUUUNG~", 0.3, (140, 230, 255))],
    "pulih": [("WUUUSHHH!", 0.3, (140, 230, 255)), ("CRIIING!", 1.4, (255, 230, 90))],
    "mekar": [("POP! POP!", 0.2, (255, 140, 200))],
    # Episode 4
    "klik": [("KLIK!", 0.0, (255, 230, 90))],
    "wuung": [("WUUUNG!", 0.1, (120, 220, 255))],
    "popbanyak": [("POP! POP! POP!", 0.1, (255, 120, 180))],
    "stop": [("BEEP...", 1.4, (160, 255, 170))],
    "mulai": [("TRING!", 0.0, (255, 230, 90))],
    # Episode 1
    "alarm": [("NGIUNG!", 0.0, (255, 90, 90)), ("NGIUNG!", 0.85, (255, 90, 90))],
    "beepfast": [("BIP BIP BIP!", 0.3, (110, 255, 140))],
    "splash": [("BYUURR!", 0.05, (90, 190, 255))],
    "bonk": [("DUK!", 0.05, (255, 160, 60))],
    "rumble": [("GRRRR...", 0.2, (180, 140, 255))],
    "reveal": [("TARAA!", 0.1, (255, 220, 60))],
    "build": [("TOK!", 0.0, (255, 200, 80)), ("TOK!", 0.84, (255, 200, 80)), ("CTAK!", 1.68, (255, 160, 80))],
    "ding": [("TING!", 0.1, (255, 240, 120))],
    "powerup": [("ZIIING!", 0.6, (120, 230, 255))],
    "cheer": [("HORE!", 0.0, (255, 120, 200))],
}


def burst(w, h, col):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = w / 2, h / 2; pts = []; n = 14
    for k in range(2 * n):
        rx, ry = (w / 2, h / 2) if k % 2 == 0 else (w * 0.36, h * 0.33)
        a = k * math.pi / n + 0.1 * math.sin(k * 3)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    d.polygon(pts, fill=col + (255,), outline=(255, 255, 255, 255))
    return im


def comic_word(word, col):
    key = ("comic", word, col)
    if key not in _C:
        tx = E.text_img(word, 110, fill=(255, 255, 255), stroke=10, stroke_fill=(30, 20, 60))
        b = burst(int(tx.width * 1.45) + 40, int(tx.height * 1.9), col)
        b.alpha_composite(tx, ((b.width - tx.width) // 2, (b.height - tx.height) // 2 - 6))
        _C[key] = b
    return _C[key]


def draw_comic(fr, word, col, u, cx, cy, rot=-8):
    """u = detik sejak kata muncul. Muncul memantul, diam sebentar, lalu memudar (1.1 dtk)"""
    if u < 0 or u > 1.1: return
    s = 0.75 * ease_back(u / 0.25); a = 1 - ease((u - 0.85) / 0.25)
    im = alpha(scaled(comic_word(word, col), max(0.05, s), rot + 4 * math.sin(u * 20) * (1 - min(1, u / 0.4))), a)
    put(fr, im, cx, cy)


# ------------------------------------------------------------------ 4. label nama
def lower_third(fr, name, u):
    """u = detik sejak mulai. Meluncur masuk dari kiri, tampil 2,4 dtk, lalu keluar"""
    if u < 0 or u > 3.0: return
    key = ("lt", name)
    if key not in _C:
        col = E.COLORS[name]
        nm = E.text_img(E.NAMES[name], 76, fill=(255, 255, 255), stroke=7, stroke_fill=col and (20, 20, 40))
        rl = E.text_img(ROLES[name], 40, fill=(30, 30, 50), stroke=0)
        w = max(nm.width, rl.width + 40) + 90
        im = Image.new("RGBA", (w, 175), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 20, 100), 26, fill=col + (255,), outline=(255, 255, 255), width=5)
        d.rounded_rectangle((30, 92, 30 + rl.width + 40, 160), 22, fill=(255, 255, 255))
        im.alpha_composite(nm, (40, 4)); im.alpha_composite(rl, (50, 102))
        _C[key] = im
    im = _C[key]
    x_in = -im.width + (im.width + 50) * ease_back(u / 0.45)
    x_out = (im.width + 80) * ease((u - 2.55) / 0.4)
    fr.paste(im, (int(x_in - x_out), H - 410), im)


# ------------------------------------------------------------------ 5. subtitle karaoke
def _layout(sp, text, size=52, maxw=1500):
    key = ("lay", sp, text, size, maxw)
    if key in _C: return _C[key]
    f = E.font(size); dd = ImageDraw.Draw(Image.new("L", (1, 1)))
    words = text.split(); lines = [[]]; wcur = 0; sw = dd.textlength(" ", font=f)
    for w in words:
        lw = dd.textlength(w, font=f)
        if lines[-1] and wcur + sw + lw > maxw: lines.append([]); wcur = 0
        lines[-1].append((w, lw)); wcur += (sw if wcur else 0) + lw
    lh = int(size * 1.15); stroke = 7
    widths = [sum(l for _, l in ln) + sw * (len(ln) - 1) for ln in lines]
    Wd = int(max(widths)) + 2 * stroke + 20
    tag = None; name = E.SPK.get(sp) if sp != "S" else None
    if sp == "S": tag = ("SEMUA", (255, 255, 255))
    elif name: tag = (E.NAMES[name], E.COLORS[name])
    top = 54 if tag else 0
    pos = []
    for i, ln in enumerate(lines):
        x = (Wd - widths[i]) / 2
        for w, lw in ln:
            pos.append((w, x, top + stroke + i * lh)); x += lw + sw
    total = sum(len(w) for w, _, _ in pos); cum = []; c = 0
    for w, _, _ in pos: c += len(w); cum.append(c / total)
    lay = dict(f=f, pos=pos, cum=cum, size=(Wd, top + lh * len(lines) + 2 * stroke + 14), tag=tag, stroke=stroke)
    _C[key] = lay
    return lay


def karaoke(line, t, size=52, maxw=1500):
    """gambar subtitle: kata yang sudah diucapkan putih, kata yang sedang diucapkan kuning"""
    lay = _layout(line["sp"], line["text"], size, maxw)
    env = np.asarray(line["env"]); ce = np.cumsum(env); tot = ce[-1] if len(ce) else 1
    i = int((t - line["start"]) * FPS)
    p = 0 if i < 0 else (1.01 if i >= len(ce) else ce[i] / max(tot, 1e-6))
    cur = next((k for k, c in enumerate(lay["cum"]) if c >= p), len(lay["pos"]))
    im = Image.new("RGBA", lay["size"], (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if lay["tag"]:
        nm, col = lay["tag"]; tf = E.font(36); tw = d.textlength(nm, font=tf)
        x0 = (lay["size"][0] - tw - 44) / 2
        d.rounded_rectangle((x0, 0, x0 + tw + 44, 52), 26, fill=col, outline=(255, 255, 255), width=3)
        d.text((x0 + 22, 1), nm, font=tf, fill=(20, 20, 30))
    for k, (w, x, y) in enumerate(lay["pos"]):
        if k < cur: c, dy = (255, 255, 255), 0
        elif k == cur: c, dy = (255, 222, 60), -5
        else: c, dy = (160, 165, 185), 0
        d.text((x, y + dy), w, font=lay["f"], fill=c, stroke_width=lay["stroke"], stroke_fill=(15, 15, 35))
    return im


# ------------------------------------------------------------------ 7. garis kecepatan & impact
def speed_radial(fr, cx, cy, u, n=26, col=(255, 255, 255)):
    """garis memancar dari titik (impact). u = 0..1"""
    if not 0 <= u <= 1: return
    d = ImageDraw.Draw(fr, "RGBA"); rnd = random.Random(int(cx) + n)
    a0 = int(200 * (1 - u))
    for k in range(n):
        a = k / n * 2 * math.pi + rnd.uniform(-0.08, 0.08)
        r0 = 150 + 260 * u + rnd.uniform(0, 60); r1 = r0 + rnd.uniform(120, 260); wdt = rnd.uniform(0.012, 0.03)
        pts = [(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a - wdt), cy + r1 * math.sin(a - wdt)),
               (cx + r1 * math.cos(a + wdt), cy + r1 * math.sin(a + wdt))]
        d.polygon(pts, fill=col + (a0,))


def speed_streaks(fr, x, y0, y1, t, col=(255, 255, 255)):
    """garis horizontal di belakang robot yang berlari ke kanan"""
    d = ImageDraw.Draw(fr, "RGBA"); rnd = random.Random(int(y0))
    for k in range(9):
        y = rnd.uniform(y0, y1); ln = rnd.uniform(160, 380); off = (t * 2400 + rnd.uniform(0, 400)) % 500
        xs = x - 60 - off
        d.rounded_rectangle((xs - ln, y - 4, xs, y + 4), 4, fill=col + (150,))


# ------------------------------------------------------------------ latar beranimasi (intro / end screen)
def rays_bg(t, base=(25, 20, 70), top=(60, 30, 120)):
    key = ("grad", base, top)
    if key not in _C:
        y, x = np.ogrid[0:H, 0:W]
        r = np.sqrt(((x - W / 2) / W) ** 2 + ((y - H * 0.45) / H) ** 2) * 1.6
        r = np.clip(r, 0, 1)[..., None]
        a = np.array(top) * (1 - r) + np.array(base) * r
        _C[key] = Image.fromarray(a.astype(np.uint8))
    fr = _C[key].copy(); d = ImageDraw.Draw(fr, "RGBA")
    cx, cy = W / 2, H * 0.42
    for k in range(12):
        a = t * 0.25 + k * math.pi / 6; da = 0.12
        d.polygon([(cx, cy), (cx + 2000 * math.cos(a - da), cy + 2000 * math.sin(a - da)),
                   (cx + 2000 * math.cos(a + da), cy + 2000 * math.sin(a + da))], fill=(255, 255, 255, 14))
    rnd = random.Random(5)
    for k in range(40):
        x = rnd.uniform(0, W); y = (rnd.uniform(0, H) - t * rnd.uniform(20, 60)) % H
        g = E.glow_dot(rnd.choice([3, 4, 5]), rnd.choice(ROBOT_COL)); fr.paste(g, (int(x), int(y)), g)
    return fr


def logo_shine(t, sweep_at):
    lg = E.logo_img()
    u = (t - sweep_at) / 0.8
    if not 0 <= u <= 1: return lg
    band = Image.new("L", lg.size, 0); d = ImageDraw.Draw(band)
    x = -300 + (lg.width + 600) * u
    d.polygon([(x, 0), (x + 120, 0), (x + 20, lg.height), (x - 100, lg.height)], fill=200)
    band = Image.composite(band, Image.new("L", lg.size, 0), lg.split()[3])
    white = Image.new("RGBA", lg.size, (255, 255, 255, 0)); white.putalpha(band)
    return Image.alpha_composite(lg, white)


# ------------------------------------------------------------------ 1. intro channel
INTRO_DUR = 7.0


def intro_frame(t):
    fr = rays_bg(t)
    xs = [0.2, 0.4, 0.6, 0.8]; names = ["bimo", "lumo", "tiko", "zetta"]
    for k, n in enumerate(names):
        t0 = 0.5 + k * 0.55
        if t < t0: continue
        u = t - t0; s = ease_back(u / 0.45)
        hop = abs(math.sin((t - 4.4) * 7 + k)) * 30 if t > 4.4 else 0
        if u < 0.5:
            rr = int(60 + 380 * ease(u / 0.5)); d = ImageDraw.Draw(fr, "RGBA")
            d.ellipse((xs[k] * W - rr, 0.68 * H - rr, xs[k] * W + rr, 0.68 * H + rr), outline=ROBOT_COL[k] + (int(255 * (1 - u / 0.5)),), width=14)
        sp = E.char_img(n); h = int(0.46 * H * max(0.05, s)); sp = sp.resize((int(sp.width * h / sp.height), h), Image.BILINEAR)
        fr.paste(sp, (int(xs[k] * W - sp.width / 2), int(1.0 * H - 20 - sp.height - hop)), sp)
        lab = _C.get(("ilab", n)) or _C.setdefault(("ilab", n), E.text_img(E.NAMES[n], 54, fill=ROBOT_COL[k]))
        if u > 0.3: put(fr, alpha(lab, ease((u - 0.3) / 0.3)), xs[k] * W, 1.0 * H - 20 - h - 50 - hop)
    if t > 2.9:
        u = t - 2.9; y = -200 + (0.2 * H + 200) * bounce(u / 0.9)
        lg = logo_shine(t, 4.0); put(fr, lg, W / 2, y)
    if t > 4.3:
        sl = _C.get("islogan") or _C.setdefault("islogan", E.text_img("Belajar, Bermain, dan Bertualang Bersama Robot Cilik!", 54, fill=(255, 255, 255)))
        put(fr, alpha(sl, ease((t - 4.3) / 0.5)), W / 2, 0.2 * H + 150)
    return iris(fr, t, INTRO_DUR, 1, d_in=0.5, d_out=0.6)


def intro_audio(dur):
    n = int(dur * A.SR); buf = np.zeros(n)
    A.add(buf, 0.5 * A.music("happy", dur), 0)
    for k, m in enumerate([72, 76, 79, 84]):
        A.add(buf, 0.35 * A.tone(A.note(m), 0.6, 5, (1, .4, .2)), 0.5 + k * 0.55)
    A.add(buf, A.SFX["whoosh"], 2.8); A.add(buf, 0.5 * A.chime([84, 88, 91, 96, 100], 0.06, 0.35), 3.7)
    for m in (60, 64, 67, 72):
        A.add(buf, 0.18 * A.tone(A.note(m), 2.2, 1.5, (1, .5, .25)), 4.3)
    return buf


# ------------------------------------------------------------------ 6. end screen (20 dtk)
END_DUR = 20.0


def end_frame(t):
    key = "endbg"
    if key not in _C:
        b = E.bg_big("city_night").resize((W, H)).filter(ImageFilter.GaussianBlur(10))
        _C[key] = Image.blend(Image.new("RGB", (W, H), NAVY), b, 0.45)
    fr = _C[key].copy(); d = ImageDraw.Draw(fr, "RGBA")
    lg = E.logo_img(); sc = 0.62 * (1 + 0.02 * math.sin(t * 3))
    put(fr, scaled(lg, sc), W / 2, 95)
    # kotak "video berikutnya" (tempat elemen end screen YouTube)
    bx, by, bw, bh = 140, 220, 960, 540
    u = ease_back((t - 0.3) / 0.6)
    if u > 0:
        ov = Image.new("RGBA", (bw + 40, bh + 40), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.rounded_rectangle((20, 20, bw + 20, bh + 20), 30, fill=(10, 10, 30, 170))
        per = 2 * (bw + bh); off = (t * 400) % 60
        for k in range(int(per / 60) + 2):  # garis tepi putus-putus yang berjalan
            s = k * 60 + off
            for s0, s1 in ((s, s + 34),):
                pts = []
                for ss in np.linspace(s0, s1, 4):
                    ss %= per
                    if ss < bw: pts.append((20 + ss, 20))
                    elif ss < bw + bh: pts.append((20 + bw, 20 + ss - bw))
                    elif ss < 2 * bw + bh: pts.append((20 + bw - (ss - bw - bh), 20 + bh))
                    else: pts.append((20, 20 + bh - (ss - 2 * bw - bh)))
                od.line(pts, fill=(255, 220, 60, 255), width=9)
        od.polygon([(bw / 2 - 40, bh / 2 - 60), (bw / 2 - 40, bh / 2 + 60), (bw / 2 + 70, bh / 2 + 20 - 20)], fill=(255, 255, 255, 230))
        nt = _C.get("nxt") or _C.setdefault("nxt", E.text_img("TONTON EPISODE BERIKUTNYA!", 58, fill=(255, 230, 80)))
        ov.alpha_composite(nt, (int((bw + 40 - nt.width) / 2), bh - 110))
        ov = scaled(ov, max(0.05, u)); put(fr, ov, bx + bw / 2, by + bh / 2)
    # lingkaran subscribe
    cx, cy, r = 1500, 470, 190
    u2 = ease_back((t - 0.7) / 0.6)
    if u2 > 0:
        pr = r * (1.08 + 0.05 * math.sin(t * 4))
        d.ellipse((cx - pr * u2, cy - pr * u2, cx + pr * u2, cy + pr * u2), outline=(255, 60, 70, 255), width=12)
        d.ellipse((cx - r * u2, cy - r * u2, cx + r * u2, cy + r * u2), fill=(10, 10, 30, 160))
        bt = _C.get("subb") or _C.setdefault("subb", subscribe_btn())
        put(fr, scaled(bt, max(0.05, u2) * (1 + 0.04 * math.sin(t * 6))), cx, cy + r + 85)
        if u2 > 0.5:
            ht = _C.get("klik") or _C.setdefault("klik", E.text_img("Klik untuk berlangganan!", 40, fill=(255, 255, 255)))
            put(fr, ht, cx, cy + r + 175)
    # robot melambai di bawah
    for k, n in enumerate(["bimo", "lumo", "tiko", "zetta"]):
        x = 260 + k * 150; hop = abs(math.sin(t * 4 + k * 0.8)) * 22
        sp = _C.get(("ends", n)) or _C.setdefault(("ends", n), E.char_img(n).resize((int(E.char_img(n).width * 250 / E.char_img(n).height), 250), Image.LANCZOS))
        ang = 6 * math.sin(t * 3 + k)
        sp2 = sp.rotate(ang, resample=Image.BICUBIC, expand=True)
        fr.paste(sp2, (int(x - sp2.width / 2), int(H - 20 - sp2.height - hop)), sp2)
    by2 = _C.get("bye") or _C.setdefault("bye", E.text_img("Sampai jumpa di petualangan berikutnya!", 50, fill=(255, 255, 255)))
    put(fr, by2, 1230, H - 70)
    return iris(fr, t, END_DUR, 2, d_in=0.6, d_out=0.8)


def subscribe_btn():
    im = Image.new("RGBA", (440, 100), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 439, 99), 50, fill=(230, 30, 40), outline=(255, 255, 255), width=5)
    d.polygon([(48, 28), (48, 72), (86, 50)], fill=(255, 255, 255))
    d.text((108, 8), "SUBSCRIBE", font=E.font(62), fill=(255, 255, 255))
    return im


def end_audio(dur):
    n = int(dur * A.SR); buf = np.zeros(n)
    m = A.music("happy", dur); fade = np.minimum(1, np.arange(n) / (0.6 * A.SR)) * np.minimum(1, (n - np.arange(n)) / (2.0 * A.SR))
    buf += 0.5 * m[:n] * fade
    ep1 = os.path.join(ROOT, "episodes", "ep01", "voice_src")
    for f, at, semi in (("l062.mp3", 1.2, 3), ("l063.mp3", 4.2, 0)):  # suara Bimo & narator dari Episode 1
        p = os.path.join(ep1, f)
        if not os.path.exists(p): continue
        tmp = os.path.join(WORK, "end_" + f.replace(".mp3", ".wav")); r = 2 ** (semi / 12)
        af = (f"asetrate=44100*{r:.4f},aresample=44100,atempo={1 / r:.4f}," if semi else "") + "loudnorm=I=-16"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-af", af, "-ac", "1", "-ar", "44100", tmp], check=True)
        with wave.open(tmp) as w: a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16) / 32768
        A.add(buf, a, at)
    A.add(buf, 0.6 * A.chime([84, 88, 91, 96], 0.07, 0.3), 0.4)
    return buf


# ------------------------------------------------------------------ render util
def encode(frame_fn, dur, audio, out):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    wp = out + ".wav"; a = audio / (np.abs(audio).max() + 1e-9) * 0.9
    with wave.open(wp, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(A.SR); w.writeframes((a * 32767).astype(np.int16).tobytes())
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wp, "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "44100", "-ac", "2",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for fi in range(round(dur * FPS)): p.stdin.write(frame_fn(fi / FPS).tobytes())
    p.stdin.close(); p.wait(); os.remove(wp)
    return out


def render_intro():
    return encode(intro_frame, INTRO_DUR, intro_audio(INTRO_DUR), os.path.join(PAKET, "intro.mp4"))


def render_endscreen():
    return encode(end_frame, END_DUR, end_audio(END_DUR), os.path.join(PAKET, "endscreen.mp4"))


def rakit(ids):
    """intro + adegan + end screen jadi satu video"""
    parts = [os.path.join(PAKET, "intro.mp4")] + [os.path.join(OUT, i + ".mp4") for i in ids] + [os.path.join(PAKET, "endscreen.mp4")]
    lst = os.path.join(WORK, "rakit.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    out = os.path.join(OUT, "rakitan_" + "_".join(ids) + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", out], check=True)
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "intro"
    if cmd == "intro": print(render_intro())
    elif cmd == "endscreen": print(render_endscreen())
    elif cmd == "rakit": print(rakit(sys.argv[2].split(",")))
    elif cmd == "preview":
        d = os.path.join(WORK, "mg"); os.makedirs(d, exist_ok=True)
        for t in (0.3, 1.5, 3.2, 4.0, 5.5, 6.7): intro_frame(t).resize((640, 360)).save(os.path.join(d, f"intro_{t}.jpg"))
        for t in (0.4, 1.0, 5.0, 19.6): end_frame(t).resize((640, 360)).save(os.path.join(d, f"end_{t}.jpg"))
