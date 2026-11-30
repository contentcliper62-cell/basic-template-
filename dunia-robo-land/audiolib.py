"""Musik orisinal (sintesis) dan efek suara untuk animasi per adegan."""
import numpy as np

SR = 44100
rng = np.random.default_rng(7)
CH = {"C": [60, 64, 67], "G": [55, 59, 62], "Am": [57, 60, 64], "F": [53, 57, 60], "Dm": [50, 53, 57], "E": [52, 56, 59]}


def note(m): return 440 * 2 ** ((m - 69) / 12)


def add(buf, x, t):
    i = int(t * SR)
    if i >= len(buf) or i + len(x) <= 0: return
    j = min(len(buf), i + len(x)); buf[max(i, 0):j] += x[max(0, -i):j - i]


def tone(f, dur, decay=6.0, harm=(1, .3, .1), attack=0.005):
    t = np.arange(int(dur * SR)) / SR
    y = sum(a * np.sin(2 * np.pi * f * (k + 1) * t) for k, a in enumerate(harm))
    return y * np.exp(-t * decay) * np.minimum(1, t / attack)


def pad(freqs, dur):
    t = np.arange(int(dur * SR)) / SR
    y = sum(np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2.003 * t) for f in freqs) / len(freqs)
    return y * np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.4)


def music(mood, dur):
    n = int(dur * SR) + SR; buf = np.zeros(n)
    if mood == "happy": bpm, prog = 112, ["C", "G", "Am", "F"]
    elif mood == "mystery": bpm, prog = 84, ["Am", "F", "Dm", "E"]
    else: bpm, prog = 88, ["F", "C", "Am", "G"]
    beat = 60 / bpm; bar = 4 * beat
    for b in range(int(dur / bar) + 2):
        c = CH[prog[b % 4]]; t0 = b * bar
        add(buf, 0.10 * pad([note(m) for m in c] + [note(c[0] - 12)], bar + 0.4), t0)
        if mood == "happy":
            for k in range(8):
                add(buf, 0.07 * tone(note(c[k % 3] + 12 + (12 if k in (3, 7) else 0)), 0.35, 9, (1, .4, .15, .05)), t0 + k * beat / 2)
            for k in range(4):
                add(buf, 0.12 * tone(note(c[0] - 24), 0.4, 7, (1, .5)), t0 + k * beat)
                if k % 2:
                    m = int(0.05 * SR); add(buf, 0.025 * rng.standard_normal(m) * np.exp(-np.arange(m) / SR * 80), t0 + k * beat)
        elif mood == "mystery":
            for k in (0, 1.5, 2.5):
                add(buf, 0.06 * tone(note(c[int(k * 2) % 3] + 24), 1.4, 2.5, (1, 0, .35, 0, .2)), t0 + k * beat)
            add(buf, 0.10 * tone(note(c[0] - 24), bar, 0.6, (1, .3)), t0)
            for k in range(4):  # detak pelan, memberi rasa tegang
                add(buf, 0.08 * tone(note(c[0] - 12), 0.25, 14, (1, .5)), t0 + k * beat)
        else:
            for k in range(4):
                add(buf, 0.06 * tone(note(c[(k * 2) % 3] + 24), 1.2, 3, (1, 0, .3, 0, .15)), t0 + k * beat)
    return buf[:int(dur * SR)]


def sweep(f0, f1, dur, amp=0.5, noise=0.0):
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (f1 / f0) ** (t / dur); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) + 0.3 * np.sin(2 * ph)
    if noise: y += noise * rng.standard_normal(len(t))
    return amp * y * np.minimum(1, t / 0.02) * np.minimum(1, (dur - t) / 0.1)


def nburst(dur, decay):
    x = rng.standard_normal(int(dur * SR)); t = np.arange(len(x)) / SR
    k = 30; x = np.convolve(x, np.ones(k) / k, mode="same") * 4
    return x * np.exp(-t * decay)


def chime(notes, step=0.09, amp=0.3):
    out = np.zeros(int((len(notes) * step + 1.2) * SR))
    for k, m in enumerate(notes):
        x = tone(note(m), 1.0, 4, (1, 0, .4, 0, .2)); i = int(k * step * SR); out[i:i + len(x)] += amp * x
    return out


def beeps(n, gap, f=1500, amp=0.25):
    out = np.zeros(int((n * gap + 0.3) * SR))
    for k in range(n): add(out, amp * tone(f, 0.16, 12, (1, .2)), k * gap)
    return out


