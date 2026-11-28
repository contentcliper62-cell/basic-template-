"""Efek alam untuk Dunia Robot Cilik (Episode 3: Misteri Hutan Ajaib).

sungai(), batu_energi(), bunga(), hewan(), daun(), gelombang(), holo_hutan(), panel_peringatan()
Semua fungsi menggambar langsung ke frame dalam koordinat layar; S(wx, wy) mengubah koordinat dunia -> layar, z = zoom kamera.
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter
import engine as E

W, H = 1920, 1080
_C = {}


def scaled(im, s):
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)


def alpha(im, a):
    if a >= 0.99: return im
    im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * max(0.0, min(1.0, a))))); return im


def put(fr, im, x, y):
    fr.paste(im, (int(x - im.width / 2), int(y - im.height / 2)), im)


# ------------------------------------------------------------------ sungai
def sungai(fr, t, S, z, kilau):
    """sungai melintang di tanah; kilau 0 (kusam) .. 1 (berkilau)"""
    d = ImageDraw.Draw(fr, "RGBA")
    top = [S(x, 700 + 25 * math.sin(x / 260)) for x in range(-200, W + 260, 60)]
    bot = [S(x, 800 + 30 * math.sin(x / 230 + 1)) for x in range(W + 200, -260, -60)]
    c = tuple(int(a + (b - a) * kilau) for a, b in zip((105, 125, 150), (70, 170, 245)))
    d.polygon(top + bot, fill=c + (240,))
    d.line(top, fill=(190, 210, 230, 200), width=max(2, int(6 * z))); d.line(bot, fill=(60, 75, 95, 220), width=max(2, int(6 * z)))
    for k in range(14):  # riak air
        x = (k * 150 + t * 40) % (W + 300) - 150; y = 745 + 20 * math.sin(k)
        p, q = S(x, y), S(x + 70, y)
        d.line((p, q), fill=(200, 230, 255, int(60 + 120 * kilau)), width=max(1, int(4 * z)))
    if kilau > 0.05:
        rnd = random.Random(int(t * 6))
        for k in range(int(26 * kilau)):
            x = rnd.uniform(0, W); y = rnd.uniform(715, 790)
            g = E.glow_dot(rnd.choice([4, 6]), (220, 245, 255)); px, py = S(x, y)
            fr.paste(g, (int(px - g.width / 2), int(py - g.height / 2)), g)


def tanaman(fr, S, z, x, y, segar):
    """tanaman kecil; segar 0 (layu) .. 1 (segar dan berbunga)"""
    key = ("tan", round(segar, 1))
    if key not in _C:
        im = Image.new("RGBA", (220, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        g = tuple(int(a + (b - a) * segar) for a, b in zip((120, 120, 70), (70, 190, 80)))
        bend = 60 * (1 - segar)
        d.line([(110, 250), (110, 150), (110 + bend, 80 + bend * 0.6)], fill=g, width=12, joint="curve")
        for sx, sy, r in ((80, 170, 30), (140, 150, 30)):
            d.ellipse((sx - r, sy - r * 0.55 + bend * 0.3, sx + r, sy + r * 0.55 + bend * 0.3), fill=g)
        if segar > 0.6:
            cx, cy = 110 + bend, 70 + bend * 0.6
            for a in range(0, 360, 72):
                d.ellipse((cx + 22 * math.cos(math.radians(a)) - 18, cy + 22 * math.sin(math.radians(a)) - 18,
                           cx + 22 * math.cos(math.radians(a)) + 18, cy + 22 * math.sin(math.radians(a)) + 18), fill=(255, 140, 200))
            d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=(255, 220, 80))
        _C[key] = im
    im = scaled(_C[key], 0.75 * z); px, py = S(x, y)
    fr.paste(im, (int(px - im.width / 2), int(py - im.height)), im)


# ------------------------------------------------------------------ batu energi
def batu_energi(fr, t, S, z, x, y, tutup, terang=0.0):
    """batu kristal biru; tutup 1 = tertutup akar & daun, 0 = bersih. terang menambah cahaya"""
    px, py = S(x, y)
    nyala = (1 - tutup) * 0.85 + 0.15 + terang
    g = _C.get("bglow")
    if g is None:
        g = Image.new("RGBA", (800, 560), (90, 200, 255, 0)); m = Image.new("L", g.size, 0)
        ImageDraw.Draw(m).ellipse((100, 80, 700, 480), fill=255); g.putalpha(m.filter(ImageFilter.GaussianBlur(80))); _C["bglow"] = g
    gl = alpha(scaled(g, z * (0.8 + 0.5 * nyala)), min(1, nyala) * (0.8 + 0.2 * math.sin(t * 3)))
    put(fr, gl, px, py - 80 * z)
    cr = _C.get("bcr")
    if cr is None:
        cr = E.make_crystal(230); _C["bcr"] = cr
    c2 = alpha(scaled(cr, z * 0.9), 0.35 + 0.65 * min(1, nyala))
    put(fr, c2, px, py - 110 * z)
    if tutup > 0.02:
        key = "akar"
        if key not in _C:
            im = Image.new("RGBA", (560, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            rnd = random.Random(4); roots = []
            for k in range(7):  # akar tebal melengkung di atas batu
                x0 = 40 + k * 78 + rnd.uniform(-15, 15); pts = [(x0, 380)]
                for j in range(4):
                    pts.append((pts[-1][0] + rnd.uniform(-55, 55) + (280 - x0) * 0.18, pts[-1][1] - rnd.uniform(60, 85)))
                roots.append((pts, rnd.randint(30, 42)))
            for pts, wd in roots: d.line(pts, fill=(70, 45, 25), width=wd + 10, joint="curve")
            for pts, wd in roots: d.line(pts, fill=(135, 90, 55), width=wd, joint="curve")
            for pts, wd in roots: d.line([(x + 6, y) for x, y in pts], fill=(170, 120, 75), width=max(4, wd // 4), joint="curve")
            for k in range(20):  # dedaunan dengan garis tepi
                lx, ly = rnd.uniform(70, 490), rnd.uniform(70, 300); r = rnd.uniform(30, 48); c = rnd.choice([(70, 150, 60), (95, 170, 70), (130, 160, 50), (160, 125, 50)])
                leaf = Image.new("RGBA", (int(r * 2 + 8), int(r * 1.3 + 8)), (0, 0, 0, 0)); ld = ImageDraw.Draw(leaf)
                ld.ellipse((4, 4, r * 2 + 4, r * 1.3 + 4), fill=c, outline=(40, 70, 30), width=4); ld.line((8, r * 0.65 + 4, r * 2, r * 0.65 + 4), fill=(40, 80, 30), width=3)
                leaf = leaf.rotate(rnd.uniform(0, 180), expand=True, resample=Image.BICUBIC); im.alpha_composite(leaf, (int(lx - leaf.width / 2), int(ly - leaf.height / 2)))
            _C[key] = im
        ak = alpha(scaled(_C[key], z * 0.85), min(1, tutup * 1.3))
        put(fr, ak, px, py - 120 * z)


# ------------------------------------------------------------------ bunga, hewan, daun, gelombang
def bunga(fr, t, S, z, mekar_mulai=None):
    """bunga di tanah; mekar_mulai = detik mulai mekar (None = sudah mekar)"""
    rnd = random.Random(9)
    for k in range(22):
        x = rnd.uniform(40, W - 40); y = rnd.uniform(760, 930); col = rnd.choice([(255, 120, 190), (255, 210, 70), (170, 140, 255), (120, 220, 255), (255, 150, 90)])
        s = 1.0 if mekar_mulai is None else max(0, min(1.15, (t - mekar_mulai - k * 0.12) / 0.4))
        if s <= 0.02: continue
        key = ("bng", col)
        if key not in _C:
            im = Image.new("RGBA", (90, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            for a in range(0, 360, 60):
                cx, cy = 45 + 22 * math.cos(math.radians(a)), 45 + 22 * math.sin(math.radians(a))
                d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=col)
            d.ellipse((33, 33, 57, 57), fill=(255, 240, 120)); _C[key] = im
        im = scaled(_C[key], z * 1.1 * s); px, py = S(x, y)
        fr.paste(im, (int(px - im.width / 2), int(py - im.height / 2)), im)


def _kelinci():
    if "kel" not in _C:
        im = Image.new("RGBA", (160, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((40, 10, 66, 80), fill=(250, 250, 255)); d.ellipse((76, 10, 102, 80), fill=(250, 250, 255))
        d.ellipse((47, 22, 59, 70), fill=(255, 190, 210)); d.ellipse((83, 22, 95, 70), fill=(255, 190, 210))
        d.ellipse((20, 85, 140, 165), fill=(250, 250, 255)); d.ellipse((35, 55, 115, 125), fill=(250, 250, 255))
        d.ellipse((55, 80, 67, 94), fill=(40, 40, 60)); d.ellipse((85, 80, 97, 94), fill=(40, 40, 60))
        d.ellipse((70, 98, 82, 106), fill=(255, 140, 170)); _C["kel"] = im
    return _C["kel"]


def _burung(col):
    key = ("brg", col)
    if key not in _C:
        im = Image.new("RGBA", (110, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((20, 20, 80, 70), fill=col); d.ellipse((60, 10, 95, 45), fill=col)
        d.polygon([(93, 26), (108, 30), (93, 34)], fill=(255, 180, 50)); d.ellipse((75, 20, 83, 28), fill=(30, 30, 40))
        _C[key] = im
    return _C[key]


def hewan(fr, t, S, z, mulai):
    """kelinci melompat dan burung terbang, muncul sejak detik 'mulai'"""
    u = t - mulai
    if u < 0: return
    for k, (x0, dirn) in enumerate(((-150, 1), (W + 150, -1))):
        x = x0 + dirn * min(u * 260, 520 + k * 80); hop = abs(math.sin(u * 6 + k)) * 60
        im = scaled(_kelinci(), z * 0.8)
        if dirn < 0: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        px, py = S(x, 1000 - hop); fr.paste(im, (int(px - im.width / 2), int(py - im.height)), im)
    for k, col in enumerate(((255, 120, 120), (120, 200, 255), (255, 210, 70))):
        x = (-120 + (u * 220 + k * 420)) % (W + 240) - 120; y = 160 + 70 * k + 25 * math.sin(u * 3 + k)
        im = scaled(_burung(col), z * (0.8 + 0.2 * abs(math.sin(u * 12 + k))))
        px, py = S(x, y); fr.paste(im, (int(px - im.width / 2), int(py - im.height / 2)), im)


def daun(fr, t, S, z, x, y, u):
    """daun berterbangan keluar dari titik (x, y), u = detik sejak mulai"""
    rnd = random.Random(31)
    for k in range(16):
        v = (u * 0.6 + k / 16) % 1
        ang = rnd.uniform(-2.6, -0.5); sp = rnd.uniform(250, 520)
        lx = x + math.cos(ang) * sp * v + 30 * math.sin(v * 12 + k); ly = y + math.sin(ang) * sp * v + 260 * v * v
        col = rnd.choice([(80, 150, 60), (110, 140, 40), (140, 110, 40)])
        im = Image.new("RGBA", (40, 24), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((0, 0, 39, 23), fill=col + (int(255 * (1 - v)),))
        im = im.rotate(v * 720 + k * 40, expand=True)
        px, py = S(lx, ly); fr.paste(scaled(im, z), (int(px), int(py)), scaled(im, z))


def gelombang(fr, t, S, z, x, y, u):
    """gelombang cahaya biru yang menyebar dari batu (u = detik sejak mulai)"""
    if u < 0 or u > 4.5: return
    d = ImageDraw.Draw(fr, "RGBA"); px, py = S(x, y)
    for k in range(3):
        r = (u - k * 0.5) * 700 * z
        if r <= 0: continue
        a = max(0, int(200 * (1 - (u - k * 0.5) / 3.5)))
        d.ellipse((px - r, py - r * 0.45, px + r, py + r * 0.45), outline=(140, 230, 255, a), width=max(2, int(14 * z)))


# ------------------------------------------------------------------ panel HQ
def holo_hutan(t):
    """panel hologram berisi pemandangan hutan yang meredup"""
    base = _C.get("hh")
    if base is None:
        base = E.panel(760, 420, col=(20, 90, 150), border=(150, 240, 255), alpha=170)
        th = E.bg_big("forest").resize((330, 186))
        th = Image.blend(Image.new("RGB", th.size, (10, 15, 40)), th, 0.45)
        base.paste(th, (30, 90)); d = ImageDraw.Draw(base)
        d.text((240, 18), "HUTAN AJAIB", font=E.font(52), fill=(220, 250, 255))
        _C["hh"] = base
    im = base.copy(); d = ImageDraw.Draw(im)
    lvl = 0.35 - 0.12 * ((t * 0.15) % 1)
    d.text((390, 95), "Energi cahaya", font=E.font(38), fill=(255, 255, 255))
    d.rounded_rectangle((390, 145, 730, 195), 12, outline=(220, 250, 255), width=4)
    d.rounded_rectangle((397, 152, 397 + int(326 * lvl), 188), 9, fill=(255, 170, 60))
    if int(t * 2.5) % 2 == 0:
        d.text((390, 215), "MENURUN!", font=E.font(64), fill=(255, 120, 90), stroke_width=4, stroke_fill=(80, 20, 0))
    for yy in range(0, im.height, 6): d.line((8, yy, im.width - 8, yy), fill=(200, 250, 255, 18))
    return im


def panel_peringatan(text):
    key = ("warn", text)
    if key not in _C:
        f = E.font(84); tw = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=f)
        p = E.panel(int(tw) + 240, 170, col=(70, 10, 20), border=(255, 80, 80), alpha=225); d = ImageDraw.Draw(p)
        d.polygon([(60, 130), (110, 40), (160, 130)], fill=(255, 210, 60)); d.text((100, 52), "!", font=E.font(70), fill=(60, 10, 10))
        d.text((190, 30), text, font=f, fill=(255, 235, 235), stroke_width=5, stroke_fill=(120, 0, 0))
        _C[key] = p
    return _C[key]
