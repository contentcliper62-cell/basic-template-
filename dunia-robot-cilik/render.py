"""Render each scene to an mp4 (video only)."""
import sys, math, os, random, subprocess, json
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageChops
from engine import *
from engine import _cache
from config import SCENES, WORK, EPDIR
from collections import OrderedDict
import motion as M

SDEF = {s["id"]: s for s in SCENES}
SUBS = True
DEFAULT = [0.2, 0.4, 0.6, 0.8]
PIPO_POS = [0.13, 0.30, 0.47, 0.64]
FLOOR = 0.965 * H


def L(tl, act):
    for l in tl["lines"]:
        if l["act"] == act: return l
    return None


def LID(tl, lid):
    for l in tl["lines"]:
        if l["lid"] == lid: return l


def active_line(tl, t):
    cur = None
    for l in tl["lines"]:
        if l["start"] - 0.05 <= t <= l["end"] + 0.35: cur = l
    return cur


def env_at(l, t):
    i = int((t - l["start"]) * FPS)
    if 0 <= i < len(l["env"]): return l["env"][i]
    return 0.0


aerial_cache = {}


def aerial(i):
    i = max(1, min(192, i))
    if i not in aerial_cache:
        if len(aerial_cache) > 4: aerial_cache.clear()
        aerial_cache[i] = Image.open(os.path.join(WORK, "aerial", f"{i:04d}.jpg")).convert("RGB")
    return aerial_cache[i]


def kenburns(name, t, dur, idx):
    big = bg_big(name)
    u = t / max(dur, 1)
    z = 1.0 + 0.07 * u
    cw, ch = 2112 / 1.1 / z * 1.0, 1188 / 1.1 / z
    dirx = 1 if idx % 2 == 0 else -1
    cx = 1056 + dirx * (u - 0.5) * 120
    cy = 594 + 10 * math.sin(u * 3)
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return big.resize((W, H), Image.BILINEAR, box=box)


def brightness(sid, tl, t):
    sd = SDEF[sid]; b = 1 - sd.get("dark", 0)
    if sid == "s02":
        l = L(tl, "flicker")
        if l and t >= l["start"] - 0.3:
            if (math.sin(t * 37) + math.sin(t * 23.3) + math.sin(t * 11)) > 0.9: b = 0.45
    if sid == "s03":
        l0 = tl["lines"][0]
        u = (t - l0["start"]) / 1.4
        flick = 0.5 if (u < 0.4 and math.sin(t * 50) > 0) else 1
        b = 1 - 0.72 * ease(u) if u > 0 else 1.0
        b *= flick if u < 0.5 else 1
    if sid == "s10":
        l = L(tl, "lights_on"); m = l["start"] + l["dur"] * 0.55
        b = 0.22 + 0.78 * ease((t - m) / 0.6)
    return b


def flash_amt(sid, tl, t):
    if sid == "s10":
        l = L(tl, "lights_on"); m = l["start"] + l["dur"] * 0.55
        d = t - m
        if 0 <= d < 0.8: return 0.65 * (1 - d / 0.8)
    if sid == "s09":
        l = L(tl, "lamp_on")
        d = t - l["start"]
        if 0 <= d < 0.5: return 0.35 * (1 - d / 0.5)
    return 0


def positions(sid, tl, t):
    if sid in ("s08", "s10"): return PIPO_POS, 0.83
    if sid == "s09": return [0.10, 0.25, 0.40, 0.55], 0.70
    if sid == "s11": return [0.14, 0.31, 0.48, 0.65], 0.84
    if sid == "s07":
        l = L(tl, "pipo_in")
        u = ease((t - l["start"]) / 0.9)
        return [a + (b - a) * u for a, b in zip(DEFAULT, PIPO_POS)], 0.83
    return DEFAULT, None


def paste(fr, im, x, y):
    fr.paste(im, (int(x), int(y)), im)


_ROT = OrderedDict()


