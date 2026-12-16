import math, os, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "build"); os.makedirs(OUT, exist_ok=True)
VOICE = os.path.join(D, "voice", "id_ID-news_tts-medium.onnx")
W, H, FPS, SR = 1080, 1920, 30, 22050
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
random.seed(7); np.random.seed(7)

# (spoken text, caption with *red* words, scene, pause after, sting)
SEG = [
    ("Kalau namamu dipanggil, jam tiga pagi.", "Kalau namamu dipanggil *jam 3 pagi*…", "clock", 0.35, False),
    ("Jangan jawab.", "*JANGAN JAWAB.*", "clock", 0.8, True),
    ("Orang tua dulu punya pantangan.", "Orang tua dulu punya *pantangan*.", "house", 0.4, False),
    ("Kalau tengah malam, ada yang memanggil namamu dari luar rumah,", "Tengah malam, ada yang *memanggil namamu* dari luar…", "door", 0.25, False),
    ("tapi cuma sekali.", "…tapi cuma *SEKALI*.", "door", 0.6, False),
    ("Jangan pernah dijawab.", "Jangan pernah *dijawab*.", "door", 0.6, False),
    ("Katanya, manusia biasanya memanggil berkali kali.", "Manusia biasanya memanggil *berkali-kali*.", "window", 0.5, False),
    ("Yang memanggil cuma sekali,", "Yang memanggil cuma sekali…", "window", 0.4, False),
    ("bukan manusia.", "*BUKAN MANUSIA.*", "window", 0.9, True),
    ("Dan kalau kamu menjawab, kamu dianggap mengizinkan.", "Kalau kamu menjawab… kamu dianggap *mengizinkan*.", "clock", 0.6, False),
    ("Mengizinkan apa?", "Mengizinkan *apa?*", "door", 0.7, False),
    ("Cerita lengkapnya, di Kisah Kiriman Malam. Follow, biar nggak ketinggalan.", "Cerita lengkapnya di *KISAH KIRIMAN MALAM*\nFollow biar nggak ketinggalan 👇", "title", 2.4, False),
]

# ---------------- scenes ----------------
def gradient(top, bot):
    a = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(top) * (1 - a) + np.array(bot) * a).repeat(W, 1)
    return Image.fromarray(arr.astype(np.uint8), "RGB")

def glow(img, xy, r, color, strength=1.0):
    layer = Image.new("RGB", img.size, (0, 0, 0))
    ImageDraw.Draw(layer).ellipse([xy[0]-r, xy[1]-r, xy[0]+r, xy[1]+r], fill=tuple(int(c*strength) for c in color))
    layer = layer.filter(ImageFilter.GaussianBlur(r * 0.6))
    return Image.fromarray(np.clip(np.asarray(img, np.int16) + np.asarray(layer, np.int16), 0, 255).astype(np.uint8))

def vignette(img, k=1.3):
    y, x = np.ogrid[:H, :W]
    d = np.sqrt(((x - W/2)/(W/2))**2 + ((y - H/2)/(H/2))**2)
    m = np.clip(1 - (d/ k)**2.2, 0.05, 1)[..., None]
    return Image.fromarray((np.asarray(img) * m).astype(np.uint8))

def scene_clock():
    im = gradient((14, 10, 12), (4, 3, 4)); dr = ImageDraw.Draw(im)
    for i in range(0, W, 90):  # old wallpaper stripes
        dr.rectangle([i, 0, i+40, H], fill=(18, 13, 15))
    cx, cy, r = W//2, 700, 300
    im = glow(im, (cx, cy), 420, (120, 10, 10), 0.8); dr = ImageDraw.Draw(im)
    dr.ellipse([cx-r-24, cy-r-24, cx+r+24, cy+r+24], fill=(40, 26, 18))
    dr.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(170, 160, 135))
    f = ImageFont.truetype(SERIF, 64)
    for n in range(1, 13):
        a = math.radians(n*30 - 90); tx, ty = cx + 0.8*r*math.cos(a), cy + 0.8*r*math.sin(a)
        dr.text((tx, ty), str(n), font=f, fill=(35, 25, 20), anchor="mm")
    dr.line([cx, cy, cx, cy-0.72*r], fill=(20, 12, 10), width=16)       # minute -> 12
    dr.line([cx, cy, cx+0.5*r, cy], fill=(20, 12, 10), width=22)         # hour -> 3
    dr.line([cx, cy, cx-0.2*r, cy+0.85*r], fill=(150, 10, 10), width=5)  # second
    dr.ellipse([cx-20, cy-20, cx+20, cy+20], fill=(20, 12, 10))
    dr.text((cx, cy+r+130), "03:00", font=ImageFont.truetype(BOLD, 110), fill=(170, 20, 20), anchor="mm")
    return vignette(im)

