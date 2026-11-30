"""Mix voices + original synthesized music + sfx into work/mix.wav"""
import json, os, wave, math
import numpy as np
from config import SCENES, WORK, EPDIR

from config import ROOT
SR = 44100
tl = json.load(open(os.path.join(WORK, "timeline.json")))
TOTAL = tl["total"]; N = int(TOTAL * SR) + SR
rng = np.random.default_rng(7)
SDEF = {s["id"]: s for s in SCENES}


def smooth(x, k):
    c = np.cumsum(np.concatenate([np.zeros(1), x]))
    h = k // 2
    i0 = np.clip(np.arange(len(x)) - h, 0, len(x)); i1 = np.clip(np.arange(len(x)) + h, 0, len(x))
    return (c[i1] - c[i0]) / k


def note(m): return 440 * 2 ** ((m - 69) / 12)


def add(buf, x, t):
    i = int(t * SR)
    if i >= len(buf) or i + len(x) <= 0: return
    j = min(len(buf), i + len(x)); buf[max(i, 0):j] += x[max(0, -i):j - i]


def tone(f, dur, decay=6.0, harm=(1, .3, .1), attack=0.005):
    t = np.arange(int(dur * SR)) / SR
    y = sum(a * np.sin(2 * np.pi * f * (k + 1) * t) for k, a in enumerate(harm))
    env = np.exp(-t * decay) * np.minimum(1, t / attack)
    return y * env


def pad(freqs, dur):
    t = np.arange(int(dur * SR)) / SR
    y = sum(np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2.003 * t) for f in freqs) / len(freqs)
    env = np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.4)
    return y * env


CH = {"C": [60, 64, 67], "G": [55, 59, 62], "Am": [57, 60, 64], "F": [53, 57, 60], "Dm": [50, 53, 57], "E": [52, 56, 59], "Em": [52, 55, 59]}


def music(mood):
    buf = np.zeros(N)
    if mood == "happy": bpm, prog = 112, ["C", "G", "Am", "F"]
    elif mood == "mystery": bpm, prog = 78, ["Am", "F", "Dm", "E"]
    else: bpm, prog = 88, ["F", "C", "Am", "G"]
    beat = 60 / bpm; bar = 4 * beat
    nb = int(TOTAL / bar) + 2
    for b in range(nb):
        c = CH[prog[b % 4]]; t0 = b * bar
        add(buf, 0.10 * pad([note(m) for m in c] + [note(c[0] - 12)], bar + 0.4), t0)
        if mood == "happy":
            for k in range(8):
                m = c[k % 3] + 12 + (12 if k in (3, 7) else 0)
                add(buf, 0.07 * tone(note(m), 0.35, 9, (1, .4, .15, .05)), t0 + k * beat / 2)
            for k in range(4):
                add(buf, 0.12 * tone(note(c[0] - 24), 0.4, 7, (1, .5)), t0 + k * beat)
                if k % 2 == 1:
                    hh = rng.standard_normal(int(0.05 * SR)) * np.exp(-np.arange(int(0.05 * SR)) / SR * 80)
                    add(buf, 0.025 * hh, t0 + k * beat)
        elif mood == "mystery":
            for k in (0, 2.5):
                m = c[int(k) % 3] + 24
                add(buf, 0.06 * tone(note(m), 1.6, 2.5, (1, 0, .35, 0, .2)), t0 + k * beat)
            add(buf, 0.10 * tone(note(c[0] - 24), bar, 0.6, (1, .3)), t0)
        else:
            for k in range(4):
                m = c[(k * 2) % 3] + 24
                add(buf, 0.06 * tone(note(m), 1.2, 3, (1, 0, .3, 0, .15)), t0 + k * beat)
    return buf


def sweep(f0, f1, dur, amp=0.5, noise=0.0):
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) + 0.3 * np.sin(2 * ph)
    if noise: y += noise * rng.standard_normal(len(t))
    return amp * y * np.minimum(1, t / 0.02) * np.minimum(1, (dur - t) / 0.1)


def nburst(dur, decay, lp=0.0):
    x = rng.standard_normal(int(dur * SR))
    if lp:
        a = lp; y = np.zeros_like(x)
        for i in range(1, len(x)): y[i] = y[i - 1] + a * (x[i] - y[i - 1])
        x = y / (np.abs(y).max() + 1e-9)
    t = np.arange(len(x)) / SR
    return x * np.exp(-t * decay)


def chime(notes, step=0.09, amp=0.3):
    out = np.zeros(int((len(notes) * step + 1.2) * SR))
    for k, m in enumerate(notes):
        x = tone(note(m), 1.0, 4, (1, 0, .4, 0, .2)); i = int(k * step * SR); out[i:i + len(x)] += amp * x
    return out


def lp_fast(x, a):
    # one-pole lowpass vectorized via scipy-free approach (loop in chunks)
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc); y[i] = acc
    return y


