# Dunia Robot Cilik 🤖

Program untuk membuat video animasi channel **Dunia Robot Cilik**, yaitu episode 16:9 dan Shorts 9:16, dari naskah, gambar karakter, latar, dan suara.

> *Belajar, Bermain, dan Bertualang Bersama Robot Cilik!*

Bible channel (misi, karakter, standar produksi) ada di [`BIBLE_CHANNEL.txt`](BIBLE_CHANNEL.txt).

## Karakter

| Nama | Warna | File |
|---|---|---|
| Bimo, pemimpin pemberani | Merah, berjubah | `assets/chars/bimo.png` |
| Lumo, jenius teknologi | Hijau, bohlam ide | `assets/chars/lumo.png` |
| Tiko, si kocak | Biru-kuning, jempol | `assets/chars/tiko.png` |
| Zetta, cerdas dan penyayang | Ungu, telinga kucing | `assets/chars/zetta.png` |
| Pipo, robot kecil (sejak Ep. 1) | Oranye | digambar oleh kode (`make_pipo` di `engine.py`) |

## Struktur folder

```
dunia-robot-cilik/
├── BIBLE_CHANNEL.txt        identitas channel dan standar produksi
├── assets/
│   ├── chars/               karakter tanpa latar (PNG transparan)
│   ├── bg/                  latar adegan (gambar AI 1:1, dipotong 16:9 otomatis)
│   ├── fonts/               Baloo 2 (lisensi SIL OFL)
│   └── video/               klip pembuka udara RoboLand
├── episodes/
│   └── ep01/
│       ├── script.py        naskah dalam bentuk data (adegan, dialog, aksi, efek suara)
│       ├── voice_src/       suara mentah per kalimat (l001.mp3, l002.mp3, ...)
│       └── naskah/          naskah lengkap dan teks judul/caption Short
├── config.py                memilih episode (variabel EP)
├── prepare.py               suara mentah → suara robot (pitch), klip pembuka → frame
├── engine.py                timeline, sprite, panel teks, logo
├── render.py                menggambar setiap frame dan merender per adegan
├── audio.py                 musik orisinal (sintesis), efek suara, mixing, ducking
├── shorts.py                Short 9:16 dengan hook
├── build.sh                 menjalankan semua tahap untuk satu episode
└── cut.py                   menghapus latar gambar karakter baru (rembg)
```

`work/` (file sementara) dan `output/` (video jadi) tidak disimpan di git.

## Cara render

```bash
python3 -m venv venv && ./venv/bin/pip install -r requirements.txt
```

```bash
PY=./venv/bin/python ./build.sh ep01
```

Hasilnya `output/ep01/episode.mp4` dan `output/ep01/short.mp4`. Diperlukan `ffmpeg`. Render Episode 1 butuh sekitar 7 menit dengan 4 core.

Untuk cek cepat tanpa render penuh, jalankan `EP=ep01 ./venv/bin/python render.py preview`. Perintah ini membuat satu gambar per dialog di `work/ep01/preview/`.

## Tahap pengerjaan episode baru

1. **Ide dan sinopsis**: tema, pesan moral, pelajaran sains.
2. **Naskah**: tulis `episodes/epXX/script.py` (contoh: `ep01/script.py`). Setiap dialog berisi `(pembicara, teks, opsi)`. Pembicara: `N` narator, `B` Bimo, `L` Lumo, `T` Tiko, `Z` Zetta, `P` Pipo.
3. **Storyboard**: `render.py preview` lalu periksa gambarnya sebelum render penuh.
4. **Aset**:
   - Latar: buat dengan AI gambar (gaya *3D cartoon animated movie*, tanpa karakter dan teks, lantai kosong di sepertiga bawah), simpan ke `assets/bg/`, lalu atur potongannya di `BG_TOP` (`engine.py`).
   - Suara: satu mp3 per kalimat, diberi nama `l001.mp3`, `l002.mp3` sesuai urutan dialog di naskah, disimpan ke `episodes/epXX/voice_src/`. Episode 1 memakai ElevenLabs Multilingual v2 dengan voice ID di `VOICES` (`script.py`). Angka kedua adalah naiknya nada (semitone) agar terdengar seperti robot kecil.