def sprite_rot(name, h, bright, ang, sq):
    key = (name, int(h / 6) * 6, round(bright, 1), round(ang), round(sq, 2))
    if key in _ROT:
        _ROT.move_to_end(key); return _ROT[key]
    sp = sprite(name, key[1], bright)
    if key[4]:
        sp = sp.resize((max(4, int(sp.width * (1 - key[4] * 0.6))), max(4, int(sp.height * (1 + key[4])))), Image.BILINEAR)
    if key[3]:
        sp = sp.rotate(key[3], resample=Image.BICUBIC, expand=True)
    _ROT[key] = sp
    if len(_ROT) > 220: _ROT.popitem(last=False)
    return sp


def first_lines():
    seen = {}; k = 0
    for sc in SCENES:
        for sp, text, o in sc["lines"]:
            k += 1; n = SPK.get(sp)
            if n and n not in seen: seen[n] = f"l{k:03d}"
    return set(seen.values())


FIRST = first_lines()
SFX_OFF = {"splash": 0.75, "bonk": -0.05, "ding": -0.1, "alarm": -0.2, "powerdown": 0.2}
_COMICS = {}


def comics(sid, tl):
    if sid not in _COMICS:
        ev = []
        for l in tl["lines"]:
            fx = l["opts"].get("sfx")
            if not fx or fx not in M.COMIC: continue
            at = l["start"] + (l["dur"] * 0.45 if fx == "powerup" else SFX_OFF.get(fx, -0.15))
            for w, off, c in M.COMIC[fx]: ev.append((at + off, w, c, SPK.get(l["sp"])))
        _COMICS[sid] = ev
    return _COMICS[sid]


def draw_char(fr, name, cx, feet, h, bright=1.0, halo_a=0.0, alpha_scale=1.0, ang=0.0, sq=0.0):
    if alpha_scale <= 0.02 or h < 8: return
    if halo_a > 0.05:
        hl = halo(name, h)
        q = round(halo_a * 4) / 4
        if q > 0:
            key = ("halo_a", name, int(round(h / 4) * 4), q)
            if key not in _cache:
                r, g, b, a = hl.split(); a = a.point(lambda v: int(v * q)); _cache[key] = Image.merge("RGBA", (r, g, b, a))
            hq = _cache[key]
            paste(fr, hq, cx - hq.width / 2, feet - h - 60)
    sp = sprite_rot(name, h, bright, ang, sq) if (abs(ang) >= 0.5 or sq >= 0.005) else sprite(name, h, bright)
    paste(fr, sp, cx - sp.width / 2, feet - sp.height + (sp.height - h * (1 + sq)) * 0.5)


def particles(fr, seed, n, t, region, col, kind="twinkle", speed=0.0):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = region
    for i in range(n):
        px = rnd.uniform(x0, x1); py = rnd.uniform(y0, y1); ph = rnd.uniform(0, 6.28); sp = rnd.uniform(0.6, 1.6)
        if kind == "drift":
            px = x0 + ((px - x0 + t * speed * sp * 60) % (x1 - x0))
            py += 8 * math.sin(t * 2 * sp + ph)
        tw = 0.5 + 0.5 * math.sin(t * 4 * sp + ph)
        r = 3 if tw < 0.35 else (5 if tw < 0.75 else 7)
        d = glow_dot(r, col)
        paste(fr, d, px - d.width / 2, py - d.height / 2)


