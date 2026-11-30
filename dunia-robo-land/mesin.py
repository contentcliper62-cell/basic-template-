"""ROBO BALL MAKER (Episode 4: Tiko dan Mesin Pembuat Bola) dan sistem bola warna-warni.

draw_mesin()  : mesin bulat futuristik (biru, kuning, merah, putih), kubah transparan berisi bola,
                layar digital, tombol merah/kuning/biru, papan PETUNJUK, corong keluarnya bola.
BallSim       : bola yang keluar dari corong, memantul, menggelinding, lalu diam di tanah (tumpukan).
keranjang()   : keranjang merah/kuning/biru tempat bola dikumpulkan.
petunjuk()    : panel petunjuk penggunaan mesin.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import engine as E

W, H, FPS = 1920, 1080, 24
COLS = [(255, 70, 70), (255, 205, 40), (60, 150, 255), (90, 220, 120), (200, 110, 255), (255, 140, 60)]
MW, MH = 640, 660          # kanvas mesin
CHUTE = (95, 470)          # ujung corong (kiri) pada kanvas
_C = {}


def scaled(im, s):
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)


def ball(col, r):
    key = ("ball", col, r)
    if key not in _C:
        S = 3; d = 2 * r * S + 8
        im = Image.new("RGBA", (d, d), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
        g.ellipse((4, 4, d - 4, d - 4), fill=col, outline=tuple(int(c * 0.6) for c in col), width=2 * S)
        g.ellipse((d * 0.25, d * 0.18, d * 0.48, d * 0.38), fill=(255, 255, 255, 200))
        _C[key] = im.resize((2 * r + 3, 2 * r + 3), Image.LANCZOS)
    return _C[key]


# ------------------------------------------------------------------ mesin
def _body():
    if "body" in _C: return _C["body"]
    S = 2; im = Image.new("RGBA", (MW * S, MH * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    s = lambda *p: [v * S for v in p]
    d.rounded_rectangle(s(150, 600, 520, 650), 20 * S, fill=(90, 100, 120))             # kaki
    d.rounded_rectangle(s(130, 300, 540, 620), 70 * S, fill=(245, 247, 252))             # badan
    d.rounded_rectangle(s(130, 520, 540, 620), 60 * S, fill=(50, 120, 230))
    d.rectangle(s(140, 505, 530, 525), fill=(255, 205, 40))
    d.polygon(s(140, 440, 40, 450, 40, 500, 140, 505), fill=(255, 205, 40))               # corong
    d.ellipse(s(25, 440, 70, 510), fill=(60, 70, 90))
    d.rounded_rectangle(s(200, 330, 470, 430), 18 * S, fill=(25, 35, 60), outline=(150, 220, 255), width=5 * S)  # layar
    for i, c in enumerate(((255, 70, 70), (255, 205, 40), (60, 150, 255))):               # tombol
        d.ellipse(s(215 + i * 85, 450, 270 + i * 85, 500), fill=c, outline=(255, 255, 255), width=4 * S)
    d.rounded_rectangle(s(548, 380, 630, 520), 10 * S, fill=(255, 250, 220), outline=(200, 160, 60), width=4 * S)  # papan petunjuk
    d.text((556 * S, 388 * S), "PETUN-", font=E.font(18 * S), fill=(120, 80, 20))
    d.text((556 * S, 410 * S), "JUK", font=E.font(18 * S), fill=(120, 80, 20))
    for k in range(4): d.line(s(558, 445 + k * 16, 620, 445 + k * 16), fill=(170, 140, 90), width=3 * S)
    _C["body"] = im.resize((MW, MH), Image.LANCZOS)
    return _C["body"]


def _dome(t, on):
    im = Image.new("RGBA", (MW, MH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((150, 40, 520, 360), fill=(180, 230, 255, 90), outline=(220, 245, 255, 255), width=8)
    rnd = random.Random(3)
    for k in range(22):  # bola di dalam kubah, berputar saat mesin menyala
        a = rnd.uniform(0, 6.28) + (t * 2.2 if on else 0) * rnd.uniform(0.6, 1.2)
        r_ = rnd.uniform(30, 120); cx = 335 + r_ * math.cos(a); cy = 230 + 0.6 * r_ * math.sin(a) + (0 if on else 40)
        b = ball(COLS[k % 6], 26); im.alpha_composite(b, (int(cx - b.width / 2), int(cy - b.height / 2)))
    d.ellipse((205, 80, 290, 150), fill=(255, 255, 255, 110))
    return im


def draw_mesin(t, on, mode, press=None, shake=0.0):
    """mode: 'siap' | 'produksi' | 'permainan' | 'mati'. press: indeks tombol yang menyala (0/1/2)."""
    im = Image.new("RGBA", (MW, MH), (0, 0, 0, 0))
    if on:  # cahaya di belakang mesin
        g = Image.new("RGBA", (MW, MH), (120, 220, 255, 0)); m = Image.new("L", (MW, MH), 0)
        ImageDraw.Draw(m).ellipse((100, 40, 560, 620), fill=int(120 + 60 * math.sin(t * 6)))
        g.putalpha(m.filter(ImageFilter.GaussianBlur(50))); im.alpha_composite(g)
    im.alpha_composite(_body()); im.alpha_composite(_dome(t, on))
    d = ImageDraw.Draw(im)
    if mode == "produksi":
        if int(t * 3) % 2 == 0: d.rounded_rectangle((212, 342, 458, 418), 10, fill=(150, 20, 30))
        d.text((228, 348), "PRODUKSI", font=E.font(40), fill=(255, 230, 230)); d.text((235, 383), "OTOMATIS!", font=E.font(30), fill=(255, 200, 120))
    elif mode == "permainan":
        d.text((222, 348), "MODE", font=E.font(34), fill=(160, 255, 180)); d.text((222, 380), "PERMAINAN", font=E.font(32), fill=(160, 255, 180))
        d.ellipse((410, 355, 450, 395), fill=(90, 220, 120)); d.line([(418, 375), (428, 386), (444, 364)], fill=(255, 255, 255), width=6)
    elif mode == "siap":
        for i, c in enumerate(COLS[:4]):
            cx = 255 + i * 52; cy = 380 + 6 * math.sin(t * 4 + i); d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=c)
    if on:
        for i, (x, c) in enumerate(((175, (255, 80, 80)), (495, (90, 255, 140)))):  # lampu kedip
            if (t * 2 + i * 0.5) % 1 < 0.5: d.ellipse((x - 14, 300, x + 14, 328), fill=c)
    if press is not None:
        cx = 242 + press * 85; d.ellipse((cx - 40, 435, cx + 40, 515), outline=(255, 255, 255), width=6)
    if shake:
        im = im.rotate(shake * math.sin(t * 40), resample=Image.BICUBIC)
    return im


# ------------------------------------------------------------------ bola
class BallSim:
    """Bola dihitung sekali per adegan supaya setiap frame (dan setiap core) konsisten."""

    def __init__(self, rate_fn, dur, chute_world, pile0=0, seed=7, max_balls=520, area=(60, 1500)):
        rnd = random.Random(seed); self.balls = []
        g, dt = 1900.0, 1.0 / FPS
        for k in range(pile0):  # bola yang sudah ada sejak awal adegan
            self.balls.append(dict(t0=-1, col=rnd.choice(COLS), r=rnd.randint(20, 28), rank=rnd.random(),
                                   path=None, rest=(rnd.uniform(*area), rnd.uniform(860, 1060))))
        acc = 0.0; t = 0.0; cx, cy = chute_world
        while t < dur and len(self.balls) < max_balls:
            acc += rate_fn(t) * dt
            while acc >= 1 and len(self.balls) < max_balls:
                acc -= 1
                x, y = cx, cy; vx = rnd.uniform(-720, -180); vy = rnd.uniform(-650, -250); floor = rnd.uniform(860, 1060)
                path = []
                for _ in range(int(6 * FPS)):
                    path.append((x, y)); vy += g * dt; x += vx * dt; y += vy * dt
                    if y > floor: y = floor; vy = -vy * 0.5; vx *= 0.8
                    if x < area[0]: x = area[0]; vx = -vx * 0.6
                    if abs(vy) < 60 and y >= floor - 1: vx *= 0.9
                    if abs(vx) < 8 and abs(vy) < 60 and y >= floor - 1: break
                self.balls.append(dict(t0=t, col=rnd.choice(COLS), r=rnd.randint(20, 28), rank=rnd.random(), path=path, rest=path[-1]))
            t += dt

    def spawn_times(self):
        return [b["t0"] for b in self.balls if b["t0"] >= 0]

    def draw(self, fr, t, S, z, kumpul=0.0, back=True, split=975):
        """kumpul 0..1: bagian bola yang sudah dikumpulkan (hilang dengan efek mengecil)."""
        for b in self.balls:
            if b["t0"] > t: continue
            i = int((t - b["t0"]) * FPS)
            if b["t0"] < 0 or i >= len(b["path"]): x, y = b["rest"]
            else: x, y = b["path"][i]
            if (y < split) != back: continue
            s = 1.0
            if kumpul > b["rank"]:
                s = 1 - (kumpul - b["rank"]) / 0.04
                if s <= 0: continue
            im = ball(b["col"], max(4, int(b["r"] * z * s))); px, py = S(x, y)
            fr.paste(im, (int(px - im.width / 2), int(py - im.height)), im)


# ------------------------------------------------------------------ keranjang & petunjuk
def keranjang(fr, S, z, x, y, col, isi):
    """keranjang berwarna; isi 0..1 tumpukan bola di dalamnya"""
    key = ("kr", col)
    if key not in _C:
        im = Image.new("RGBA", (220, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.polygon([(10, 40), (210, 40), (185, 165), (35, 165)], fill=col, outline=(255, 255, 255))
        for k in range(1, 5): d.line((10 + k * 40, 40, 35 + k * 30, 165), fill=tuple(int(c * 0.7) for c in col), width=5)
        d.rounded_rectangle((0, 28, 220, 52), 10, fill=tuple(int(c * 0.8) for c in col), outline=(255, 255, 255), width=3)
        _C[key] = im
    im = Image.new("RGBA", (220, 240), (0, 0, 0, 0))
    if isi > 0.02:  # tumpukan bola menyembul di atas bibir keranjang
        rnd = random.Random(sum(col)); n = int(14 * isi)
        for k in range(n):
            b = ball(col, 22); bx = 25 + (k % 5) * 34 + rnd.uniform(-5, 5); by = 88 - (k // 5) * 24 - (12 if k % 5 in (1, 3) else 0)
            im.alpha_composite(b, (int(bx), int(by)))
    im.alpha_composite(_C[key], (0, 70))
    im = scaled(im, z * 0.9); px, py = S(x, y)
    fr.paste(im, (int(px - im.width / 2), int(py - im.height)), im)


def petunjuk():
    if "ptj" in _C: return _C["ptj"]
    p = E.panel(860, 420, col=(255, 250, 225), border=(220, 170, 60), alpha=245)
    d = ImageDraw.Draw(p)
    d.text((40, 22), "PETUNJUK PENGGUNAAN", font=E.font(54), fill=(130, 80, 20))
    rows = [("1. Pilih MODE PERMAINAN", (40, 90, 160)), ("2. Tekan tombol MULAI", (40, 90, 160)),
            ("3. Jangan gunakan mode", (190, 40, 40)), ("    PRODUKSI OTOMATIS!", (190, 40, 40))]
    for i, (tx, c) in enumerate(rows):
        d.text((50, 110 + i * 70), tx, font=E.font(48), fill=c)
    _C["ptj"] = p
    return p
