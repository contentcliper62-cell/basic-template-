"""YouTube Short 9:16 dengan hook, dari episode yang dibuat per adegan (adegan.py).

Atur di naskah episode:  SHORT = dict(hook=(baris1, baris2), bridge=(baris1, baris2), cta=(baris1, baris2),
                                      segs=[(jenis, id_adegan, dialog_awal, dialog_akhir, mulai_lebih_awal, tambah_akhir), ...])
jenis: "hook" | "bridge" | "main" | "cta". Nomor dialog mulai dari 1.
Jalankan setelah adegan dirender (butuh audio work/<EP>/<id>.wav):
  EP=ep02 python short_adegan.py preview | render
  EP=ep02 SHORT=bangun python short_adegan.py render     # Short lain dari SHORTS di naskah
"""
import os, sys, math, wave, subprocess
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import engine as E
import motion as M
import audiolib as A
import adegan as G
from config import WORK, OUT, script

VW, VH, FPS, SR = 1080, 1920, 24, 44100
NAME = os.environ.get("SHORT", "")  # pilih Short lain dari script.SHORTS, mis. SHORT=bangun
CFG = script.SHORTS[NAME] if NAME else script.SHORT
SDIR = os.path.join(WORK, "short" + ("_" + NAME if NAME else ""))
SC = {s["id"]: s for s in script.SCENES}
_C = {}


def big(key, text, size, fill, stroke_fill, maxw=1000, stroke=10):
    if key not in _C: _C[key] = E.text_img(text, size, fill=fill, stroke=stroke, stroke_fill=stroke_fill, maxw=maxw)
    return _C[key]


def put(fr, im, cx, y): fr.paste(im, (int(cx - im.width / 2), int(y)), im)


def window(seg, scene):
    kind, sid, a, b, ea, eb = seg
    la, lb = scene.lines[a - 1], scene.lines[b - 1]
    t0 = max(0, la["start"] + ea)
    if kind == "bridge": return t0, t0 + eb
    return t0, min(scene.dur, lb["end"] + eb)


def subscribe_btn():
    if "sub" not in _C:
        im = Image.new("RGBA", (620, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, 619, 129), 65, fill=(230, 30, 40), outline=(255, 255, 255), width=6)
        d.polygon([(70, 35), (70, 95), (120, 65)], fill=(255, 255, 255))
        d.text((150, 14), "SUBSCRIBE", font=E.font(80), fill=(255, 255, 255))
        _C["sub"] = im
    return _C["sub"]


def vframe(kind, scene, t, u, seg_dur):
    src = scene.frame(t)
    bg = src.crop((656, 0, 1264, 1080)).resize((108, 192), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3)).resize((VW, VH), Image.BILINEAR)
    fr = Image.blend(Image.new("RGB", (VW, VH), (10, 8, 30)), bg, 0.55)
    main = src.crop((210, 0, 1710, 1080)).resize((1080, 778), Image.LANCZOS); my = 560
    fr.paste(main, (0, my)); d = ImageDraw.Draw(fr)
    d.line((0, my - 3, VW, my - 3), fill=(120, 220, 255), width=6); d.line((0, my + 780, VW, my + 780), fill=(120, 220, 255), width=6)
    lg = _C.get("lg") or _C.setdefault("lg", M.scaled(E.logo_img(), 0.62)); put(fr, lg, VW / 2, 40)
    if kind == "hook":
        s = max(0.05, min(1.15, M.ease_back(u / 0.45))); jx = 6 * math.sin(u * 40) if u > 0.5 else 0
        h1 = big("h1", CFG["hook"][0], 84, (255, 230, 60), (150, 0, 20), maxw=1060)
        h2 = big("h2", CFG["hook"][1], 110, (255, 255, 255), (150, 0, 20), maxw=1060)
        for im, y in ((h1, 190), (h2, 190 + h1.height - 15)):
            im2 = M.scaled(im, s) if s != 1 else im
            put(fr, im2, VW / 2 + jx, y + (im.height - im2.height) / 2)
    elif kind in ("bridge", "cta"):
        k = CFG[kind]; c1 = (255, 255, 255) if kind == "bridge" else (255, 230, 60)
        b1 = big(kind + "1", k[0], 80, c1, (20, 20, 60)); b2 = big(kind + "2", k[1], 84, (120, 240, 255) if kind == "bridge" else (255, 255, 255), (20, 20, 60))
        a1 = M.ease(u / 0.35); a2 = M.ease((u - 0.4) / 0.35)
        put(fr, b1, VW / 2 - (1 - a1) * 700, 200)
        if a2 > 0: put(fr, b2, VW / 2 + (1 - a2) * 700, 200 + b1.height)
    else:
        ep = big("ep", CFG.get("caption", ""), 50, (255, 255, 255), (20, 20, 60), stroke=6)
        put(fr, ep, VW / 2, 250)
    al = scene.line_at(t)
    if al and kind != "bridge":
        st = M.karaoke(al, t, size=64, maxw=960); put(fr, st, VW / 2, 1390)
    if kind == "cta" and u > seg_dur - 2.6:
        sb = subscribe_btn(); s = max(0.05, M.ease_back((u - (seg_dur - 2.6)) / 0.5))
        sb2 = M.scaled(sb, s); put(fr, sb2, VW / 2, 1600 + (sb.height - sb2.height) / 2)
    if u < 0.15 and kind != "hook":  # kilatan transisi antar potongan
        fr = Image.blend(fr, Image.new("RGB", (VW, VH), (255, 255, 255)), 0.5 * (1 - u / 0.15))
    return fr