5. **Render**: `./build.sh epXX`.
6. **Revisi**: ubah naskah atau efek, lalu render ulang adegan tertentu saja dengan `render.py all s03,s05`.
7. **Promosi**: Short dengan hook (`shorts.py`), thumbnail, judul, caption, hashtag.

## Animasi per adegan (robot bergerak) — `adegan.py`

Mesin kedua untuk naskah yang dikerjakan **per adegan**. Robot bergerak (condong ke lawan bicara, kaget, tertawa, melompat, berlari keluar), kamera berpindah (wide, close-up, two-shot), dan ada properti (alat pemindai, tablet, bekal, hologram).

```bash
EP=ep01_asli ./venv/bin/python voices_local.py     # suara gratis (Piper, Bahasa Indonesia)
EP=ep01_asli ./venv/bin/python adegan.py preview   # storyboard: work/ep01_asli/preview/
EP=ep01_asli ./venv/bin/python adegan.py render    # video: output/ep01_asli/<adegan>.mp4
```

Arahan per dialog ditulis di naskah (`episodes/ep01_asli/script.py`):

- `cam`: `wide`, `close:lumo`, `medium:zetta`, `two:bimo,tiko`
- `act`: `kaget`, `scan`, `pikir`, `lucu`, `tawa`, `maju`, `alat`, `tablet`, `bekal`, `lompat`, `keluar`
- `fx`: `flicker`, `zzz`
- `sfx`: efek suara dari `audiolib.py`

Suara: `voices_local.py` memakai Piper (gratis, offline). Kalau ada file suara sendiri di `episodes/<EP>/voice_src/<id>.mp3`, misalnya hasil unduhan dari situs ElevenLabs, file itu yang dipakai. Contoh nama file: `a03_01.mp3` untuk dialog ke-1 Adegan 3.

## Paket motion graphic — `motion.py`

Dipakai otomatis oleh `adegan.py`:

1. **Intro channel** 7 detik: logo jatuh memantul dengan kilau, keempat robot muncul bergantian, dan jingle. (`motion.py intro`)
2. **Transisi iris**: lingkaran dengan cincin warna robot yang membuka dan menutup setiap adegan.
3. **Teks efek suara gaya komik** (BIP!, DEG!, BOING!, WUSSH!), muncul otomatis dari `sfx`. Daftarnya ada di `COMIC`.
4. **Label nama** (lower third) saat robot pertama kali bicara.
5. **Subtitle karaoke**: kata yang sedang diucapkan disorot kuning.
6. **End screen** 20 detik dengan kotak "Tonton episode berikutnya" dan lingkaran subscribe, sesuai posisi elemen end screen YouTube. (`motion.py endscreen`)
7. **Garis kecepatan** saat kaget, melompat, dan berlari.

Merakit intro, adegan, dan end screen menjadi satu video:

```bash
EP=ep01_asli ./venv/bin/python motion.py rakit a03,a04
```

## Catatan teknis

- Efek khusus di `render.py` (bayangan monster, Tiko tercebur, lampu surya, dan lainnya) dan segmen Short di `shorts.py` masih ditulis untuk adegan Episode 1. Untuk episode baru, efeknya perlu dibuat umum berdasarkan nama aksi (`act`) atau ditambah sesuai naskah baru.
- Musik latar dibuat sendiri oleh `audio.py` (tidak ada musik berhak cipta). Suasananya dipilih per adegan: `happy`, `mystery`, `soft`.
- Biaya aset AI Episode 1 sekitar US$1,15: 8 latar, 8 detik klip pembuka, dan 63 kalimat suara.
