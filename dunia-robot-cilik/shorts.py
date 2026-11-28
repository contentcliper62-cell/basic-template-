"""Vertical 9:16 Short with hook, built from the episode."""
import os, math, wave, subprocess
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter
import render
from render import render_frame, active_line, LID, L
from config import WORK, OUT
from engine import (ROOT, FPS, font, text_img, logo_img, COLORS, NAMES, SPK, ease, ease_out_back, panel, build_timeline)
from engine import _cache

render.SUBS = False
VW, VH = 1080, 1920
SR = 44100
TLS, TOTAL = build_timeline()
TL = {s["scene"]: s for s in TLS}

# (kind, scene, local_start, local_end)
def seg(kind, sid, a, b, ea=-0.3, eb=0.35):
    tl = TL[sid]; return (kind, sid, LID(tl, a)["start"] + ea, LID(tl, b)["end"] + eb)

s01 = TL["s01"]; l001 = LID(s01, "l001"); l002 = LID(s01, "l002")
SEGS = [
    seg("hook", "s07", "l034", "l035", -0.05, 0.5),
    ("bridge", "s01", l002["start"] + 0.9, l002["start"] + 3.4),
    seg("main", "s03", "l009", "l009", -0.3, 0.6),
    seg("main", "s03", "l011", "l011", -0.2, 0.4),
    seg("main", "s05", "l022", "l024", -0.3, 0.3),
    seg("main", "s07", "l037", "l039", -0.3, 0.5),
    seg("main", "s10", "l052", "l053", -0.3, 0.7),
    seg("cta", "s11", "l063", "l063", -0.3, 2.8),
]


def bigtext(key, text, size, fill, stroke_fill, maxw=980, stroke=10):
    if key not in _cache:
        _cache[key] = text_img(text, size, fill=fill, stroke=stroke, stroke_fill=stroke_fill, maxw=maxw)
    return _cache[key]