def read_scene_audio(sid):
    with wave.open(os.path.join(WORK, sid + ".wav")) as w:
        ch = w.getnchannels(); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
    return a.reshape(-1, ch).mean(axis=1)


def job(args):
    k, seg = args
    kind, sid = seg[0], seg[1]
    scene = G.Scene(SC[sid]); scene.ui = False
    t0, t1 = window(seg, scene); n = int(round((t1 - t0) * FPS)); dur = n / FPS
    out = os.path.join(SDIR, f"seg{k:02d}.mp4"); wp = out.replace(".mp4", ".wav")
    if kind == "bridge":
        a = A.music("happy", dur) * 0.6 * 32767; A.add(a, A.SFX["whoosh"] * 0.6 * 32767, 0.0)
    else:
        full = read_scene_audio(sid); i0 = int(t0 * SR); a = full[i0:i0 + int(dur * SR)].copy()
        if len(a) < int(dur * SR): a = np.pad(a, (0, int(dur * SR) - len(a)))
        if k > 0: A.add(a, A.SFX["whoosh"] * 0.35 * 32767, 0.0)
    fl = int(0.05 * SR); r = np.linspace(0, 1, fl); a[:fl] *= r; a[-fl:] *= r[::-1]
    with wave.open(wp, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.clip(a, -32767, 32767).astype(np.int16).tobytes())
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}", "-r", str(FPS), "-i", "-",
                          "-i", wp, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                          "-ar", "44100", "-ac", "2", "-shortest", out], stdin=subprocess.PIPE)
    for fi in range(n):
        p.stdin.write(vframe(kind, scene, t0 + fi / FPS, fi / FPS, dur).tobytes())
    p.stdin.close(); p.wait()
    return out, dur


if __name__ == "__main__":
    os.makedirs(SDIR, exist_ok=True)
    segs = CFG["segs"]
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        tot = 0; ims = []
        for k, seg in enumerate(segs):
            sc = G.Scene(SC[seg[1]]); sc.ui = False; t0, t1 = window(seg, sc); tot += t1 - t0
            ims.append(vframe(seg[0], sc, t0 + (t1 - t0) * 0.6, (t1 - t0) * 0.6, t1 - t0).resize((270, 480)))
        Wd = Image.new("RGB", (270 * len(ims), 480))
        for k, im in enumerate(ims): Wd.paste(im, (k * 270, 0))
        Wd.save(os.path.join(SDIR, "preview.jpg"), quality=85); print("total", round(tot, 1))
    else:
        with Pool(4) as pool: res = pool.map(job, list(enumerate(segs)))
        ins = sum([["-i", o] for o, _ in res], []); fl = "".join(f"[{i}:v][{i}:a]" for i in range(len(res)))
        os.makedirs(OUT, exist_ok=True); out = os.path.join(OUT, "short" + ("_" + NAME if NAME else "") + ".mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", f"{fl}concat=n={len(res)}:v=1:a=1[v][a];[a]loudnorm=I=-14:TP=-1.5[a2]",
                        "-map", "[v]", "-map", "[a2]", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", out], check=True)
        # gambar sampul 9:16 (pilih sebagai thumbnail Short untuk CTR lebih tinggi)
        seg = segs[0]; sc0 = G.Scene(SC[seg[1]]); sc0.ui = False; t0, t1 = window(seg, sc0)
        vframe(seg[0], sc0, t0 + min(1.0, (t1 - t0) * 0.5), 1.0, t1 - t0).save(out.replace(".mp4", "_sampul.jpg"), quality=92)
        print(out, round(sum(d for _, d in res), 1))