def render_frame(sid, tl, t, idx):
    sd = SDEF[sid]; dur = tl["dur"]
    # ---------- background
    if sid == "s01" and t < 8.0:
        fr = aerial(int(t * FPS) + 1).copy()
        if t > 7.4:
            fr = Image.blend(fr, kenburns(sd["bg"], 0, dur, idx), (t - 7.4) / 0.6)
    elif sid == "s01":
        fr = kenburns(sd["bg"], t - 8, dur - 8, idx)
    else:
        fr = kenburns(sd["bg"], t, dur, idx)
    b = brightness(sid, tl, t)
    if b < 0.99:
        fr = Image.blend(Image.new("RGB", (W, H)), fr, b)
    act_line = active_line(tl, t)
    shake = 0

    # ---------- background-layer fx
    if sid == "s04":
        particles(fr, 4, 45, t, (300, 860, 1620, 1060), (120, 235, 255))
    if sid in ("s05", "s06"):
        particles(fr, 5, 28, t, (0, 880, W, 1050), (120, 235, 255), "drift", 1.5)
    if sid == "s10":
        l = L(tl, "lights_on")
        if t > l["start"] + l["dur"] * 0.55:
            for k in range(3):
                per = 2.2; ph = (t + k * 0.73) % per; cyc = int((t + k * 0.73) / per)
                rnd = random.Random(cyc * 7 + k)
                cx, cy = rnd.uniform(250, 1670), rnd.uniform(120, 420)
                col = rnd.choice([(255, 120, 200), (120, 220, 255), (255, 220, 90), (150, 255, 150)])
                if ph < 1.4:
                    rad = 40 + 200 * ease(ph / 1.0)
                    for j in range(14):
                        a = j / 14 * 6.283
                        d = glow_dot(5 if ph < 0.9 else 3, col)
                        paste(fr, d, cx + rad * math.cos(a) - d.width / 2, cy + rad * math.sin(a) + ph * 30 - d.height / 2)

    # shadow monster (s07)
    if sid == "s07":
        ls = L(tl, "shadow"); lsh = L(tl, "shadow_shrink"); lp = L(tl, "pipo_in")
        if t >= ls["start"]:
            a = 0.92 * ease((t - ls["start"]) / 0.6)
            hh = 0.74 * H
            if t >= lsh["start"]:
                u = ease((t - lsh["start"]) / lsh["dur"]); hh = (0.74 - 0.42 * u) * H; a = 0.92 - 0.45 * u
            if t >= lp["start"]:
                a *= 1 - ease((t - lp["start"]) / 0.6)
            wl = wall_light()
            la = min(1, (t - ls["start"]) / 0.4)
            if la < 1:
                wl2 = wl.copy(); wl2.putalpha(wl.split()[3].point(lambda v: int(v * la)))
            else:
                wl2 = wl
            paste(fr, wl2, W * 0.5 - wl.width / 2, 0.42 * H - wl.height / 2)
            if a > 0.02:
                key = ("shadowsil",)
                if key not in _cache:
                    p = char_img("pipo_shy"); sil = Image.new("RGBA", p.size, (5, 5, 15, 0))
                    sil.putalpha(p.split()[3].filter(ImageFilter.GaussianBlur(6))); _cache[key] = sil
                sil = _cache[key]
                hh = int(hh); ww = int(sil.width * hh / sil.height)
                s2 = sil.resize((ww, hh), Image.BILINEAR)
                al = s2.split()[3].point(lambda v: int(v * a)); s2.putalpha(al)
                wob = 10 * math.sin(t * 3)
                paste(fr, s2, W * 0.5 - ww / 2 + wob, 0.80 * H - hh)

    # ---------- characters
    pos, pipo_x = positions(sid, tl, t)
    CH = 0.40 * H if sid == "s11" else 0.50 * H
    dark = 1 - b
    halo_a = 0.0
    if sid == "s03": halo_a = 0.75 * ease((t - tl["lines"][0]["start"]) / 1.4)
    if sid == "s06":
        l = L(tl, "glow"); halo_a = 0.8 * ease((t - l["start"]) / 1.0) if l else 0
    if sid in ("s07", "s08"): halo_a = 0.8
    if sid == "s10":
        l = L(tl, "lights_on"); halo_a = 0.7 * (1 - ease((t - l["start"] - l["dur"] * 0.55) / 0.8))
    cbright = max(0.45, 1 - dark * 0.6)

    lin = L(tl, "intro") if sid == "s01" else None
    enter = tl["lines"][0]["act"] == "enter"
    draws = []
    for k, name in enumerate(ORDER):
        x = pos[k] * W; y = 0.0; h = CH; vis = 1.0; jx = 0
        y += 5 * math.sin(2 * math.pi * 0.6 * t + k * 1.7)
        if sid == "s01":
            if t < lin["start"] + 0.25 + k * 0.7: continue
            u = (t - lin["start"] - 0.25 - k * 0.7) / 0.5
            h = CH * max(0.05, ease_out_back(u))
        if enter:
            u = (t - 0.15 - 0.18 * k) / 1.1
            if u < 1:
                x -= (1 - ease(u)) * 0.75 * W
                y -= abs(math.sin(t * 9)) * 25
        ang = 1.6 * math.sin(2 * math.pi * 0.35 * t + k * 1.9); sq = 0.0
        spk_now = SPK.get(act_line["sp"]) if act_line else None
        if spk_now and spk_now != name:
            tx_ = (pos[ORDER.index(spk_now)] if spk_now in ORDER else (pipo_x or 0.5)) * W
            ang += -3.5 * math.copysign(1, tx_ - x)
        if act_line and SPK.get(act_line["sp"]) == name:
            e = env_at(act_line, t); y -= 22 * e; h *= 1 + 0.02 * e; sq = 0.05 * e; ang += 2.5 * math.sin(t * 9) * e
        # specific acts
        if name == "tiko" and sid == "s05":
            ls = L(tl, "splash"); lw = LID(tl, "l024")
            u = t - ls["start"]
            if t >= lw["start"]:
                y += 900 * (1 - ease_out_back((t - lw["start"]) / 0.6))
            elif u >= 0:
                if u < 0.45: y -= 170 * math.sin(u / 0.45 * math.pi / 2); x += 200 * u / 0.45
                else: y += -170 + (u - 0.45) / 0.6 * 1100; x += 200
        if name == "tiko" and sid == "s07":
            l = L(tl, "shadow_scared")
            if l["start"] <= t <= l["end"] + 0.3:
                jx = 7 * math.sin(t * 70); y -= abs(math.sin(t * 12)) * 30
        if name == "bimo" and sid == "s06":
            lr = L(tl, "rush"); lb = L(tl, "bonk"); lz = LID(tl, "l031")
            go = ease((t - (lr["start"] + lr["dur"] * 0.45)) / 0.9)
            back = ease((t - lz["start"]) / 1.0)
            g = go * (1 - back)
            tx, th = 0.47 * W, 0.62
            x = x + (tx - x) * g; h = h * (1 - (1 - th) * g); y -= 0.17 * H * g
            if g > 0.05 and g < 0.95: y -= abs(math.sin(t * 10)) * 20
        if sid == "s09":
            lb = L(tl, "build"); ln = LID(tl, "l050")
            if lb["start"] <= t <= ln["end"] + 0.3:
                y -= max(0, math.sin(2 * math.pi * 2 * t + k * math.pi / 2)) * 30
        if act_line and act_line["act"] == "cheer" or (sid == "s11" and act_line and act_line["act"] in ("cheer", "outro")):
            y -= abs(math.sin(2 * math.pi * 1.5 * t + k)) * 40
        draws.append((h, name, x + jx, FLOOR + y, h, ang, sq))
    # pipo
    if pipo_x is not None:
        show = True; ph = 0.27 * H * (0.8 if sid == "s11" else 1); px = pipo_x * W; py = 0.0; mood = "pipo"
        py += 4 * math.sin(t * 4.2)
        if sid == "s07":
            lp = L(tl, "pipo_in")
            if t < lp["start"] + 0.2: show = False
            else: ph *= max(0.05, ease_out_back((t - lp["start"] - 0.2) / 0.5))
            mood = "pipo_shy"
        if sid == "s08" and t < LID(tl, "l043")["start"]: mood = "pipo_shy"
        if act_line and act_line["sp"] == "P":
            e = env_at(act_line, t); py -= 18 * e; ph *= 1 + 0.04 * e
        if sid == "s09" and t >= L(tl, "lamp_on")["start"]:
            py -= abs(math.sin(t * 9)) * 35
        if act_line and act_line["act"] in ("cheer", "outro"):
            py -= abs(math.sin(2 * math.pi * 1.5 * t + 3)) * 35
        pang = 2.5 * math.sin(t * 2.2)
        if act_line and act_line["sp"] == "P": pang += 3 * math.sin(t * 9) * env_at(act_line, t)
        if show: draws.append((ph, mood, px, FLOOR + py, ph, pang, 0.0))
    # far-away bimo drawn first
    draws.sort(key=lambda d: d[0])
    for _, name, x, feet, h, ang, sq in draws:
        ha = halo_a if name in ORDER else (0.6 if sid in ("s07", "s08") else 0)
        draw_char(fr, name, x, feet, h, cbright, ha, ang=ang, sq=sq)
    heads = {name.replace("_shy", ""): (x, feet - h) for _, name, x, feet, h, *_ in draws}

    # crystal held by pipo
    if pipo_x is not None and (sid == "s08" or (sid == "s07" and t > L(tl, "pipo_in")["start"] + 0.6)):
        cr = make_crystal(130)
        paste(fr, cr, pipo_x * W + 95 - cr.width / 2, FLOOR - 0.12 * H - cr.height / 2 + 8 * math.sin(t * 3))
    # solar lamp
    if sid == "s09":
        lb = L(tl, "build"); lo = L(tl, "lamp_on")
        a = ease((t - lb["start"]) / (LID(tl, "l050")["end"] - lb["start"]))
        if a > 0.02:
            lamp = make_lamp(t >= lo["start"])
            if a < 0.99:
                lamp = lamp.copy(); lamp.putalpha(lamp.split()[3].point(lambda v: int(v * a)))
            paste(fr, lamp, 0.875 * W - lamp.width / 2, FLOOR - lamp.height)
            if lb["start"] <= t <= LID(tl, "l050")["end"]:
                particles(fr, int(t * 6), 10, t, (0.875 * W - 150, FLOOR - 420, 0.875 * W + 150, FLOOR - 50), (255, 240, 150))
    # bonk stars
    if sid == "s06":
        lb = L(tl, "bonk"); u = t - lb["start"]
        if 0 <= u < 0.45: shake = 14
        if 0 <= u < 2.6:
            for j in range(4):
                a = t * 5 + j * 1.57
                d = glow_dot(7, (255, 230, 80))
                paste(fr, d, 0.47 * W + 110 * math.cos(a) - d.width / 2, FLOOR - 0.17 * H - 0.31 * H * 1.0 - 20 + 30 * math.sin(a) - d.height / 2)
    # splash droplets
    if sid == "s05":
        ls = L(tl, "splash"); u = t - ls["start"] - 0.75
        if 0 <= u < 1.6:
            rnd = random.Random(3)
            for j in range(40):
                vx = rnd.uniform(-420, 420); vy = rnd.uniform(-900, -400)
                px = pos[2] * W + 200 + vx * u; py = FLOOR - 60 + vy * u + 1300 * u * u
                d = glow_dot(5, (130, 200, 255)); paste(fr, d, px, py)
        lw = LID(tl, "l024"); lz = LID(tl, "l025")
        if lw["start"] + 0.5 <= t <= lz["end"]:
            rnd = random.Random(9)
            for j in range(6):
                ph = rnd.uniform(0, 1); px = pos[2] * W + rnd.uniform(-130, 130)
                yy = ((t * 0.9 + ph) % 1) * 300
                d = glow_dot(4, (130, 200, 255)); paste(fr, d, px, FLOOR - 0.45 * H + yy)
    # crystal-room / cave radial light from crystal (s08)
    # ---------- UI overlays
    if act_line and act_line["act"] == "alarm":
        a = 0.16 * (0.5 + 0.5 * math.sin(2 * math.pi * 1.6 * t))
        fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 0, 0)), a)
        ap = alert_panel(); u = ease((t - act_line["start"]) / 0.4)
        paste(fr, ap, (W - ap.width) / 2, -ap.width * 0 + 40 * u - (1 - u) * 220)
    if act_line and act_line["act"] in ("fact", "fact_solar"):
        fc = fact_card("battery" if act_line["act"] == "fact" else "solar")
        u = ease((t - act_line["start"] - 0.3) / 0.45)
        paste(fr, fc, (W - fc.width) / 2 if act_line["act"] == "fact_solar" else W - fc.width - 50, 40 - (1 - u) * 400)
    if act_line and act_line["act"] in ("detector", "detector_fast"):
        hud = detector_hud(); paste(fr, hud, 40, 40)
        d = ImageDraw.Draw(fr)
        rate = 3.0 if act_line["act"] == "detector_fast" else 1.1
        cx, cy = 100, 100
        ph = (t * rate) % 1
        d.ellipse((cx - 28, cy - 28, cx + 28, cy + 28), fill=(90, 255, 200))
        r = 28 + 40 * ph
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(90, 255, 200), width=max(1, int(6 * (1 - ph))))
    # title card (s01)
    if sid == "s01":
        l1 = tl["lines"][0]; ts = l1["end"] + 0.35; te = lin["start"] - 0.1
        if ts <= t <= te + 0.4:
            u = ease_out_back((t - ts) / 0.6); fade = 1 - ease((t - te) / 0.4)
            lg = logo_img(); sc = max(0.05, u)
            lg2 = lg.resize((int(lg.width * sc), int(lg.height * sc)), Image.BILINEAR)
            ep = _cache.get("ep") or _cache.setdefault("ep", text_img("Episode 1: Kristal Energi yang Hilang", 70, fill=(255, 255, 255)))
            if fade < 1:
                lg2 = lg2.copy(); lg2.putalpha(lg2.split()[3].point(lambda v: int(v * fade)))
            paste(fr, lg2, (W - lg2.width) / 2, 330 - lg2.height / 2)
            if t > ts + 0.6 and fade > 0.5:
                paste(fr, ep, (W - ep.width) / 2, 470)
        if lin and t >= lin["start"]:
            for k, name in enumerate(ORDER):
                if t >= lin["start"] + 0.45 + k * 0.7:
                    lab = _cache.get(("lab", name)) or _cache.setdefault(("lab", name), text_img(NAMES[name], 64, fill=COLORS[name]))
                    paste(fr, lab, DEFAULT[k] * W - lab.width / 2, FLOOR - CH - 90)
    # moral cards / outro
    if sid == "s11" and act_line:
        if act_line["opts"].get("card"):
            key = ("card", act_line["lid"])
            if key not in _cache:
                tx = text_img(act_line["opts"]["card"], 66, fill=(255, 240, 120), maxw=1300)
                p = panel(tx.width + 120, tx.height + 70, col=(30, 20, 70), border=(255, 210, 90))
                p.paste(tx, (60, 30), tx); _cache[key] = p
            p = _cache[key]; u = ease_out_back((t - act_line["start"]) / 0.5)
            paste(fr, p, (W - p.width) / 2, 60 + (1 - u) * -400)
        if act_line["act"] == "outro" or (t > L(tl, "outro")["start"]):
            pass
    if sid == "s11":
        lo = L(tl, "outro")
        if t >= lo["start"]:
            u = ease_out_back((t - lo["start"]) / 0.6)
            lg = logo_img(); sc = max(0.05, u)
            lg2 = lg.resize((int(lg.width * sc), int(lg.height * sc)), Image.BILINEAR)
            paste(fr, lg2, (W - lg2.width) / 2, 190 - lg2.height / 2)
            sl = _cache.get("slogan") or _cache.setdefault("slogan", text_img("Belajar, Bermain, dan Bertualang Bersama Robot Cilik!", 58, fill=(255, 255, 255)))
            if t > lo["start"] + 0.5: paste(fr, sl, (W - sl.width) / 2, 310)
            if t > lo["end"] + 0.5:
                bye = _cache.get("bye") or _cache.setdefault("bye", text_img("Sampai jumpa di episode berikutnya!", 64, fill=(255, 220, 90)))
                paste(fr, bye, (W - bye.width) / 2, H - bye.height - 50)

    # ---------- garis kecepatan
    if sid == "s06":
        lb = L(tl, "bonk"); u = t - lb["start"]
        if 0 <= u < 0.45: M.speed_radial(fr, 0.47 * W, FLOOR - 0.17 * H - 0.31 * H + 40, u / 0.45, col=(255, 230, 120))
        lr = L(tl, "rush"); g0 = lr["start"] + lr["dur"] * 0.45
        if g0 < t < g0 + 0.9 and "bimo" in heads:
            hx, hy = heads["bimo"]; M.speed_streaks(fr, hx, hy + 60, hy + 300, t)
    if sid == "s05":
        ls = L(tl, "splash"); u = t - ls["start"] - 0.75
        if 0 <= u < 0.45: M.speed_radial(fr, pos[2] * W + 200, FLOOR - 120, u / 0.45, col=(160, 220, 255))
    if sid == "s07":
        lp = L(tl, "pipo_in"); u = t - lp["start"] - 0.2
        if 0 <= u < 0.5 and pipo_x: M.speed_radial(fr, pipo_x * W, FLOOR - 0.14 * H, u / 0.5, col=(255, 220, 120))
    if sid == "s10":
        l = L(tl, "lights_on"); u = t - (l["start"] + l["dur"] * 0.55)
        if 0 <= u < 0.6: M.speed_radial(fr, W / 2, 0.35 * H, u / 0.6, n=34, col=(255, 250, 200))
    # ---------- teks efek suara komik
    for k2, (at, w, c, who) in enumerate(comics(sid, tl)):
        u = t - at
        if 0 <= u <= 1.1:
            if who in heads: cxw, cyw = heads[who]; cxw += 230 * (1 if cxw < W * 0.7 else -1); cyw -= 30
            else: cxw, cyw = W * (0.72 + 0.08 * (k2 % 3)), H * (0.2 + 0.06 * (k2 % 2))
            M.draw_comic(fr, w, c, u, min(max(cxw, 260), W - 260), min(max(cyw, 140), H - 420), rot=-8 if k2 % 2 else 7)
    # ---------- label nama & subtitle karaoke
    if SUBS:
        for l in tl["lines"]:
            if l["lid"] in FIRST and SPK.get(l["sp"]):
                M.lower_third(fr, SPK[l["sp"]], t - l["start"] + 0.1)
    if SUBS and act_line and not (sid == "s11" and act_line["act"] == "outro"):
        sh = bottom_shade(); paste(fr, sh, 0, H - sh.height)
        st = M.karaoke(act_line, t)
        paste(fr, st, (W - st.width) / 2, H - st.height - 26)

    fa = flash_amt(sid, tl, t)
    if fa > 0: fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 255, 240)), fa)
    if shake:
        fr = ImageChops.offset(fr, int(random.uniform(-shake, shake)), int(random.uniform(-shake, shake)))
    # transisi iris
    return M.iris(fr, t, dur, col_seed=idx)