def scene_house():
    im = gradient((22, 30, 58), (6, 6, 14)); dr = ImageDraw.Draw(im)
    for _ in range(160):
        x, y = random.randrange(W), random.randrange(900); b = random.randint(60, 180)
        dr.point((x, y), fill=(b, b, b+20))
    im = glow(im, (800, 330), 260, (90, 100, 130), 0.9); dr = ImageDraw.Draw(im)
    dr.ellipse([720, 250, 880, 410], fill=(210, 210, 190))
    # trees + house silhouette
    for tx in (60, 980):
        dr.polygon([(tx-150, 1500), (tx, 700), (tx+150, 1500)], fill=(4, 5, 8))
    dr.polygon([(140, 1100), (540, 760), (940, 1100)], fill=(6, 6, 9))  # roof
    dr.rectangle([220, 1100, 860, 1550], fill=(7, 7, 10))
    im = glow(im, (380, 1290), 90, (150, 90, 30), 0.9); dr = ImageDraw.Draw(im)
    dr.rectangle([320, 1220, 440, 1360], fill=(120, 75, 25))
    dr.line([380, 1220, 380, 1360], fill=(7, 7, 10), width=8); dr.line([320, 1290, 440, 1290], fill=(7, 7, 10), width=8)
    dr.rectangle([600, 1250, 740, 1550], fill=(3, 3, 5))
    dr.rectangle([0, 1550, W, H], fill=(3, 3, 4))
    return vignette(im)