def vsub(sp, text):
    key = ("vsub", sp, text)
    if key in _cache: return _cache[key]
    body = text_img(text, 66, maxw=960, stroke=8)
    name = SPK.get(sp)
    if name:
        col = COLORS[name]; f = font(44)
        tw = int(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(NAMES[name], font=f))
        tag = Image.new("RGBA", (tw + 50, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(tag)
        d.rounded_rectangle((0, 0, tw + 49, 63), 32, fill=col + (255,), outline=(255, 255, 255), width=4)
        d.text((25, 2), NAMES[name], font=f, fill=(20, 20, 30))
        im = Image.new("RGBA", (max(body.width, tag.width), body.height + 62), (0, 0, 0, 0))
        im.paste(tag, ((im.width - tag.width) // 2, 0), tag); im.paste(body, ((im.width - body.width) // 2, 58), body)
    else:
        im = body
    _cache[key] = im
    return im


def sub_button():
    key = "subbtn"
    if key in _cache: return _cache[key]
    im = Image.new("RGBA", (620, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 619, 129), 65, fill=(230, 30, 40), outline=(255, 255, 255), width=6)
    d.polygon([(70, 35), (70, 95), (120, 65)], fill=(255, 255, 255))
    d.text((150, 14), "SUBSCRIBE", font=font(80), fill=(255, 255, 255))
    _cache[key] = im
    return im


def paste(fr, im, x, y): fr.paste(im, (int(x), int(y)), im)


def vframe(kind, sid, t, gt, k):
    tl = TL[sid]; idx = [s["scene"] for s in TLS].index(sid)
    src = render_frame(sid, tl, t, idx)
    # blurred background
    bgc = src.crop((656, 0, 1264, 1080)).resize((108, 192), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3))
    fr = bgc.resize((VW, VH), Image.BILINEAR)
    fr = Image.blend(Image.new("RGB", (VW, VH), (10, 8, 30)), fr, 0.55)
    # main picture
    main = src.crop((210, 0, 1710, 1080)).resize((1080, 778), Image.LANCZOS)
    my = 560
    fr.paste(main, (0, my))
    d = ImageDraw.Draw(fr)
    d.line((0, my - 3, VW, my - 3), fill=(120, 220, 255), width=6); d.line((0, my + 778 + 2, VW, my + 778 + 2), fill=(120, 220, 255), width=6)
    # top: logo
    lg = logo_img(); sc = 0.62
    lg2 = _cache.get("lg_small") or _cache.setdefault("lg_small", lg.resize((int(lg.width * sc), int(lg.height * sc)), Image.LANCZOS))
    paste(fr, lg2, (VW - lg2.width) / 2, 40)
    if kind == "hook":
        u = ease_out_back(t_rel := (gt / 0.45)); s = max(0.05, min(1.15, u))
        h1 = bigtext("hook1", "ADA MONSTER RAKSASA", 82, (255, 230, 60), (150, 0, 20), maxw=1060)
        h2 = bigtext("hook2", "DI DALAM GUA?!", 120, (255, 255, 255), (150, 0, 20))
        jx = 6 * math.sin(gt * 40) if gt > 0.5 else 0
        for im, y in ((h1, 195), (h2, 195 + h1.height - 15)):
            im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR) if s != 1 else im
            paste(fr, im2, (VW - im2.width) / 2 + jx, y + (im.height - im2.height) / 2)
    elif kind == "bridge":
        b1 = bigtext("br1", "Kok bisa ada monster?", 84, (255, 255, 255), (20, 20, 60))
        b2 = bigtext("br2", "Yuk, lihat dari awal!", 96, (120, 240, 255), (20, 20, 60))
        u = ease((gt) / 0.35); paste(fr, b1, (VW - b1.width) / 2 - (1 - u) * 600, 215)
        u2 = ease((gt - 0.4) / 0.35)
        if u2 > 0: paste(fr, b2, (VW - b2.width) / 2 + (1 - u2) * 600, 320)
    elif kind == "cta":
        c1 = bigtext("cta1", "Siapa robot kecil itu?", 80, (255, 230, 60), (60, 20, 0))
        c2 = bigtext("cta2", "Tonton episode lengkapnya!", 76, (255, 255, 255), (20, 20, 60))
        paste(fr, c1, (VW - c1.width) / 2, 215); paste(fr, c2, (VW - c2.width) / 2, 320)
    else:
        ep = bigtext("epcap", "Episode 1: Kristal Energi yang Hilang", 52, (255, 255, 255), (20, 20, 60), stroke=6)
        paste(fr, ep, (VW - ep.width) / 2, 250)
    # bottom: subtitles
    al = active_line(tl, t)
    if al and kind != "bridge":
        st = vsub(al["sp"], al["text"]); paste(fr, st, (VW - st.width) / 2, 1395)
    if kind == "cta":
        lt = LID(tl, "l063")
        if t > lt["end"] + 0.2:
            sb = sub_button(); u = ease_out_back((t - lt["end"] - 0.2) / 0.5); s = max(0.05, u)
            sb2 = sb.resize((int(sb.width * s), int(sb.height * s)), Image.BILINEAR)
            paste(fr, sb2, (VW - sb2.width) / 2, 1560 + (sb.height - sb2.height) / 2)
            bye = bigtext("bye2", "Dunia Robot Cilik", 64, (255, 255, 255), (20, 20, 60), stroke=7)
            paste(fr, bye, (VW - bye.width) / 2, 1720)
    return fr


def read_mix():
    with wave.open(os.path.join(WORK, "mix.wav")) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2).astype(np.float32)
    return a


def job(args):
    k, (kind, sid, a, b) = args
    n = int(round((b - a) * FPS)); dur = n / FPS
    out = os.path.join(WORK, "short", f"seg{k:02d}.mp4")
    # audio
    mix = read_mix(); g0 = TL[sid]["start"] + a
    if kind == "bridge":
        g0 = s01["start"] + l001["end"] + 0.4  # music-only region (title card)
    i0 = int(g0 * SR); seg_a = mix[i0:i0 + int(dur * SR)].copy()
    if len(seg_a) < int(dur * SR): seg_a = np.pad(seg_a, ((0, int(dur * SR) - len(seg_a)), (0, 0)))
    if kind == "bridge":
        t = np.arange(int(0.6 * SR)) / SR; f = 1400 * (200 / 1400) ** (t / 0.6)
        sw = 0.25 * 32767 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3)
        seg_a[:len(sw)] += sw[:, None]
    fl = int(0.06 * SR); ramp = np.linspace(0, 1, fl)[:, None]
    seg_a[:fl] *= ramp; seg_a[-fl:] *= ramp[::-1]
    wp = out.replace(".mp4", ".wav")
    with wave.open(wp, "w") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(np.clip(seg_a, -32767, 32767).astype(np.int16).tobytes())
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}", "-r", str(FPS), "-i", "-",
                          "-i", wp, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                          "-shortest", out], stdin=subprocess.PIPE)
    for fi in range(n):
        t = a + fi / FPS
        p.stdin.write(vframe(kind, sid, t, fi / FPS, k).tobytes())
    p.stdin.close(); p.wait()
    return out, dur


if __name__ == "__main__":
    import sys
    os.makedirs(os.path.join(WORK, "short"), exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        for k, (kind, sid, a, b) in enumerate(SEGS):
            vframe(kind, sid, a + (b - a) * 0.6, (b - a) * 0.6, k).resize((360, 640)).save(os.path.join(WORK, "short", f"p{k}.jpg"))
        print("durations", [round(b - a, 1) for _, _, a, b in SEGS], round(sum(b - a for _, _, a, b in SEGS), 1))
    else:
        with Pool(4) as pool: res = pool.map(job, list(enumerate(SEGS)))
        print(res)