SFX = {}
SFX["flicker"] = np.concatenate([0.25 * np.sign(np.sin(2 * np.pi * 120 * np.arange(int(0.12 * SR)) / SR)) * (k % 2) for k in range(10)])
SFX["powerdown"] = sweep(700, 50, 1.6, 0.45, 0.05)
SFX["alarm"] = np.concatenate([0.22 * tone(f, 0.28, 1, (1, .5, .25), 0.01) for f in [880, 660] * 3])
SFX["gadget"] = np.concatenate([sweep(400, 1600, 0.35, 0.3), 0.6 * chime([84, 88, 91, 96], 0.06, 0.4)])
SFX["beepfast"] = np.zeros(int(2.0 * SR))
for k in range(12):
    tt = 2.0 * (1 - (1 - k / 12) ** 1.6); x = 0.2 * tone(1500, 0.08, 20, (1,)); i = int(tt * SR); SFX["beepfast"][i:i + len(x)] += x[:len(SFX["beepfast"]) - i]
_sp = np.zeros(int(1.0 * SR)); _sp += 0.6 * nburst(1.0, 4, 0.25)
for _ in range(8):
    x = 0.12 * tone(rng.uniform(600, 1400), 0.12, 25, (1,)); i = int(rng.uniform(0.2, 0.8) * SR); _sp[i:i + len(x)] += x[:len(_sp) - i]
SFX["splash"] = _sp
t_ = np.arange(int(0.6 * SR)) / SR
SFX["bonk"] = 0.5 * np.sin(2 * np.pi * np.cumsum(500 * np.exp(-t_ * 3) * (1 + 0.15 * np.sin(2 * np.pi * 18 * t_))) / SR) * np.exp(-t_ * 4) + 0.5 * nburst(0.6, 25, 0.1)
SFX["rumble"] = 0.7 * nburst(2.2, 1.2, 0.01)
SFX["reveal"] = chime([72, 76, 79, 84, 88], 0.1, 0.3)
SFX["build"] = np.zeros(int(4.0 * SR))
for k in range(9):
    x = 0.25 * tone(rng.uniform(900, 2200), 0.25, 18, (1, .6, .4, .3)); i = int(k * 0.42 * SR); SFX["build"][i:i + len(x)] += x
SFX["ding"] = 0.35 * tone(note(88), 1.8, 1.8, (1, 0, .5, 0, .25)) + 0.2 * tone(note(95), 1.8, 2.2, (1,))
SFX["powerup"] = np.concatenate([sweep(80, 900, 1.4, 0.35, 0.03), chime([72, 76, 79, 84], 0.08, 0.35)])
SFX["cheer"] = chime([79, 84, 88, 91, 96], 0.07, 0.25)
SFX["laugh"] = np.zeros(10)
SFX["whoosh"] = 0.3 * nburst(0.5, 6, 0.05)

voice = np.zeros(N); sfx = np.zeros(N); duck = np.zeros(N)
moods = []
for sc in tl["scenes"]:
    s0 = sc["start"]; sd = SDEF[sc["scene"]]
    moods.append((s0, s0 + sc["dur"], sd["music"]))
    if sc["scene"] != "s01": add(sfx, 0.6 * SFX["whoosh"], s0)
    for l in sc["lines"]:
        with wave.open(os.path.join(WORK, "voice", l["lid"] + ".wav")) as w:
            a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768
        add(voice, a, s0 + l["start"])
        i0 = int((s0 + l["start"]) * SR); duck[i0:i0 + len(a)] = 1
        fx = l["opts"].get("sfx")
        if fx:
            off = {"splash": 0.75, "bonk": -0.05, "powerup": l["dur"] * 0.45, "ding": -0.1, "alarm": -0.2, "powerdown": 0.2}.get(fx, -0.15)
            add(sfx, SFX[fx], s0 + l["start"] + off)
        if l["act"] in ("detector",):
            for k in range(int(l["dur"] / 0.9) + 1):
                add(sfx, 0.12 * tone(1400, 0.08, 20, (1,)), s0 + l["start"] + k * 0.9)

# music with crossfades
mus = {m: None for m in ("happy", "mystery", "soft")}
for m in mus: mus[m] = music(m)
wts = {m: np.zeros(N) for m in mus}
for (a, b, m) in moods:
    i, j = int(a * SR), int(b * SR); wts[m][i:j] = 1
k = int(0.8 * SR); ker = np.ones(k) / k
music_mix = np.zeros(N)
for m in mus:
    wsm = smooth(wts[m], k); music_mix += mus[m] * wsm
# ducking envelope (smooth)
kd = int(0.25 * SR); dsm = smooth(duck, kd)
mgain = 0.55 * (1 - 0.55 * dsm)
fade = np.minimum(1, np.arange(N) / (1.5 * SR)) * np.minimum(1, (N - np.arange(N)) / (2.5 * SR))
mix = voice * 1.0 + music_mix * mgain * fade + sfx * 0.55
mix = mix[: int(TOTAL * SR)]
mix = mix / (np.abs(mix).max() + 1e-9) * 0.95
out = (mix * 32767).astype(np.int16)
with wave.open(os.path.join(WORK, "mix_raw.wav"), "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print("ok", TOTAL)