def scene_door():
    im = gradient((10, 8, 7), (3, 2, 2)); dr = ImageDraw.Draw(im)
    x0, x1, y0, y1 = 250, 830, 300, 1560
    dr.rectangle([x0-40, y0-40, x1+40, y1], fill=(28, 18, 12))
    dr.rectangle([x0, y0, x1, y1], fill=(46, 30, 20))
    for yy in range(y0, y1, 22):
        dr.line([x0, yy, x1, yy + random.randint(-3, 3)], fill=(40, 26, 17), width=3)
    for (a, b, c, d) in [(x0+50, y0+60, x1-50, y0+560), (x0+50, y0+650, x1-50, y1-60)]:
        dr.rectangle([a, b, c, d], outline=(30, 19, 13), width=14)
    dr.ellipse([x1-110, 960, x1-70, 1000], fill=(110, 90, 50))
    im = glow(im, (W//2, y1+10), 260, (160, 150, 120), 0.7); dr = ImageDraw.Draw(im)
    dr.rectangle([x0, y1-4, x1, y1+12], fill=(220, 210, 170))  # light under the door
    # two shadows of feet in the light gap
    dr.rectangle([450, y1-4, 500, y1+12], fill=(10, 8, 6)); dr.rectangle([580, y1-4, 630, y1+12], fill=(10, 8, 6))
    dr.rectangle([0, y1+12, W, H], fill=(8, 6, 5))
    return vignette(im)

def scene_window():
    im = gradient((5, 5, 8), (2, 2, 3)); dr = ImageDraw.Draw(im)
    x0, x1, y0, y1 = 190, 890, 380, 1400
    win = gradient((70, 85, 115), (25, 32, 48)).crop((0, 0, x1-x0, y1-y0))
    im.paste(win, (x0, y0)); dr = ImageDraw.Draw(im)
    # silhouette outside
    cx = 560
    dr.ellipse([cx-95, 760, cx+95, 990], fill=(6, 7, 10))
    dr.polygon([(cx-60, 970), (cx+60, 970), (cx+230, 1180), (cx+260, 1400), (cx-260, 1400), (cx-230, 1180)], fill=(6, 7, 10))
    dr.ellipse([cx-50, 850, cx-28, 866], fill=(170, 160, 150)); dr.ellipse([cx+28, 850, cx+50, 866], fill=(170, 160, 150))
    # frame + bars
    dr.rectangle([x0, y0, x1, y1], outline=(20, 14, 10), width=40)
    dr.line([(x0+x1)//2, y0, (x0+x1)//2, y1], fill=(20, 14, 10), width=26)
    dr.line([x0, 860, x1, 860], fill=(20, 14, 10), width=26)
    # curtains
    dr.polygon([(x0-40, y0-60), (x0+170, y0-60), (x0+90, y1+40), (x0-40, y1+40)], fill=(45, 8, 10))
    dr.polygon([(x1+40, y0-60), (x1-150, y0-60), (x1-60, y1+40), (x1+40, y1+40)], fill=(45, 8, 10))
    return vignette(im, 1.25)

def scene_title():
    im = gradient((12, 2, 3), (0, 0, 0))
    im = glow(im, (W//2, 760), 380, (110, 5, 5), 0.8); dr = ImageDraw.Draw(im)
    f1, f2 = ImageFont.truetype(SERIF, 150), ImageFont.truetype(BOLD, 52)
    dr.text((W//2, 640), "KISAH", font=f1, fill=(235, 225, 215), anchor="mm")
    dr.text((W//2, 800), "KIRIMAN", font=f1, fill=(235, 225, 215), anchor="mm")
    dr.text((W//2, 960), "MALAM", font=f1, fill=(190, 20, 20), anchor="mm")
    dr.text((W//2, 1080), "cerita horor kiriman penonton", font=f2, fill=(150, 140, 130), anchor="mm")
    return vignette(im)

SCENES = {"clock": scene_clock, "house": scene_house, "door": scene_door, "window": scene_window, "title": scene_title}

# ---------------- captions ----------------
CF = ImageFont.truetype(BOLD, 82)
def caption_png(text, path, y_center):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    lines = []
    for para in text.split("\n"):
        words, red, cur = [], False, []
        for tok in para.split(" "):
            r0 = tok.startswith("*"); r1 = tok.endswith("*") or tok.endswith("*.") or tok.endswith("*…") or tok.endswith("*?")
            red = red or r0; w = tok.replace("*", ""); words.append((w, red))
            if r1: red = False
        for w, r in words:
            test = " ".join(x for x, _ in cur + [(w, r)])
            if cur and dr.textlength(test, font=CF) > W - 140:
                lines.append(cur); cur = []
            cur.append((w, r))
        lines.append(cur)
    lh = 104; y = y_center - lh * len(lines) / 2
    emoji_font = None
    for ln in lines:
        full = " ".join(w for w, _ in ln); x = (W - dr.textlength(full, font=CF)) / 2
        for i, (w, r) in enumerate(ln):
            t = w + (" " if i < len(ln) - 1 else "")
            t_draw = t.replace("👇", "↓")
            dr.text((x, y), t_draw, font=CF, fill=(225, 30, 30) if r else (255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0))
            x += dr.textlength(t_draw, font=CF)
        y += lh
    # brand tag
    tf = ImageFont.truetype(BOLD, 38)
    dr.text((W//2, 170), "K I S A H   K I R I M A N   M A L A M", font=tf, fill=(200, 190, 180, 200), anchor="mm")
    im.save(path)

# ---------------- audio ----------------
def tts(text, path):
    subprocess.run(["piper", "-m", VOICE, "-f", path, "--length-scale", "1.2", "--sentence-silence", "0.1"],
                   input=text.encode(), check=True, capture_output=True)
    with wave.open(path) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        assert w.getframerate() == SR, w.getframerate()
    return a


# ElevenLabs narration (one file, cut per line using its word timestamps)
EL_WAV = os.path.join(D, "el_audio", "narasi_v1.wav")
EL_CUTS = [0.0, 3.36, 5.78, 8.36, 12.325, 13.70, 15.32, 19.30, 21.125, 22.52, 26.565, 28.98, None]
def el_slices():
    if not os.path.exists(EL_WAV): return None
    with wave.open(EL_WAV) as w:
        assert w.getframerate() == SR
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    out = []
    for i in range(12):
        s0 = int(EL_CUTS[i] * SR); s1 = len(a) if EL_CUTS[i+1] is None else int(EL_CUTS[i+1] * SR)
        seg = a[s0:s1].copy(); f = min(len(seg)//4, int(0.012*SR))
        seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        out.append(seg)
    return out

def boom(n):
    t = np.arange(n) / SR
    return (np.sin(2*np.pi*(45 + 60*np.exp(-t*8))*t) * np.exp(-t*2.2) * 0.9).astype(np.float32)

def knock():
    t = np.arange(int(0.18*SR)) / SR
    k = np.sin(2*np.pi*110*t) * np.exp(-t*35) + np.random.randn(len(t)) * np.exp(-t*80) * 0.4
    return (k * 0.9).astype(np.float32)

def lowpass(x, a):
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc); y[i] = acc
    return y

def main():
    voice, durs, stings = [], [], []
    EL = el_slices()
    for i, (spoken, cap, scene, pause, sting) in enumerate(SEG):
        a = EL[i] if EL else tts(spoken, os.path.join(OUT, f"v{i}.wav"))
        lead = 0.05 if EL else 0.15
        seg = np.concatenate([np.zeros(int(lead*SR), np.float32), a, np.zeros(int(pause*SR), np.float32)])
        # snap to whole frames so audio and video stay in sync
        n = int(round(len(seg) / SR * FPS)) * SR // FPS
        seg = np.pad(seg, (0, max(0, n - len(seg))))[:n]
        if sting: stings.append(sum(len(v) for v in voice))
        voice.append(seg); durs.append(n / SR)
    voice = np.concatenate(voice); N = len(voice); t = np.arange(N) / SR
    # dark ambience: two beating low sines + filtered noise, slow swell
    drone = (np.sin(2*np.pi*55*t) + 0.7*np.sin(2*np.pi*58.3*t) + 0.35*np.sin(2*np.pi*110.7*t)) * 0.06
    noise = lowpass(np.random.randn(N).astype(np.float32), 0.02) * 0.5
    amb = (drone + noise * 0.25) * (0.75 + 0.25*np.sin(2*np.pi*t/9))
    mix = voice * 1.0 + amb.astype(np.float32)
    for s in stings:
        b = boom(int(2.2*SR)); e = min(N, s + len(b)); mix[s:e] += b[:e-s] * 0.8
    # three knocks over the final title card
    end0 = N - int(2.0*SR)
    for k in range(3):
        kk = knock(); s = end0 + int(k*0.42*SR); mix[s:s+len(kk)] += kk[:N-s]
    mix = mix / max(1e-6, np.abs(mix).max()) * 0.92
    with wave.open(os.path.join(OUT, "mix.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())

    # visuals
    bgs = {}
    clips = []
    for i, ((spoken, cap, scene, pause, sting), dur) in enumerate(zip(SEG, durs)):
        if scene not in bgs:
            p = os.path.join(OUT, f"bg_{scene}.png"); SCENES[scene]().save(p); bgs[scene] = p
        cp = os.path.join(OUT, f"cap{i}.png"); caption_png(cap, cp, 1520 if scene != "title" else 1560)
        frames = int(round(dur * FPS)); clip = os.path.join(OUT, f"c{i}.mp4")
        zin = "1.0+0.0009*on" if i % 2 == 0 else "1.08-0.0009*on"
        shake = ",crop=1080:1920:'6*sin(n*1.7)+6':'6*cos(n*2.3)+6'" if sting else ",crop=1080:1920:6:6"
        vf = (f"[0:v]scale=1620:2880,zoompan=z='{zin}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1092x1932:fps={FPS}"
              f"{shake},eq=brightness='0.03*sin(t*23)*sin(t*7)':eval=frame,noise=alls=14:allf=t,format=yuv420p[bg];"
              f"[1:v]format=rgba,fade=t=in:st=0:d=0.18:alpha=1[cp];[bg][cp]overlay=0:0,format=yuv420p[v]")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{frames/FPS:.4f}", "-i", bgs[scene],
                        "-loop", "1", "-t", f"{frames/FPS:.4f}", "-i", cp, "-filter_complex", vf, "-map", "[v]",
                        "-frames:v", str(frames), "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-b:v", "9M", "-maxrate", "12M", "-bufsize", "18M", clip], check=True)
        clips.append(clip)
    lst = os.path.join(OUT, "list.txt")
    open(lst, "w").write("".join(f"file '{c}'\n" for c in clips))
    final = os.path.join(D, "KKM_Shorts_01_Jangan_Jawab_ElevenLabs.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", os.path.join(OUT, "mix.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest",
                    "-movflags", "+faststart", final], check=True)
    print("done", final, f"{sum(durs):.1f}s")

if __name__ == "__main__":
    main()