def render_scene(args):
    i, tl, out, only = args
    sid = tl["scene"]
    n = round(tl["dur"] * FPS)
    frames = range(n) if only is None else only
    if only is not None:
        for fi in frames:
            render_frame(sid, tl, fi / FPS, i).save(out.replace(".mp4", f"_{fi}.jpg"), quality=88)
        return out
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fi in frames:
        p.stdin.write(render_frame(sid, tl, fi / FPS, i).tobytes())
    p.stdin.close(); p.wait()
    return out


if __name__ == "__main__":
    tls, total = build_timeline()
    json.dump({"scenes": [{k: v for k, v in s.items()} for s in tls], "total": total}, open(os.path.join(WORK, "timeline.json"), "w"))
    os.makedirs(os.path.join(WORK, "scenes"), exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "preview":
        # render a few sample frames per scene
        jobs = []
        for i, tl in enumerate(tls):
            pts = [l["start"] + l["dur"] * 0.5 for l in tl["lines"]]
            jobs.append((i, tl, os.path.join(WORK, "preview", f"{tl['scene']}.mp4"), [int(x * FPS) for x in pts]))
        os.makedirs(os.path.join(WORK, "preview"), exist_ok=True)
        with Pool(4) as pool: pool.map(render_scene, jobs)
    else:
        sel = sys.argv[2].split(",") if len(sys.argv) > 2 else None
        jobs = [(i, tl, os.path.join(WORK, "scenes", f"{tl['scene']}.mp4"), None) for i, tl in enumerate(tls)
                if sel is None or tl["scene"] in sel]
        jobs.sort(key=lambda j: -j[1]["dur"])
        with Pool(4) as pool:
            for o in pool.imap_unordered(render_scene, jobs): print("done", o, flush=True)
    print("total", round(total, 1))
