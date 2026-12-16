"""Transkrip audio/video dengan Whisper (faster-whisper), lengkap dengan timestamp per kata.

Contoh:
    python video/transcribe.py video/el_audio/narasi_v1.mp3
    python video/transcribe.py video/KKM_Shorts_01_Jangan_Jawab_ElevenLabs.mp4 --model medium

Hasil, di sebelah file input:
    <nama>.srt         subtitle per kalimat, siap di-upload ke YouTube
    <nama>.words.json  daftar kata dengan waktu mulai/selesai (untuk subtitle karaoke
                       atau memotong narasi per kalimat)

Model diunduh otomatis dari Hugging Face saat pertama dipakai (tidak disimpan di repo).
Ukuran: tiny < base < small (default) < medium < large-v3. Makin besar makin akurat
tapi makin lambat. Untuk bahasa Indonesia, small sudah cukup; pakai medium kalau
banyak kata yang salah.
"""
import argparse, json, os, subprocess
import numpy as np
from faster_whisper import WhisperModel


def ts(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"


def load_audio(path, sr=16000):
    """Baca audio/video apa pun lewat ffmpeg jadi mono 16 kHz (format yang dipakai Whisper)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", help="file audio atau video")
    ap.add_argument("--model", default="small")
    ap.add_argument("--lang", default="id", help="kode bahasa, misalnya id atau en")
    ap.add_argument("--vad", action="store_true",
                    help="buang bagian sunyi sebelum transkrip (lebih cepat untuk file panjang, "
                         "tapi bisa melewatkan suara berbisik)")
    a = ap.parse_args()

    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    segments, info = model.transcribe(load_audio(a.input), language=a.lang, word_timestamps=True, vad_filter=a.vad)

    base = os.path.splitext(a.input)[0]
    words, srt = [], []
    for i, seg in enumerate(segments, 1):
        text = seg.text.strip()
        print(f"[{seg.start:6.2f} - {seg.end:6.2f}] {text}")
        srt.append(f"{i}\n{ts(seg.start)} --> {ts(seg.end)}\n{text}\n")
        for w in seg.words or []:
            words.append({"text": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3),
                          "prob": round(w.probability, 3)})

    open(base + ".srt", "w", encoding="utf-8").write("\n".join(srt))
    json.dump(words, open(base + ".words.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n{len(words)} kata. Bahasa: {info.language} ({info.language_probability:.0%}).")
    print(f"Tersimpan: {base}.srt dan {base}.words.json")


if __name__ == "__main__":
    main()
