"""Buat suara semua dialog secara lokal dan gratis dengan Piper (model Bahasa Indonesia).

Hasil: work/<EP>/voice/<id>.wav (sudah dinaikkan nadanya per robot).
Kalau ada file suara buatan sendiri di episodes/<EP>/voice_src/<id>.mp3 atau .wav,
file itu yang dipakai (misalnya suara ElevenLabs yang diunduh dari situsnya).
"""
import os, subprocess, urllib.request, wave
import numpy as np
from config import ROOT, EPDIR, WORK, script

MODEL_URL = "https://huggingface.co/okasi/piper-indonesian-news-tts-onnx-q8/resolve/main/"
MODEL = "id_ID-news_tts-medium-q8.onnx"
MDIR = os.path.join(ROOT, "models")
ALL = ["B", "L", "T", "Z"]


def line_ids():
    for s in script.SCENES:
        for k, (sp, text, opts) in enumerate(s["lines"], 1):
            yield f"{s['id']}_{k:02d}", sp, text


def model():
    os.makedirs(MDIR, exist_ok=True)
    for f in (MODEL, MODEL + ".json"):
        p = os.path.join(MDIR, f)
        if not os.path.exists(p):
            urllib.request.urlretrieve(MODEL_URL + f, p)
    from piper import PiperVoice
    return PiperVoice.load(os.path.join(MDIR, MODEL))


def synth(v, text, speed):
    from piper import SynthesisConfig
    ch = list(v.synthesize(text, SynthesisConfig(length_scale=speed, noise_scale=0.6, noise_w_scale=0.7)))
    return np.concatenate([c.audio_float_array for c in ch]), v.config.sample_rate


def write(p, a, sr):
    a = (a / (np.abs(a).max() + 1e-9) * 30000).astype(np.int16)
    with wave.open(p, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(a.tobytes())


def robotize(src, dst, semi):
    r = 2 ** (semi / 12)
    af = f"aresample=44100,asetrate=44100*{r:.4f},aresample=44100,atempo={1 / r:.4f}," if semi else "aresample=44100,"
    af += ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
           "silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-1.5")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", af, "-ac", "1", "-ar", "44100", dst], check=True)


def main():
    out = os.path.join(WORK, "voice"); raw = os.path.join(WORK, "voice_raw")
    os.makedirs(out, exist_ok=True); os.makedirs(raw, exist_ok=True)
    v = None
    for lid, sp, text in line_ids():
        own = [os.path.join(EPDIR, "voice_src", lid + e) for e in (".mp3", ".wav")]
        own = [p for p in own if os.path.exists(p)]
        dst = os.path.join(out, lid + ".wav")
        if os.path.exists(dst) and not os.environ.get("ULANG"):
            continue  # sudah ada; set ULANG=1 untuk membuat ulang
        if own:
            robotize(own[0], dst, script.VOICES.get(sp, (0, 1))[0]); continue
        v = v or model()
        if sp == "S":  # semua robot bersamaan
            parts = []
            for i, c in enumerate(ALL):
                a, sr = synth(v, text, script.VOICES[c][1])
                p = os.path.join(raw, f"{lid}_{c}.wav"); write(p, a, sr)
                q = os.path.join(raw, f"{lid}_{c}_fx.wav"); robotize(p, q, script.VOICES[c][0]); parts.append(q)
            ins = sum([["-i", p] for p in parts], [])
            delays = ";".join(f"[{i}]adelay={i * 35}[d{i}]" for i in range(len(parts)))
            subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex",
                            delays + ";" + "".join(f"[d{i}]" for i in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,loudnorm=I=-16:TP=-1.5",
                            "-ac", "1", "-ar", "44100", dst], check=True)
            continue
        a, sr = synth(v, text, script.VOICES[sp][1])
        p = os.path.join(raw, lid + ".wav"); write(p, a, sr)
        robotize(p, dst, script.VOICES[sp][0])
    print("suara siap:", out)


if __name__ == "__main__":
    main()
