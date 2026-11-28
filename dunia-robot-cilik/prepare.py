"""Tahap persiapan: ubah suara mentah (mp3) jadi suara robot (wav) dan potong klip pembuka jadi frame."""
import os, subprocess
from config import ROOT, EPDIR, WORK, VOICES, script


def lines():
    k = 0
    for s in script.SCENES:
        for sp, text, opts in s["lines"]:
            k += 1
            yield f"l{k:03d}", sp, text


def voices():
    os.makedirs(os.path.join(WORK, "voice"), exist_ok=True)
    missing = []
    for lid, sp, text in lines():
        src = os.path.join(EPDIR, "voice_src", f"{lid}.mp3")
        if not os.path.exists(src):
            missing.append(lid); continue
        semi = VOICES[sp][1]; r = 2 ** (semi / 12)
        af = f"asetrate=44100*{r:.4f},aresample=44100,atempo={1 / r:.4f}," if semi else ""
        af += ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
               "silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-1.5")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", af, "-ac", "1", "-ar", "44100",
                        os.path.join(WORK, "voice", f"{lid}.wav")], check=True)
    if missing:
        raise SystemExit(f"Suara belum ada untuk: {', '.join(missing)} (taruh mp3 di {EPDIR}/voice_src/)")


def aerial():
    d = os.path.join(WORK, "aerial"); os.makedirs(d, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(ROOT, "assets/video/aerial_roboland.mp4"),
                    "-vf", "scale=1920:1080:flags=lanczos,fps=24", os.path.join(d, "%04d.jpg")], check=True)


if __name__ == "__main__":
    voices(); aerial(); print("siap")
