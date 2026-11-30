"""Animasi per adegan dengan robot yang bergerak dan kamera dinamis.

Pakai:
  EP=ep01_asli python voices_local.py          # buat suara (sekali)
  EP=ep01_asli python adegan.py preview        # gambar pratinjau (storyboard)
  EP=ep01_asli python adegan.py render [a03,a04]
Hasil: output/<EP>/<id_adegan>.mp4 (+ gabungan semua adegan)
"""
import os, sys, math, random, wave, subprocess, json
from collections import OrderedDict
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import engine as E
from config import ROOT, WORK, OUT, script
import audiolib as A
import motion as M
import flyer as F
import alam as AL
import mesin as MS

W, H, FPS = 1920, 1080, 24


def first_lines():
    seen = {}
    for sc in script.SCENES:
        for k, (sp, text, o) in enumerate(sc["lines"], 1):
            n = E.SPK.get(sp)
            if n and n not in seen: seen[n] = f"{sc['id']}_{k:02d}"
    return set(seen.values())


FIRST = first_lines()
FLOOR = 0.965 * H
CH = 0.50 * H
POS = {4: [0.2, 0.4, 0.6, 0.8], 5: [0.13, 0.30, 0.47, 0.64, 0.83]}
COL = E.COLORS


# ------------------------------------------------------------------ timeline
def wav(lid):
    with wave.open(os.path.join(WORK, "voice", lid + ".wav")) as w:
        sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    hop = sr // FPS
    env = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a), hop)] or [0])
    env = np.convolve(env / (env.max() + 1e-6), [0.25, 0.5, 0.25], mode="same")
    return len(a) / sr, env


def timeline(sc):
    cur = sc.get("lead", 0.8); lines = []
    for k, (sp, text, o) in enumerate(sc["lines"], 1):
        lid = f"{sc['id']}_{k:02d}"; dur, env = wav(lid)
        st = cur + o.get("pre", 0.4)
        lines.append(dict(lid=lid, sp=sp, text=text, o=o, start=st, end=st + dur, dur=dur, env=env))
        cur = st + dur + 0.3 + o.get("hold", 0)
    return lines, math.ceil((cur + 0.8) * FPS) / FPS


# ------------------------------------------------------------------ sprites (rotasi, squash) dengan cache LRU
LRU = OrderedDict()


def spr(name, h, ang=0.0, sq=0.0, bright=1.0):
    key = (name, int(h / 6) * 6, round(ang), round(sq, 2), round(bright, 1))
    if key in LRU:
        LRU.move_to_end(key); return LRU[key]
    src = E.char_img(name)
    hh = max(8, key[1]); ww = int(src.width * hh / src.height)
    im = src.resize((max(4, int(ww * (1 - key[3] * 0.6))), max(4, int(hh * (1 + key[3])))), Image.BILINEAR)
    if key[4] < 1:
        r, g, b, a = im.split(); f = key[4]
        im = Image.merge("RGBA", [c.point(lambda v: int(v * f)) for c in (r, g, b)] + [a])
    if key[2]:
        im = im.rotate(key[2], resample=Image.BICUBIC, expand=True)
    LRU[key] = im
    if len(LRU) > 500: LRU.popitem(last=False)
    return im


# ------------------------------------------------------------------ properti (alat, bekal, tanda)
_P = {}