t_ = np.arange(int(0.6 * SR)) / SR
SFX = {
    "beep3": beeps(3, 0.45, 1700, 0.3),
    "powerdown": sweep(700, 50, 1.6, 0.45, 0.05),
    "flicker": np.concatenate([0.2 * np.sign(np.sin(2 * np.pi * 120 * np.arange(int(0.1 * SR)) / SR)) * (k % 2) for k in range(8)]),
    "kaget": np.concatenate([sweep(300, 1400, 0.25, 0.35), np.zeros(int(0.05 * SR))]),
    "scan": np.concatenate([sweep(500, 2000, 0.4, 0.2), beeps(4, 0.25, 2200, 0.15)]),
    "holo": np.concatenate([sweep(150, 1200, 0.9, 0.25, 0.02), chime([84, 88, 91], 0.07, 0.25)]),
    "holo_small": chime([88, 91, 96], 0.06, 0.2),
    "gadget": np.concatenate([sweep(400, 1600, 0.3, 0.25), chime([84, 88, 91, 96], 0.06, 0.3)]),
    "pop": 0.4 * tone(900, 0.15, 30, (1, .5)) + 0.3 * np.pad(tone(1400, 0.12, 30, (1,)), (int(0.03 * SR), 0))[:int(0.15 * SR)],
    "boing": 0.45 * np.sin(2 * np.pi * np.cumsum(300 * (1 + 1.5 * t_ / 0.6) * (1 + 0.12 * np.sin(2 * np.pi * 16 * t_))) / SR) * np.exp(-t_ * 4),
    "whoosh": 0.5 * nburst(0.7, 5),
    "whoosh_late": np.concatenate([np.zeros(int(1.4 * SR)), 0.6 * nburst(0.8, 4)]),
}


def ambient(kind, dur):
    """suasana latar sepanjang adegan"""
    n = int(dur * SR); out = np.zeros(n)
    if kind == "hutan":
        x = rng.standard_normal(n); k = 60; x = np.convolve(x, np.ones(k) / k, mode="same") * 6
        mod = 0.5 + 0.5 * np.sin(2 * np.pi * 0.3 * np.arange(n) / SR) * np.sin(2 * np.pi * 1.7 * np.arange(n) / SR)
        out += 0.05 * x * mod  # gemericik air
        r = np.random.default_rng(3); t0 = 0.6
        while t0 < dur - 1:  # kicau burung lucu
            f = r.uniform(2200, 3600)
            for j in range(r.integers(2, 4)):
                add(out, 0.12 * sweep(f, f * r.uniform(1.2, 1.6), 0.09, 1.0), t0 + j * 0.13)
            t0 += r.uniform(1.6, 3.2)
    fade = np.minimum(1, np.arange(n) / SR) * np.minimum(1, (n - np.arange(n)) / SR)
    return out * fade


SFX["ranting"] = 0.7 * nburst(0.12, 40) + 0.5 * np.concatenate([np.zeros(int(0.09 * SR)), nburst(0.1, 50)])[:int(0.12 * SR)]
SFX["sparkle"] = chime([88, 91, 96, 100], 0.05, 0.25)
SFX["hutan"] = chime([79, 83, 86], 0.12, 0.15)
SFX["tiup"] = 0.3 * nburst(0.6, 5)


# ---- Episode 2 (kendaraan terbang)
def _hum(dur, f=70, amp=0.25):
    t = np.arange(int(dur * SR)) / SR
    return amp * (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.01 * t) + 0.25 * np.sin(2 * np.pi * f * 3.02 * t))


def _mesin():
    a = sweep(60, 220, 1.2, 0.35, 0.08); b = _hum(0.8, 110, 0.18) * np.linspace(1, 0, int(0.8 * SR))
    return np.concatenate([a, b])


SFX["mesin"] = _mesin()
SFX["wuush"] = np.concatenate([sweep(200, 900, 0.9, 0.3, 0.15), 0.5 * nburst(0.9, 3)])
SFX["tools"] = np.zeros(int(4.2 * SR))
for _k in range(10):
    add(SFX["tools"], 0.22 * tone(rng.uniform(900, 2300), 0.22, 18, (1, .6, .4, .3)), _k * 0.4)
    if _k % 3 == 0: add(SFX["tools"], 0.15 * sweep(300, 600, 0.3, 1.0, 0.1), _k * 0.4 + 0.15)
SFX["taraa"] = chime([72, 76, 79, 84, 88, 91], 0.09, 0.32)
SFX["ide"] = 0.35 * tone(note(88), 1.0, 3, (1, 0, .4)) + 0.2 * tone(note(95), 1.0, 4, (1,))
_t = np.arange(int(1.6 * SR)) / SR
SFX["pusing"] = 0.3 * np.sin(2 * np.pi * np.cumsum(600 + 250 * np.sin(2 * np.pi * 3 * _t)) / SR) * np.minimum(1, (1.6 - _t) / 0.3)
SFX["sedih"] = np.concatenate([0.3 * tone(note(m), 0.45, 2.5, (1, .5, .3)) for m in (67, 66, 65)] + [0.3 * tone(note(64), 1.0, 1.5, (1, .5, .3))])
SFX["cek"] = chime([84, 91], 0.08, 0.3)
SFX["tawa_semua"] = chime([79, 76, 79, 76], 0.12, 0.15)
SFX["dadah"] = chime([72, 76, 79, 84, 88], 0.08, 0.3)
_amb_old = ambient


def ambient(kind, dur):
    if kind == "mesin":
        n = int(dur * SR); h = _hum(dur, 82, 0.08)[:n] + 0.03 * np.convolve(rng.standard_normal(n), np.ones(40) / 40, mode="same") * 5
        fade = np.minimum(1, np.arange(n) / SR) * np.minimum(1, (n - np.arange(n)) / SR)
        return h * fade
    return _amb_old(kind, dur)


# ---- Episode 3 (hutan ajaib)
_t3 = np.arange(int(2.4 * SR)) / SR
SFX["hum"] = 0.22 * (np.sin(2 * np.pi * 220 * _t3) + 0.6 * np.sin(2 * np.pi * 330 * _t3)) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * _t3)) * np.minimum(1, _t3 / 0.4) * np.minimum(1, (2.4 - _t3) / 0.5)
SFX["pulih"] = np.concatenate([sweep(200, 1200, 1.2, 0.25, 0.05), chime([72, 76, 79, 84, 88, 91, 96], 0.12, 0.3)])
SFX["mekar"] = chime([84, 88, 91, 96, 100], 0.15, 0.2)
_amb_old3 = ambient


def ambient(kind, dur):
    if kind == "sepi":  # hutan redup: angin pelan, tanpa kicau burung
        n = int(dur * SR); x = np.convolve(rng.standard_normal(n), np.ones(200) / 200, mode="same") * 14
        mod = 0.6 + 0.4 * np.sin(2 * np.pi * 0.15 * np.arange(n) / SR)
        fade = np.minimum(1, np.arange(n) / SR) * np.minimum(1, (n - np.arange(n)) / SR)
        return 0.05 * x * mod * fade
    return _amb_old3(kind, dur)


# ---- Episode 4 (mesin pembuat bola)
SFX["klik"] = 0.5 * tone(2400, 0.05, 60, (1, .5)) + np.pad(0.3 * tone(1200, 0.04, 70, (1,)), (int(0.02 * SR), 0))[:int(0.05 * SR)]
SFX["wuung"] = np.concatenate([sweep(90, 420, 1.0, 0.35, 0.03), 0.6 * chime([76, 79, 84], 0.08, 0.3)])
SFX["popbanyak"] = np.zeros(int(1.6 * SR))
for _k in range(9):
    add(SFX["popbanyak"], 0.3 * tone(rng.uniform(700, 1400), 0.09, 30, (1, .4)), _k * 0.16)
SFX["stop"] = np.concatenate([sweep(500, 60, 1.3, 0.35, 0.02), np.zeros(int(0.2 * SR)), 0.25 * tone(1000, 0.35, 4, (1,))])
SFX["mulai"] = chime([72, 76, 79, 84], 0.1, 0.3)
_amb_old4 = ambient


def ambient(kind, dur):
    if kind == "taman":  # taman ramai: burung + suara bermain yang lembut
        n = int(dur * SR); out = _amb_old4("hutan", dur) * 0.7
        r = np.random.default_rng(8); t0 = 0.4
        while t0 < dur - 0.5:  # tawa/teriakan kecil robot anak (nada naik turun)
            f = r.uniform(500, 900); add(out, 0.05 * sweep(f, f * r.uniform(1.2, 1.8), r.uniform(0.15, 0.3), 1.0), t0); t0 += r.uniform(0.5, 1.4)
        return out
    return _amb_old4(kind, dur)