def prop(kind):
    if kind in _P: return _P[kind]
    if kind == "scanner":
        im = Image.new("RGBA", (150, 210), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((10, 10, 140, 200), 24, fill=(60, 70, 90), outline=(200, 210, 230), width=5)
        d.rounded_rectangle((25, 28, 125, 110), 12, fill=(10, 40, 20))
        d.line([(30, 70), (50, 70), (60, 45), (72, 95), (84, 60), (95, 70), (120, 70)], fill=(90, 255, 120), width=5)
        for i, c in enumerate([(255, 80, 80), (255, 220, 60), (90, 255, 120)]):
            d.ellipse((30 + i * 35, 135, 55 + i * 35, 160), fill=c)
        d.line((75, 10, 75, -30), fill=(200, 210, 230), width=6)
    elif kind == "bekal":
        im = Image.new("RGBA", (240, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.arc((70, 0, 170, 80), 180, 360, fill=(255, 210, 60), width=14)
        d.rounded_rectangle((10, 40, 230, 180), 28, fill=(255, 90, 90), outline=(255, 255, 255), width=6)
        d.rectangle((10, 95, 230, 115), fill=(255, 210, 60))
        d.ellipse((100, 85, 140, 125), fill=(255, 255, 255))
    elif kind == "excl":
        im = E.text_img("!", 170, fill=(255, 230, 60), stroke=10, stroke_fill=(150, 0, 20))
    elif kind == "quest":
        im = E.text_img("?", 150, fill=(160, 230, 255), stroke=9, stroke_fill=(20, 30, 80))
    elif kind == "haha":
        im = E.text_img("Ha ha!", 70, fill=(255, 255, 255), stroke=7, stroke_fill=(20, 20, 60))
    elif kind == "z":
        im = E.text_img("Z", 90, fill=(200, 220, 255), stroke=7, stroke_fill=(30, 30, 80))
    elif kind == "tablet":
        im = Image.new("RGBA", (330, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, 329, 229), 22, fill=(60, 200, 255, 90), outline=(150, 240, 255, 255), width=4)
        d.text((22, 10), "ANALISIS", font=E.font(36), fill=(220, 250, 255))
    elif kind == "mimpi":  # gelembung khayalan: pohon berbuah baterai
        im = Image.new("RGBA", (420, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for cx_, cy_, r_ in ((210, 150, 150), (110, 170, 80), (310, 170, 80), (170, 70, 75), (260, 70, 75)):
            d.ellipse((cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_), fill=(255, 255, 255, 235))
        d.ellipse((70, 300, 110, 340), fill=(255, 255, 255, 235)); d.ellipse((40, 345, 64, 369), fill=(255, 255, 255, 235))
        d.rectangle((195, 160, 225, 250), fill=(140, 90, 50))
        d.ellipse((120, 50, 300, 190), fill=(90, 200, 90))
        for bx_, by_ in ((160, 90), (230, 80), (195, 135), (255, 140)):
            d.rounded_rectangle((bx_, by_, bx_ + 26, by_ + 44), 5, fill=(255, 210, 60), outline=(60, 60, 60), width=3)
            d.rectangle((bx_ + 8, by_ - 6, bx_ + 18, by_), fill=(60, 60, 60))
            d.text((bx_ + 6, by_ + 4), "+", font=E.font(28), fill=(60, 60, 60))
    elif kind == "mimpi_awan":  # gelembung khayalan: kendaraan terbang di atas awan
        im = prop("mimpi").copy(); d = ImageDraw.Draw(im)
        for cx_, cy_, r_ in ((210, 150, 150), (110, 170, 80), (310, 170, 80), (170, 70, 75), (260, 70, 75)):
            d.ellipse((cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_), fill=(235, 245, 255, 245))
        for cx_, cy_, r_ in ((150, 200, 40), (200, 190, 50), (255, 200, 40)):
            d.ellipse((cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_), fill=(255, 255, 255))
        fl = F.front_layer().resize((230, 108), Image.LANCZOS); im.alpha_composite(fl, (95, 70))
    elif kind == "heart":
        im = Image.new("RGBA", (80, 72), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((0, 0, 44, 44), fill=(255, 120, 200)); d.ellipse((36, 0, 80, 44), fill=(255, 120, 200))
        d.polygon([(3, 30), (77, 30), (40, 72)], fill=(255, 120, 200))
    elif kind == "bulb":
        im = Image.new("RGBA", (200, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for a in range(0, 360, 40):
            r0, r1 = 78, 100
            d.line((100 + r0 * math.cos(math.radians(a)), 95 + r0 * math.sin(math.radians(a)), 100 + r1 * math.cos(math.radians(a)), 95 + r1 * math.sin(math.radians(a))), fill=(255, 230, 80), width=8)
        d.ellipse((45, 40, 155, 150), fill=(255, 240, 120), outline=(255, 255, 255), width=4)
        d.rectangle((75, 145, 125, 185), fill=(170, 170, 185)); d.line((75, 160, 125, 160), fill=(120, 120, 130), width=4)
        d.ellipse((70, 60, 95, 85), fill=(255, 255, 255))
    elif kind == "box":
        im = Image.new("RGBA", (230, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((5, 30, 225, 165), 16, fill=(230, 140, 50), outline=(255, 255, 255), width=5)
        d.rectangle((5, 30, 225, 62), fill=(200, 110, 40)); d.arc((75, 0, 155, 60), 180, 360, fill=(90, 90, 100), width=12)
        d.line((60, 95, 170, 95), fill=(255, 210, 120), width=8); d.ellipse((100, 110, 130, 140), fill=(255, 210, 120))
    elif kind == "check":
        im = Image.new("RGBA", (150, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((4, 4, 146, 146), fill=(70, 210, 110), outline=(255, 255, 255), width=7)
        d.line([(38, 78), (65, 105), (114, 48)], fill=(255, 255, 255), width=16, joint="curve")
    elif kind == "raincloud":
        im = Image.new("RGBA", (260, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for cx_, cy_, r_ in ((80, 80, 55), (140, 60, 65), (195, 85, 50), (130, 100, 55)):
            d.ellipse((cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_), fill=(110, 120, 150))
    elif kind == "star":
        im = M.star(34, (255, 230, 70))
    elif kind == "cloud":
        im = Image.new("RGBA", (520, 260), (0, 0, 0, 0)); m = Image.new("L", (520, 260), 0); d = ImageDraw.Draw(m)
        for cx_, cy_, r_ in ((150, 160, 85), (260, 120, 115), (370, 160, 85), (260, 180, 90)):
            d.ellipse((cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_), fill=235)
        im = Image.new("RGBA", (520, 260), (255, 255, 255, 0)); im.putalpha(m.filter(ImageFilter.GaussianBlur(10)))
    else:
        raise KeyError(kind)
    _P[kind] = im
    return im


def scaled(im, s):
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)


def with_alpha(im, a):
    if a >= 0.99: return im
    im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * max(0, a)))); return im


# ------------------------------------------------------------------ hologram
def hologram(t, flick):
    base = _P.get("holo_base")
    if base is None:
        base = E.panel(760, 400, col=(20, 90, 150), border=(150, 240, 255), alpha=165)
        d = ImageDraw.Draw(base)
        d.text((280, 18), "KRISTAL ENERGI", font=E.font(46), fill=(220, 250, 255))
        _P["holo_base"] = base
    im = base.copy(); d = ImageDraw.Draw(im)
    cr = E.make_crystal(220); jx = int(random.uniform(-8, 8)) if flick else 0
    im.alpha_composite(with_alpha(cr, 0.6 if flick else 1.0), (60 + jx, 400 // 2 - cr.height // 2 + 20))
    lvl = 0.23 + 0.1 * math.sin(t * 2)
    d.rounded_rectangle((300, 120, 720, 175), 14, outline=(220, 250, 255), width=4)
    d.rounded_rectangle((308, 128, 308 + int(404 * lvl), 167), 10, fill=(255, 80, 80))
    d.text((300, 185), f"Energi: {int(lvl * 100)}%", font=E.font(44), fill=(255, 255, 255))
    if int(t * 2.5) % 2 == 0:
        d.text((300, 255), "TIDAK STABIL!", font=E.font(64), fill=(255, 90, 90), stroke_width=4, stroke_fill=(80, 0, 0))
    for y in range(0, im.height, 6):  # garis scan hologram
        d.line((8, y, im.width - 8, y), fill=(200, 250, 255, 18))
    return im


# ------------------------------------------------------------------ kamera
def cam_target(spec, xs, seats=None):
    if spec == "wide": return (W / 2, H / 2, 1.0)
    if seats:  # robot duduk di kendaraan: seats = {nama: (x, y_kepala)}, "flyer" = pusat kendaraan
        kind, who = spec.split(":")
        if who == "flyer": return (seats["_c"][0], seats["_c"][1], 1.35)
        names = who.split(","); x = sum(seats[n][0] for n in names) / len(names); y = sum(seats[n][1] for n in names) / len(names)
        return (x, y + 30, {"close": 1.75, "medium": 1.5, "two": 1.6}[kind])
    kind, who = spec.split(":")
    names = who.split(",")
    x = sum(xs[n] for n in names) / len(names)
    z = {"close": 1.7, "medium": 1.32, "two": 1.4}[kind]
    y = FLOOR - CH * (0.62 if kind == "close" else 0.5)
    return (x, y, z)


def clamp_cam(cx, cy, z):
    hw, hh = W / 2 / z, H / 2 / z
    cx = min(max(cx, -96 + hw), W + 96 - hw); cy = min(max(cy, -54 + hh), H + 54 - hh)
    return cx, cy, z


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def ease_back(x):
    x = min(1, max(0, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


# ------------------------------------------------------------------ frame
class Scene:
    def __init__(self, sc):
        self.sc = sc; self.lines, self.dur = timeline(sc)
        self.ui = True  # False untuk Short: tanpa subtitle, label nama, judul adegan, dan transisi
        self.cast = sc["cast"]; pos = sc.get("pos") or POS[len(self.cast)]
        self.fl = sc.get("flyer"); self.naik = bool(self.fl and self.fl.get("mode") == "naik")
        self.x0 = {n: pos[i] * W for i, n in enumerate(self.cast)}
        self.big = E.bg_big(sc["bg"]) if sc["bg"] != "aerial" else None
        if sc["bg"] == "aerial":
            d = os.path.join(WORK, "aerial")
            if not os.path.exists(os.path.join(d, "0192.jpg")):
                os.makedirs(d, exist_ok=True)
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(ROOT, "assets/video/aerial_roboland.mp4"),
                                "-vf", "scale=2112:1188,fps=24", os.path.join(d, "%04d.jpg")], check=True)
        self.comics = []  # (waktu, kata, warna, nama_robot_atau_None)
        if sc.get("intro_sfx"):
            for w, off, c in M.COMIC.get(sc["intro_sfx"], []): self.comics.append((0.3 + off, w, c, None))
        for l in self.lines:
            fx = l["o"].get("sfx"); who = E.SPK.get(l["sp"])
            at = l["start"] - 0.15 + (l["dur"] - 1.2 if fx == "whoosh_late" else 0)
            for w, off, c in M.COMIC.get(fx, []): self.comics.append((at + off, w, c, who))
            if "flicker" in l["o"].get("fx", []):
                for k in range(4):
                    for w, off, c in M.COMIC["flicker"]: self.comics.append((l["start"] + 0.8 + k * 1.6 + off, w, c, None))
        if sc.get("grade") == "dusk":
            a = np.asarray(self.big).astype(np.float32) * np.array([0.95, 0.78, 0.72]) * 0.78
            self.big = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        self.big_terang = None
        self.pulih = next((l for l in self.lines if "pulih" in l["o"].get("fx", [])), None)
        if sc.get("grade") == "redup":  # hutan meredup (biru gelap); dengan fx "pulih" berubah terang lagi
            if self.pulih: self.big_terang = self.big
            a = np.asarray(self.big).astype(np.float32); g = a.mean(axis=2, keepdims=True)
            a = (a * 0.55 + g * 0.45) * np.array([0.42, 0.5, 0.75])
            self.big = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        if sc.get("batu"): self.x0["batu"] = sc["batu"]["x"]
        self.ms = sc.get("mesin"); self.bsim = None
        if self.ms:
            self.x0["mesin"] = self.ms["x"]
            ms_s = self.ms.get("scale", 0.75); left = self.ms["x"] - MS.MW * ms_s / 2; top = self.ms["ground"] - MS.MH * ms_s
            self.chute = (left + MS.CHUTE[0] * ms_s, top + MS.CHUTE[1] * ms_s)
        if sc.get("bola") is not None and self.ms:
            b0 = sc["bola"]
            self.bsim = MS.BallSim(lambda tt: self.kf(tt, "bola", "rate", b0.get("rate", 0.0)), self.dur, self.chute,
                                   pile0=b0.get("tumpuk", 0), seed=sum(map(ord, sc["id"])), area=(60, self.chute[0] - 40))

    FLY0 = dict(dx=0.0, dy=0.0, ang=0.0, s=1.0, eng=0.0, wob=0.0, build=1.0, bob=0.0)

    def fly(self, t):
        """keadaan kendaraan pada waktu t (interpolasi dari arahan 'fly' di tiap dialog)"""
        cur = dict(self.FLY0); cur.update({k: v for k, v in (self.fl or {}).items() if k in self.FLY0})
        for l in self.lines:
            f = l["o"].get("fly")
            if not f or t < l["start"] + f.get("at", 0) * l["dur"]: continue
            t0 = l["start"] + f.get("at", 0) * l["dur"]; dur = f.get("dur", 1.0)
            u = ease((t - t0) / dur) if dur > 0 else 1
            prev = dict(cur)
            for k in self.FLY0:
                if k in f: cur[k] = prev[k] + (f[k] - prev[k]) * u
        return cur

    def flyer_pose(self, t):
        st = self.fly(t); fl = self.fl
        sc_ = fl.get("scale", 1.0) * st["s"]
        cxw, cyw = F.center_from_ground(fl.get("x", W / 2) + st["dx"], fl.get("ground", FLOOR - 10) + st["dy"], sc_)
        ang = st["ang"] + st["wob"] * math.sin(t * 6.5)
        cyw += st["wob"] * 2 * math.sin(t * 4.3) + st["bob"] * math.sin(t * 2.2)
        if st["eng"] > 0.3 and st["dy"] > -5: cyw += 2 * math.sin(t * 45)  # getar mesin di landasan
        return st, sc_, cxw, cyw, ang

    def seats(self, t):
        st, sc_, cxw, cyw, ang = self.flyer_pose(t)
        out = {"_c": (cxw, cyw)}
        for n in self.fl.get("riders", []):
            out[n] = (cxw + (F.SEATS[n] - F.CW / 2) * sc_, cyw + (F.SEAT_FEET - F.ROBOT_H * 0.75 - F.CH / 2) * sc_)
        return out

    def kf(self, t, key, field, default):
        """nilai yang berubah per dialog, mis. batu=dict(tutup=0.5, dur=3)"""
        cur = (self.sc.get(key) or {}).get(field, default)
        for l in self.lines:
            f = l["o"].get(key)
            if not f or field not in f or t < l["start"]: continue
            prev = cur; u = ease((t - l["start"]) / f.get("dur", 1.5)); cur = prev + (f[field] - prev) * u
        return cur

    def step(self, t, key, field, default):
        """nilai terakhir (tanpa transisi) dari arahan dialog, mis. mesin=dict(mode="produksi")"""
        cur = (self.sc.get(key) or {}).get(field, default)
        for l in self.lines:
            f = l["o"].get(key)
            if f and field in f and t >= l["start"] + f.get("at", 0) * l["dur"]: cur = f[field]
        return cur

    def terang(self, t):
        if self.big_terang is None: return 0.0 if self.sc.get("grade") == "redup" else 1.0
        return ease((t - self.pulih["start"] - 0.3) / 4.0)

    def line_at(self, t):
        cur = None
        for l in self.lines:
            if l["start"] - 0.05 <= t <= l["end"] + 0.35: cur = l
        return cur

    def last_started(self, t):
        cur = None
        for l in self.lines:
            if l["start"] - 0.25 <= t: cur = l
        return cur

    def camera(self, t):
        prev = (W / 2, H / 2, 1.0); cur = prev; t0 = 0
        for l in self.lines:
            if t >= l["start"] - 0.25:
                prev = cur; cur = cam_target(l["o"].get("cam", "wide"), self.x0, self.seats(t) if self.naik else None); t0 = l["start"] - 0.25
        u = ease((t - t0) / 0.7)
        c = [a + (b - a) * u for a, b in zip(prev, cur)]
        c[0] += 5 * math.sin(t * 0.7); c[1] += 3 * math.sin(t * 0.9 + 1)
        c[2] *= 1 + 0.015 * t / max(self.dur, 1)
        return clamp_cam(*c)

    def clouds(self, fr, t, S, z, back):
        rnd = random.Random(21 if back else 22)
        speed = self.sc.get("awan_speed", 260) * (0.5 if back else 1.3)
        for j in range(5 if back else 3):
            y = rnd.uniform(0.05, 0.45) * H if back else rnd.uniform(0.1, 0.9) * H
            x = (rnd.uniform(0, 1) * (W + 900) - t * speed * rnd.uniform(0.8, 1.2)) % (W + 900) - 450
            c = prop("cloud"); sc_ = (0.6 if back else 1.4) * rnd.uniform(0.8, 1.2)
            im = with_alpha(scaled(c, sc_), 0.75 if back else 0.55)
            fr.paste(im, (int(x - im.width / 2), int(y - im.height / 2)), im)

    def blueprint(self, fr, u, S, z):
        key = "bp"
        if key not in _P:
            sp_ = lambda n, hh: spr(n, hh, 0, 0, 1.0)
            img, _ = F.compose(0, [], sp_, on=False)
            edge = img.split()[3].filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(5))
            g = Image.new("RGBA", img.size, (140, 235, 255, 0)); g.putalpha(edge)
            p_ = E.panel(img.width + 80, img.height + 130, col=(20, 90, 150), border=(150, 240, 255), alpha=150)
            p_.alpha_composite(g, (40, 90))
            tt = E.text_img("ROBO FLYER X1", 60, fill=(220, 250, 255), stroke=5, stroke_fill=(20, 60, 110))
            p_.alpha_composite(tt, ((p_.width - tt.width) // 2, 10))
            _P[key] = p_
        p_ = _P[key]; a = ease(u / 0.5)
        im = with_alpha(scaled(p_, 0.62 * z * max(0.05, ease_back(u / 0.5))), a * (0.9 + 0.1 * math.sin(u * 9)))
        px, py = S(W / 2, 300)
        fr.paste(im, (int(px - im.width / 2), int(py - im.height / 2)), im)

    def acts(self, name, t):
        """aksi yang aktif untuk robot ini: daftar (aksi, u=waktu sejak mulai, line)"""
        out = []
        for l in self.lines:
            a = l["o"].get("act", {})
            act = a.get(name) or a.get("all")
            if act and t >= l["start"] - 0.1:
                out.append((act, t - l["start"], l))
        return out

    def frame(self, t):
        self._flash = 0
        cx, cy, z = self.camera(t)
        box = (cx - W / 2 / z + 96, cy - H / 2 / z + 54, cx + W / 2 / z + 96, cy + H / 2 / z + 54)
        if self.big is None:
            i = int(t * FPS) % 382; i = i if i < 191 else 381 - i
            big = Image.open(os.path.join(WORK, "aerial", f"{i + 1:04d}.jpg"))
            fr = big.resize((W, H), Image.BILINEAR, box=box)
        else:
            fr = self.big.resize((W, H), Image.BILINEAR, box=box)
            if self.big_terang is not None:
                m = self.terang(t)
                if m > 0.01: fr = Image.blend(fr, self.big_terang.resize((W, H), Image.BILINEAR, box=box), m)
        S = lambda wx, wy: ((wx - cx) * z + W / 2, (wy - cy) * z + H / 2)
        al = self.line_at(t); spk = E.SPK.get(al["sp"]) if al else None
        fx = set(f for l in self.lines if t >= l["start"] for f in l["o"].get("fx", []))
        bright = 1.0
        if "flicker" in fx:
            v = math.sin(t * 31) + math.sin(t * 17.3) + math.sin(t * 7.1)
            bright = 0.55 if v > 1.2 else (0.85 if v > 0.6 else 1.0)
            if bright < 1: fr = Image.blend(Image.new("RGB", (W, H)), fr, bright)
        over = []  # (gambar, x, y) di layar, digambar setelah robot
        # hologram (Adegan HQ)
        if self.sc.get("hologram"):
            l0 = self.lines[0]; ha = ease((t - l0["start"] + 0.2) / 0.8)
            if ha > 0.02:
                hx, hy = S(W / 2, 330)
                d = ImageDraw.Draw(fr, "RGBA")
                bx, by = S(W / 2, FLOOR - 40)
                d.polygon([(bx - 40 * z, by), (bx + 40 * z, by), (hx + 330 * z, hy + 190 * z), (hx - 330 * z, hy + 190 * z)], fill=(120, 220, 255, int(35 * ha)))
                hg = scaled(AL.holo_hutan(t) if self.sc.get("hologram") == "hutan" else hologram(t, random.random() < 0.08), z)
                hg = with_alpha(hg, ha * (0.9 + 0.1 * math.sin(t * 9)))
                fr.paste(hg, (int(hx - hg.width / 2), int(hy - hg.height / 2)), hg)
        # efek latar
        if self.ms:
            on = self.step(t, "mesin", "on", self.ms.get("on", 0)); mode = self.step(t, "mesin", "mode", self.ms.get("mode", "mati"))
            press = self.step(t, "mesin", "tekan", None); rate = self.kf(t, "bola", "rate", (self.sc.get("bola") or {}).get("rate", 0.0))
            mi = MS.draw_mesin(t, on, mode, press, shake=2.5 if rate > 3 else (1.0 if on and rate > 0 else 0))
            mi = scaled(mi, self.ms.get("scale", 0.75) * z); px_, py_ = S(self.ms["x"], self.ms["ground"])
            fr.paste(mi, (int(px_ - mi.width / 2), int(py_ - mi.height)), mi)
            if al and al["o"].get("sorot") == "petunjuk":
                ms_s = self.ms.get("scale", 0.75); qx, qy = S(self.ms["x"] - MS.MW * ms_s / 2 + 589 * ms_s, self.ms["ground"] - MS.MH * ms_s + 450 * ms_s)
                rr = (70 + 15 * math.sin(t * 8)) * z; d_ = ImageDraw.Draw(fr)
                d_.ellipse((qx - rr, qy - rr, qx + rr, qy + rr), outline=(255, 230, 60), width=max(3, int(9 * z)))
        if self.bsim:
            self._kumpul = self.kf(t, "bola", "kumpul", self.sc["bola"].get("kumpul", 0.0))
            self.bsim.draw(fr, t, S, z, self._kumpul, back=True)
        m_ = self.terang(t)
        if self.sc.get("sungai") is not None:
            AL.sungai(fr, t, S, z, max(self.sc["sungai"], m_ if self.pulih else 0))
        if self.sc.get("tanaman"):
            tx_, ty_ = self.sc["tanaman"]; AL.tanaman(fr, S, z, tx_, ty_, self.kf(t, "tanaman_segar", "v", 0.0) if not self.pulih else m_)
        if self.sc.get("bunga"):
            AL.bunga(fr, t, S, z, None if self.sc["bunga"] == "mekar" else (self.pulih["start"] + 1.0 if self.pulih else 1e9))
        if self.sc.get("batu"):
            b_ = self.sc["batu"]
            AL.batu_energi(fr, t, S, z, b_["x"], b_["y"], self.kf(t, "batu", "tutup", b_.get("tutup", 0.0)), self.kf(t, "batu", "terang", b_.get("terang", 0.0)))
            if self.pulih: AL.gelombang(fr, t, S, z, b_["x"], b_["y"] - 80, t - self.pulih["start"] - 0.3)
            for l in self.lines:
                if "daun" in l["o"].get("fx", []) and l["start"] <= t <= l["end"] + 1.0:
                    AL.daun(fr, t, S, z, b_["x"], b_["y"] - 140, t - l["start"])
        hw = next((l for l in self.lines if "hewan" in l["o"].get("fx", [])), None)
        if self.sc.get("hewan") or hw:
            AL.hewan(fr, t, S, z, 0.0 if self.sc.get("hewan") else hw["start"])
        if al and "alert" in al["o"].get("fx", []):
            pa = AL.panel_peringatan(self.sc.get("alert_text", "SINYAL DARURAT!")); u_ = ease_back((t - al["start"]) / 0.4)
            fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 0, 0)), 0.12 * (0.5 + 0.5 * math.sin(t * 10)))
            fr.paste(pa, ((W - pa.width) // 2, int(40 - (1 - u_) * 260)), pa)
        if "awan" in self.sc.get("efek", []):
            self.clouds(fr, t, S, z, back=True)
        if self.sc.get("blueprint"):
            bl = next(l for l in self.lines if l["o"].get("blueprint"))
            if t >= bl["start"] - 0.1:
                self.blueprint(fr, t - bl["start"], S, z)
        flyer_img = None
        if self.fl:
            st, sc_, cxw, cyw, fang = self.flyer_pose(t)
            riders = self.fl.get("riders", []) if self.naik else []
            env = {}
            for n in riders:
                dy, scl = 0.0, 1.0
                if al and (E.SPK.get(al["sp"]) == n or al["sp"] == "S"):
                    i = int((t - al["start"]) * FPS); e = al["env"][i] if 0 <= i < len(al["env"]) else 0
                    dy -= 14 * e; scl += 0.03 * e
                for act, u, l in self.acts(n, t):
                    end = l["end"] - l["start"]
                    if act == "tawa" and u < end + 0.3: dy -= abs(math.sin(u * 12)) * 10
                    if act == "lompat" and u < end + 0.4: dy -= 45 * abs(math.sin(min(1, u / 0.5) * math.pi))
                    if act in ("kagum", "lucu") and u < end + 0.3: dy -= abs(math.sin(u * 7)) * 20
                dy += 3 * math.sin(t * 3 + F.SEATS[n])
                env[n] = (dy, scl)
            sprite_fn = lambda n, hh: spr(n, hh, 0, 0, 1.0)
            img, hd = F.compose(t, riders, sprite_fn, build=st["build"], engine=st["eng"], on=st["build"] > 0.98,
                                scale=sc_ * z, ang=fang, env=env)
            px2, py2 = S(cxw, cyw)
            flyer_img = (img, px2 - img.width / 2, py2 - img.height / 2)
            self._rider_heads = {n: (px2 + hx, py2 + hy) for n, (hx, hy) in hd.items()}
            if not self.naik:
                fr.paste(img, (int(flyer_img[1]), int(flyer_img[2])), img)
            if self.sc.get("reveal"):
                rl = next(l for l in self.lines if l["o"].get("reveal"))
                u = t - rl["start"]
                if 0 <= u < 3.5:
                    for j in range(10):
                        a2 = u * 1.6 + j * 0.63; rr = img.width * (0.45 + 0.08 * math.sin(u * 3 + j))
                        g = E.glow_dot(7, (255, 240, 140)); fr.paste(g, (int(px2 + rr * math.cos(a2) - 21), int(py2 + rr * 0.4 * math.sin(a2) - 21)), g)
            if self.sc.get("percikan") or "percikan" in fx:
                rnd = random.Random(int(t * 8))
                for j in range(6):
                    qx = px2 + rnd.uniform(-0.4, 0.4) * img.width; qy = py2 + rnd.uniform(-0.15, 0.25) * img.height
                    for q in range(4):
                        g = E.glow_dot(4, (255, 200, 90)); fr.paste(g, (int(qx + rnd.uniform(-30, 30) - 12), int(qy + rnd.uniform(-30, 20) - 12)), g)
        else:
            self._rider_heads = {}
        if self.sc.get("partikel") == "kunang":
            rnd = random.Random(11)
            for j in range(34):
                bx0, by0 = rnd.uniform(0, W), rnd.uniform(H * 0.15, H * 0.85); ph2 = rnd.uniform(0, 6.3)
                px2, py2 = S(bx0 + 40 * math.sin(t * 0.7 + ph2), by0 + 30 * math.sin(t * 0.9 + ph2 * 2))
                tw = 0.5 + 0.5 * math.sin(t * 3 + ph2)
                g = E.glow_dot(4 if tw < 0.5 else 6, rnd.choice([(200, 255, 140), (140, 230, 255), (255, 240, 150)]))
                fr.paste(g, (int(px2 - g.width / 2), int(py2 - g.height / 2)), g)
        cb = next((l for l in self.lines if "cahaya_biru" in l["o"].get("fx", [])), None)
        if cb and t >= cb["start"] - 0.2:
            a = ease((t - cb["start"] + 0.2) / 0.8) * (0.75 + 0.25 * math.sin(t * 4))
            wx, wy = self.sc.get("cahaya_pos", (W * 0.46, H * 0.52))
            key = "bluelight"
            if key not in _P:
                gl = Image.new("RGBA", (700, 500), (90, 190, 255, 0)); m = Image.new("L", (700, 500), 0)
                ImageDraw.Draw(m).ellipse((90, 70, 610, 430), fill=255); m = m.filter(ImageFilter.GaussianBlur(60))
                ImageDraw.Draw(m).ellipse((260, 190, 440, 310), fill=255); gl.putalpha(m.filter(ImageFilter.GaussianBlur(25)))
                _P[key] = gl
            gl = with_alpha(scaled(_P[key], z * 1.2), a); px2, py2 = S(wx, wy)
            for _ in range(2): fr.paste(gl, (int(px2 - gl.width / 2), int(py2 - gl.height / 2)), gl)
            for j in range(8):
                ang2 = t * 1.5 + j * 0.785; g = E.glow_dot(5, (150, 230, 255))
                qx, qy = S(wx + 120 * math.cos(ang2), wy + 70 * math.sin(ang2))
                fr.paste(g, (int(qx - g.width / 2), int(qy - g.height / 2)), g)
        # robot
        n = len(self.cast); draws = []
        for k, name in enumerate(self.cast if not self.naik else []):
            x = self.x0[name]; feet = FLOOR; h = CH; ang = 0.0; sq = 0.0; alpha = 1.0
            ml = next((l for l in self.lines if (l["o"].get("act", {}).get(name) or l["o"].get("act", {}).get("all")) == "masuk"), None)
            if ml and t < ml["start"] - 0.1: x -= 0.8 * W
            ph = k * 1.9
            feet -= 4 * math.sin(2 * math.pi * 0.7 * t + ph); ang += 1.6 * math.sin(2 * math.pi * 0.35 * t + ph)
            sq += 0.012 * math.sin(2 * math.pi * 0.7 * t + ph)
            sx = E.SPK.get(al["sp"]) if al else None
            if al and al["sp"] not in ("N", "S") and sx != name and sx in self.x0:
                ang += -3.5 * math.copysign(1, self.x0[sx] - x)  # condong ke arah yang bicara
            if al and (sx == name or (al["sp"] == "S")):
                i = int((t - al["start"]) * FPS); e = al["env"][i] if 0 <= i < len(al["env"]) else 0
                sq += 0.06 * e; feet -= 16 * e; ang += 2.5 * math.sin(t * 9) * e
            for act, u, l in self.acts(name, t):
                end = l["end"] - l["start"]
                if act == "kaget" and u < end + 0.4:
                    j = math.sin(min(1, u / 0.55) * math.pi) if u < 0.55 else 0
                    feet -= 90 * j; sq += 0.12 * j; x -= 40 * ease(u / 0.3)
                    if u < 0.4: x += 8 * math.sin(t * 80)
                    if 0 <= u < 0.12: self._flash = 0.35
                    m = scaled(prop("excl"), z * 0.8 * ease_back(u / 0.35)); px, py = S(x + 120, FLOOR - CH * 1.0)
                    over.append((m, px - m.width / 2, py - m.height / 2 + 10 * math.sin(t * 10)))
                elif act == "kaget":
                    x -= 40 * (1 - ease((u - end - 0.4) / 0.8))
                if act in ("scan", "alat") and u < end + 0.6:
                    lift = 40 if act == "alat" else 0
                    s = scaled(prop("scanner"), z * 0.8 * ease_back(u / 0.4))
                    px, py = S(x + CH * 0.30, FLOOR - CH * 0.62 - lift - 10 * math.sin(t * 4))
                    over.append((s, px - s.width / 2, py - s.height / 2))
                    if act == "scan":
                        d = ImageDraw.Draw(fr, "RGBA"); sw = math.sin(t * 3)
                        ax, ay = px, py - 40 * z
                        tx1, ty1 = S(x + CH * 0.30 + 380 + 150 * sw, FLOOR - CH * 1.25)
                        tx2, ty2 = S(x + CH * 0.30 + 520 + 150 * sw, FLOOR - CH * 0.7)
                        over.append(("beam", [(ax, ay), (tx1, ty1), (tx2, ty2)], None))
                    if act == "alat":
                        for j in range(5):
                            g = E.glow_dot(5, (150, 255, 170)); a2 = t * 4 + j * 1.26
                            over.append((g, px + 90 * z * math.cos(a2) - g.width / 2, py + 90 * z * math.sin(a2) - g.height / 2))
                if act == "pikir" and u < end + 0.4:
                    ang += 7 * ease(u / 0.6) * (1 - ease((u - end) / 0.4)); feet -= 6 * math.sin(t * 3)
                    m = scaled(prop("quest"), z * 0.8 * ease_back(u / 0.4)); px, py = S(x + 90, FLOOR - CH * 1.1)
                    over.append((m, px - m.width / 2, py - m.height / 2 + 8 * math.sin(t * 4)))
                    for j in range(3):
                        g = E.glow_dot(4, (200, 160, 255)); px2, py2 = S(x + 30 + j * 28, FLOOR - CH * 0.98 + j * -18)
                        if (t * 3) % 3 > j: over.append((g, px2 - g.width / 2, py2 - g.height / 2))
                if act == "lucu" and u < end + 0.3:
                    feet -= abs(math.sin(u * 7)) * 45; ang += 7 * math.sin(u * 14); sq += 0.05 * abs(math.sin(u * 7))
                if act == "tawa" and u < end + 0.3:
                    feet -= abs(math.sin(u * 12)) * 12; ang += 4 * math.sin(u * 24)
                    if u < end:
                        m = scaled(prop("haha"), z * 0.9); px, py = S(x - 140 + 25 * math.sin(u * 5), FLOOR - CH * 1.05 - (u % 1.2) * 60)
                        over.append((with_alpha(m, 1 - (u % 1.2) / 1.2), px - m.width / 2, py))
                if act == "maju":
                    a = ease(u / 0.6) * (1 - ease((u - end - 0.3) / 0.7)) if self.sc["id"] != "a03" else ease(u / 0.8)
                    x += (W / 2 - x) * 0.18 * a; h *= 1 + 0.12 * a; feet += 30 * a
                    if u < 0.8: feet -= abs(math.sin(u * 10)) * 15 * (1 - a)
                if act == "tablet" and u < end + 0.6:
                    tb = prop("tablet").copy(); d = ImageDraw.Draw(tb)
                    for j in range(5):
                        hb = 40 + 80 * abs(math.sin(t * 2 + j))
                        d.rectangle((30 + j * 58, 210 - hb, 70 + j * 58, 210), fill=(150, 240, 255, 200))
                    tb = scaled(with_alpha(tb, ease(u / 0.4)), z * 0.85)
                    px, py = S(x + CH * 0.48, FLOOR - CH * 0.85)
                    over.append((tb, px - tb.width / 2, py - tb.height / 2))
                if act == "bekal" and u < end + 0.8:
                    feet -= abs(math.sin(u * 8)) * 25
                    b = scaled(prop("bekal"), z * 0.75 * ease_back(u / 0.4))
                    px, py = S(x + CH * 0.42, FLOOR - CH * 0.82 - abs(math.sin(u * 8)) * 25)
                    over.append((b, px - b.width / 2, py - b.height / 2))
                if act == "masuk" and u < 2.2:
                    v = (u - k * 0.18) / 1.6
                    if v < 1:
                        x -= (1 - ease(v)) * 0.8 * W; feet -= abs(math.sin(u * 9)) * 22; ang += 4 * math.sin(u * 9)
                if act == "kagum" and u < end + 0.5:
                    feet -= abs(math.sin(u * 5)) * 30; ang += 3 * math.sin(u * 5); sq += 0.03 * abs(math.sin(u * 5))
                    for j in range(3):
                        v = (u * 0.7 + j / 3) % 1
                        hr = scaled(prop("heart"), z * (0.5 + 0.4 * v)); px, py = S(x - 120 + j * 110, FLOOR - CH * 1.0 - 160 * v)
                        over.append((with_alpha(hr, 1 - v), px - hr.width / 2, py))
                    for j in range(6):
                        g = E.glow_dot(5, (255, 240, 150)); a2 = t * 3 + j * 1.05
                        px, py = S(x + 160 * math.cos(a2), FLOOR - CH * 0.75 + 80 * math.sin(a2))
                        over.append((g, px - g.width / 2, py - g.height / 2))
                if act == "takut" and u < end + 0.3:
                    x += 6 * math.sin(t * 60); h *= 0.97; ang += 2 * math.sin(t * 45)
                if act in ("mimpi", "mimpi_awan") and u < end + 0.6:
                    feet -= abs(math.sin(u * 6)) * 15
                    b = scaled(prop(act), z * 0.62 * ease_back(u / 0.45)); px, py = S(x + CH * 0.62, FLOOR - CH * 0.98 + 8 * math.sin(t * 2))
                    over.append((with_alpha(b, 1 - ease((u - end - 0.2) / 0.4)), px - b.width / 2, py - b.height / 2))
                if act == "ide" and u < end + 0.5:
                    feet -= 30 * abs(math.sin(min(1, u / 0.5) * math.pi)) if u < 0.5 else 0
                    b = scaled(prop("bulb"), z * 0.7 * ease_back(u / 0.4)); px, py = S(x + 60, FLOOR - CH * 1.08 + 6 * math.sin(t * 4))
                    over.append((b, px - b.width / 2, py - b.height / 2))
                if act == "bawa":
                    if u < end + 0.6:
                        x += 160 * math.sin(u * 2.2); feet -= abs(math.sin(u * 9)) * 18; ang += 4 * math.sin(u * 9)
                        b = scaled(prop("box"), z * 0.7); px, py = S(x, FLOOR - CH * 1.0 - abs(math.sin(u * 9)) * 18)
                        over.append((b, px - b.width / 2, py - b.height / 2))
                if act == "kerja" and u < end + 0.5:
                    feet -= abs(math.sin(u * 6 + k)) * 14; ang += 3 * math.sin(u * 12)
                    rnd2 = random.Random(int(t * 10) + k)
                    for j in range(7):
                        g = E.glow_dot(4, (255, 200, 90)); px, py = S(x + CH * 0.3 + rnd2.uniform(-40, 60), FLOOR - CH * 0.55 + rnd2.uniform(-50, 40))
                        over.append((g, px - g.width / 2, py - g.height / 2))
                if act == "cek" and u < end + 0.6:
                    c_ = scaled(prop("check"), z * 0.75 * ease_back(u / 0.35)); px, py = S(x + 80, FLOOR - CH * 1.02)
                    over.append((c_, px - c_.width / 2, py - c_.height / 2))
                if act == "sedih" and u < end + 0.5:
                    a_ = ease(u / 0.6) * (1 - ease((u - end) / 0.5))
                    ang += -7 * a_; h *= 1 - 0.05 * a_; feet += 10 * a_
                    rc = scaled(prop("raincloud"), z * 0.6); px, py = S(x, FLOOR - CH * 1.12 + 5 * math.sin(t * 2))
                    over.append((with_alpha(rc, a_), px - rc.width / 2, py - rc.height / 2))
                    for j in range(5):
                        v = (u * 1.4 + j / 5) % 1
                        g = E.glow_dot(4, (120, 170, 255)); qx, qy = S(x - 60 + j * 30, FLOOR - CH * 1.08 + 120 * v)
                        over.append((with_alpha(g, a_ * (1 - v)), qx - g.width / 2, qy - g.height / 2))
                if act == "pusing" and u < end + 1.0:
                    ang += 8 * math.sin(u * 5)
                    for j in range(4):
                        a2 = t * 5 + j * 1.57; st_ = scaled(prop("star"), z * 0.8); px, py = S(x + 110 * math.cos(a2), FLOOR - CH * 1.0 + 30 * math.sin(a2))
                        over.append((st_, px - st_.width / 2, py - st_.height / 2))
                if act == "tunjuk" and u < end + 0.4:
                    ang -= 7 * ease(u / 0.4); x += 20 * ease(u / 0.4)
                    for j in range(5):
                        v = (u * 1.2 + j / 5) % 1; g = E.glow_dot(5, (255, 240, 150))
                        px, py = S(x + 150 + 500 * v, FLOOR - CH * 0.95 - 220 * v)
                        over.append((with_alpha(g, 1 - v), px - g.width / 2, py - g.height / 2))
                if act == "tekan" and u < end + 0.8:
                    a_ = ease(u / 0.5) * (1 - ease((u - end) / 0.8)); x += 170 * a_; ang -= 8 * a_
                    if 0.4 < u < 0.9:
                        g = E.glow_dot(10, (255, 255, 200)); qx, qy = S(x + CH * 0.42, FLOOR - CH * 0.55)
                        over.append((g, qx - g.width / 2, qy - g.height / 2))
                if act == "panik" and u < end + 0.6:
                    x += 230 * math.sin(u * 4.5); feet -= abs(math.sin(u * 13)) * 30; ang += 9 * math.sin(u * 9)
                    for j in range(3):
                        v = (u * 1.6 + j / 3) % 1; g = E.glow_dot(5, (140, 200, 255)); qx, qy = S(x - 80 + j * 80, FLOOR - CH * 1.02 + 60 * v)
                        over.append((with_alpha(g, 1 - v), qx - g.width / 2, qy - g.height / 2))
                if act == "pilah" and u < end + 0.6:
                    feet -= max(0, math.sin(u * 7)) * 35; ang += 5 * math.sin(u * 7)
                    bi = MS.ball(((255, 70, 70), (255, 205, 40), (60, 150, 255))[int(u * 1.2) % 3], max(4, int(34 * z)))
                    qx, qy = S(x, FLOOR - CH * 1.08 - max(0, math.sin(u * 7)) * 35)
                    over.append((bi, qx - bi.width / 2, qy - bi.height / 2))
                if act == "lompat" and u < end + 0.6:
                    v = u - k * 0.06
                    j = math.sin(min(1, max(0, v) / 0.6) * math.pi) if 0 <= v < 0.6 else 0
                    feet -= 140 * j; sq += 0.15 * j - (0.08 if 0.6 <= v < 0.75 else 0)
                if act == "keluar":
                    v = u - (end - 0.2) - (n - 1 - k) * 0.12
                    if v > 0:
                        x += 900 * v + 700 * v * v; ang -= 9; feet -= abs(math.sin(v * 16)) * 30
                        if v < 1.4:
                            for j in range(3):
                                g = E.glow_dot(6, (230, 220, 200)); px2, py2 = S(x - 150 - j * 60, FLOOR - 15)
                                over.append((with_alpha(g, 0.6), px2 - g.width / 2, py2 - g.height / 2))
            draws.append((name, x, feet, h, ang, sq, bright))
        if "zzz" in fx:
            l = next(l for l in self.lines if "zzz" in l["o"].get("fx", []))
            u = t - l["start"]
            if u < l["dur"] + 0.6:
                for j in range(3):
                    v = (u * 0.8 + j / 3) % 1
                    m = scaled(prop("z"), z * (0.5 + 0.5 * v)); px, py = S(self.x0["tiko"] + 140 + 70 * v + 20 * math.sin(v * 6), FLOOR - CH * 1.0 - 220 * v)
                    over.append((with_alpha(m, 1 - v), px, py))
        for name, x, feet, h, ang, sq, br in draws:
            sp = spr(name, h * z, ang, sq, max(0.6, br))
            px, py = S(x, feet)
            if px + sp.width / 2 < -50 or px - sp.width / 2 > W + 50: continue
            sh = E.glow_dot(30, (0, 0, 0))  # bayangan di lantai
            fr.paste(sh.resize((int(sp.width * 0.9), int(60 * z))), (int(px - sp.width * 0.45), int(py - 35 * z)), sh.resize((int(sp.width * 0.9), int(60 * z))))
            fr.paste(sp, (int(px - sp.width / 2), int(py - sp.height + (sp.height - h * z * (1 + sq)) * 0.5)), sp)
        if flyer_img and self.naik:
            fr.paste(flyer_img[0], (int(flyer_img[1]), int(flyer_img[2])), flyer_img[0])
        if "awan" in self.sc.get("efek", []):
            self.clouds(fr, t, S, z, back=False)
        if self.naik:  # aksi robot yang duduk di kendaraan
            for nm, (hx, hy) in self._rider_heads.items():
                for act, u, l in self.acts(nm, t):
                    end = l["end"] - l["start"]
                    if act == "pusing" and u < end + 1.0:
                        for j in range(4):
                            a2 = t * 5 + j * 1.57; st_ = scaled(prop("star"), z * 0.8)
                            over.append((st_, hx + 95 * z * math.cos(a2) - st_.width / 2, hy + 10 + 28 * z * math.sin(a2) - st_.height / 2))
                    if act == "tawa" and u < end:
                        m = scaled(prop("haha"), z * 0.7); over.append((with_alpha(m, 1 - (u % 1.2) / 1.2), hx - m.width / 2, hy - 60 * z - (u % 1.2) * 50))
                    if act == "scan" and u < end + 0.4:
                        sc_ = scaled(prop("scanner"), z * 0.55 * ease_back(u / 0.4))
                        over.append((sc_, hx + 80 * z - sc_.width / 2, hy + 90 * z - sc_.height / 2))
                        over.append(("beam", [(hx + 80 * z, hy + 60 * z), (hx + 520 * z, hy - 80 * z + 60 * math.sin(t * 3) * z), (hx + 560 * z, hy + 180 * z)], None))
                    if act == "pikir" and u < end + 0.3:
                        q_ = scaled(prop("quest"), z * 0.6 * ease_back(u / 0.4))
                        over.append((q_, hx + 40 * z - q_.width / 2, hy - 90 * z - q_.height / 2 + 6 * math.sin(t * 4)))
                    if act in ("kagum",) and u < end + 0.3:
                        for j in range(5):
                            g = E.glow_dot(5, (255, 240, 150)); a2 = t * 3 + j * 1.25
                            over.append((g, hx + 90 * z * math.cos(a2) - 15, hy + 50 * z * math.sin(a2) - 15))
        if self.bsim:
            self.bsim.draw(fr, t, S, z, self._kumpul, back=False)
            if self.sc.get("keranjang") and al and (al["o"].get("bola") or {}).get("kumpul") is not None:
                for j in range(5):  # bola melayang masuk keranjang
                    v = (t * 0.9 + j / 5) % 1; kx = self.sc["keranjang"][j % 3]; sx0 = 250 + j * 170
                    bx = sx0 + (kx - sx0) * v; by = 1000 - 260 * math.sin(v * math.pi) - 60 * v
                    bi = MS.ball(((255, 70, 70), (255, 205, 40), (60, 150, 255))[j % 3], max(4, int(22 * z))); qx, qy = S(bx, by)
                    fr.paste(bi, (int(qx - bi.width / 2), int(qy - bi.height / 2)), bi)
        if self.sc.get("keranjang"):
            isi = self.kf(t, "bola", "kumpul", (self.sc.get("bola") or {}).get("kumpul", 0.0))
            for j, (kx, kc) in enumerate(zip(self.sc["keranjang"], ((255, 70, 70), (255, 205, 40), (60, 150, 255)))):
                MS.keranjang(fr, S, z, kx, 1010, kc, isi)
        if self.sc.get("partikel") == "jejak":
            for j in range(40):
                v = ((j / 40) + t * 0.12) % 1
                rx = -100 + v * (W + 300); ry = H * 0.74 - 50 * math.sin(v * 3.2) + 8 * math.sin(t * 3 + j)
                g = E.glow_dot(12 if (j + int(t * 5)) % 4 == 0 else 9, (80, 190, 255)); px2, py2 = S(rx, ry)
                fr.paste(g, (int(px2 - g.width / 2), int(py2 - g.height / 2)), g)
        heads = {nm: S(x, feet - h * 1.0) for nm, x, feet, h, *_ in draws}
        heads.update(self._rider_heads)
        for nm, x, feet, h, *_ in draws:
            for act, u, l in self.acts(nm, t):
                if act == "kaget" and u < 0.45:
                    hx, hy = heads[nm]; M.speed_radial(fr, hx, hy + 60 * z, u / 0.45)
                if act == "keluar":
                    v = u - (l["end"] - l["start"] - 0.2)
                    if v > 0:
                        px, py = S(x, feet)
                        if -200 < px < W + 600: M.speed_streaks(fr, px - h * z * 0.25, py - h * z * 0.9, py - h * z * 0.1, t)
                if act == "lompat" and 0 <= u < 0.5:
                    px, py = S(x, feet)
                    d = ImageDraw.Draw(fr, "RGBA")
                    for j in range(5):
                        lx = px - 90 * z + j * 45 * z
                        d.line((lx, py + 10, lx, py + 10 + 70 * z * (1 - u / 0.5)), fill=(255, 255, 255, int(200 * (1 - u / 0.5))), width=6)
        for o in over:
            if o[0] == "beam":
                d = ImageDraw.Draw(fr, "RGBA"); d.polygon(o[1], fill=(120, 255, 150, 60))
            else:
                im, px, py = o
                fr.paste(im, (int(px), int(py)), im)
        # teks efek suara komik
        for k, (at, w, c, who) in enumerate(self.comics):
            u = t - at
            if 0 <= u <= 1.1:
                if who in heads: cxw, cyw = heads[who]; cxw += 230 * (1 if cxw < W * 0.7 else -1); cyw -= 30
                else: cxw, cyw = (W * (0.72 + 0.08 * (k % 3)), H * (0.2 + 0.06 * (k % 2)))
                M.draw_comic(fr, w, c, u, min(max(cxw, 260), W - 260), min(max(cyw, 140), H - 420), rot=-8 if k % 2 else 7)
        # label nama saat robot pertama kali bicara
        for l in self.lines:
            if self.ui and l["lid"] in FIRST:
                M.lower_third(fr, E.SPK[l["sp"]], t - l["start"] + 0.1)
        if al and al["o"].get("petunjuk"):
            pt = MS.petunjuk(); u_ = ease_back((t - al["start"]) / 0.5)
            pt = scaled(pt, 0.85 * max(0.05, u_)); fr.paste(pt, (60, 50), pt)
        # kartu pesan dan logo penutup
        if al and al["o"].get("card"):
            key = ("card", al["lid"])
            if key not in _P:
                tx = E.text_img(al["o"]["card"], 62, fill=(255, 240, 120), maxw=1300)
                pc = E.panel(tx.width + 120, tx.height + 70, col=(30, 20, 70), border=(255, 210, 90)); pc.paste(tx, (60, 30), tx); _P[key] = pc
            pc = _P[key]; u = ease_back((t - al["start"]) / 0.5)
            fr.paste(pc, ((W - pc.width) // 2, int(50 - (1 - u) * 400)), pc)
        lg_line = next((l for l in self.lines if l["o"].get("logo")), None)
        if lg_line and t >= lg_line["start"]:
            u = ease_back((t - lg_line["start"]) / 0.6); lg = scaled(M.logo_shine(t, lg_line["start"] + 0.8), max(0.05, u))
            fr.paste(lg, ((W - lg.width) // 2, int(180 - lg.height / 2)), lg)
            if t > lg_line["start"] + 0.5:
                sl = _P.get("slogan") or _P.setdefault("slogan", E.text_img("Belajar, Bermain, dan Bertualang Bersama Robot Cilik!", 56, fill=(255, 255, 255)))
                fr.paste(sl, ((W - sl.width) // 2, 300), sl)
        # subtitle karaoke
        if al and self.ui:
            sh = E.bottom_shade(); fr.paste(sh, (0, H - sh.height), sh)
            st = M.karaoke(al, t)
            fr.paste(st, ((W - st.width) // 2, H - st.height - 26), st)
        # judul adegan di awal
        if t < 2.6 and self.ui:
            key = ("title", self.sc["id"])
            if key not in _P:
                tt = E.text_img(self.sc["title"], 58, fill=(255, 255, 255), stroke=6)
                p = E.panel(tt.width + 80, tt.height + 40, col=(20, 20, 60), border=(120, 220, 255)); p.paste(tt, (40, 18), tt)
                _P[key] = p
            p = _P[key]; a = ease(t / 0.4) * (1 - ease((t - 2.1) / 0.5))
            fr.paste(with_alpha(p, a), (60, 50 - int((1 - a) * 30)), with_alpha(p, a))
        if self._flash: fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 255, 255)), self._flash)
        return M.iris(fr, t, self.dur, col_seed=int(self.sc["id"][-1])) if self.ui else fr


# ------------------------------------------------------------------ audio
def scene_audio(sc, lines, dur, path, scene=None):
    n = int(dur * A.SR); voice = np.zeros(n); sfx = np.zeros(n); duck = np.zeros(n)
    if sc.get("intro_sfx"): A.add(sfx, A.SFX[sc["intro_sfx"]], 0.3)
    if sc.get("ambient"): A.add(sfx, A.ambient(sc["ambient"], dur), 0)
    if scene is not None and scene.bsim:
        last = -1; rnd_ = random.Random(5)
        for tt in scene.bsim.spawn_times():
            if tt - last < 0.07: continue
            A.add(sfx, (0.25 + 0.15 * rnd_.random()) * A.tone(rnd_.uniform(700, 1300), 0.09, 30, (1, .4)), tt); last = tt
    A.add(sfx, 0.7 * A.SFX["whoosh"], 0.0); A.add(sfx, 0.7 * A.SFX["whoosh"], dur - 0.75)
    for l in lines:
        with wave.open(os.path.join(WORK, "voice", l["lid"] + ".wav")) as w:
            a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768
        A.add(voice, a, l["start"]); i0 = int(l["start"] * A.SR); duck[i0:i0 + len(a)] = 1
        fx = l["o"].get("sfx")
        if fx: A.add(sfx, A.SFX[fx], l["start"] - 0.15 + (l["dur"] - 1.2 if fx == "whoosh_late" else 0))
        if "flicker" in l["o"].get("fx", []):
            for k in range(4): A.add(sfx, 0.6 * A.SFX["flicker"], l["start"] + 0.8 + k * 1.6)
    mus = A.music(sc.get("music", "happy"), dur)
    k = int(0.3 * A.SR); c = np.cumsum(np.concatenate([[0], duck])); idx = np.arange(n)
    dsm = (c[np.clip(idx + k // 2, 0, n)] - c[np.clip(idx - k // 2, 0, n)]) / k
    fade = np.minimum(1, idx / (0.8 * A.SR)) * np.minimum(1, (n - idx) / (1.0 * A.SR))
    mix = voice + mus[:n] * 0.6 * (1 - 0.55 * dsm) * fade + sfx * 0.6
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.95
    raw = path + ".raw.wav"
    with wave.open(raw, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(A.SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "44100", "-ac", "2", path], check=True)


def render(sc):
    s = Scene(sc); os.makedirs(OUT, exist_ok=True)
    wavp = os.path.join(WORK, sc["id"] + ".wav"); scene_audio(sc, s.lines, s.dur, wavp, scene=s)
    out = os.path.join(OUT, sc["id"] + ".mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wavp, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for fi in range(round(s.dur * FPS)):
        p.stdin.write(s.frame(fi / FPS).tobytes())
    p.stdin.close(); p.wait()
    return out, s.dur


def render_chunk(args):
    sc, a, b, out = args
    s = Scene(sc); random.seed(a)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fi in range(a, b): p.stdin.write(s.frame(fi / FPS).tobytes())
    p.stdin.close(); p.wait()
    return out


def render_parallel(sc, procs=4):
    """render satu adegan dibagi ke beberapa core, lalu digabung dengan audionya"""
    s = Scene(sc); os.makedirs(OUT, exist_ok=True); d = os.path.join(WORK, "chunks"); os.makedirs(d, exist_ok=True)
    n = round(s.dur * FPS); step = math.ceil(n / procs)
    jobs = [(sc, i, min(n, i + step), os.path.join(d, f"{sc['id']}_{i:05d}.mp4")) for i in range(0, n, step)]
    with Pool(procs) as pool: parts = pool.map(render_chunk, jobs)
    lst = os.path.join(d, sc["id"] + ".txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    wavp = os.path.join(WORK, sc["id"] + ".wav"); scene_audio(sc, s.lines, s.dur, wavp, scene=s)
    out = os.path.join(OUT, sc["id"] + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wavp, "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    return out, s.dur


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
    sel = sys.argv[2].split(",") if len(sys.argv) > 2 else [s["id"] for s in script.SCENES]
    scenes = [s for s in script.SCENES if s["id"] in sel]
    if mode == "preview":
        d = os.path.join(WORK, "preview"); os.makedirs(d, exist_ok=True)
        for sc in scenes:
            s = Scene(sc)
            for l in s.lines:
                for f in (0.15, 0.6):
                    t = l["start"] + l["dur"] * f
                    s.frame(t).resize((640, 360)).save(os.path.join(d, f"{l['lid']}_{int(f * 100)}.jpg"), quality=85)
            print(sc["id"], "durasi", round(s.dur, 1))
    else:
        outs = []
        for sc in scenes:
            o, dur = render_parallel(sc); outs.append(o); print("selesai", o, round(dur, 1), flush=True)
        if len(outs) > 1:
            lst = os.path.join(WORK, "gabung.txt"); open(lst, "w").write("".join(f"file '{o}'\n" for o in outs))
            g = os.path.join(OUT, "gabungan_" + "_".join(s["id"] for s in scenes) + ".mp4")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", g], check=True)
            print("gabungan", g)
