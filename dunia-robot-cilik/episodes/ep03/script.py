# Dunia Robot Cilik - Episode 3: Misteri Hutan Ajaib (naskah pemilik channel)
# Efek alam (alam.py):
#   grade="redup"  hutan gelap kebiruan; dialog dengan fx "pulih" membuatnya terang kembali
#   sungai=0..1 (kilau), tanaman=(x, y), bunga="mekar"|"pulih", hewan=True
#   batu=dict(x, y, tutup 0..1, terang); di dialog: batu=dict(tutup=.., terang=.., dur=..)
#   fx: "alert" (panel peringatan, teks dari alert_text), "daun" (daun beterbangan dari batu), "hewan", "pulih"
TITLE = "Misteri Hutan Ajaib"

VOICES = {"N": (0, 1.05), "B": (3, 0.95), "L": (4, 0.92), "T": (5, 0.88), "Z": (3, 1.0), "P": (6, 0.95)}

ALL4 = ["bimo", "lumo", "tiko", "zetta"]
SPREAD = [0.1, 0.26, 0.74, 0.9]
NAIK = dict(mode="naik", riders=ALL4)
BATU = dict(x=960, y=900)

SCENES = [
    dict(id="a01", title="Adegan 1 - Sinyal Misterius", bg="hq", music="mystery", lead=1.0, cast=ALL4, alert_text="SINYAL DARURAT!", lines=[
        ("N", "Pagi yang cerah kembali menyinari RoboLand. Empat robot sahabat sedang menikmati hari mereka. Namun, tiba-tiba sebuah sinyal misterius muncul di layar Robot HQ.",
         dict(cam="wide")),
        ("Z", "Teman-teman! Ada sinyal darurat dari Hutan Ajaib!", dict(cam="close:zetta", act={"zetta": "kaget"}, fx=["alert"], sfx="beep3", pre=1.6)),
        ("B", "Apa yang terjadi di sana?", dict(cam="medium:bimo", act={"bimo": "pikir"})),
        ("L", "Aku akan memeriksa data sinyalnya!", dict(cam="close:lumo", act={"lumo": "scan"}, sfx="scan")),
        ("T", "Semoga bukan monster hutan!", dict(cam="close:tiko", act={"tiko": "takut"})),
        ("Z", "Kita belum tahu. Ayo kita selidiki!", dict(cam="wide", act={"zetta": "maju"}, hold=0.6)),
    ]),
    dict(id="a02", title="Adegan 2 - Cahaya Hutan Menghilang", bg="hq", music="mystery", lead=0.8, cast=ALL4, hologram="hutan", lines=[
        ("N", "Pada layar hologram, terlihat pemandangan Hutan Ajaib yang berbeda dari biasanya. Tanaman bercahaya mulai redup dan suasana hutan menjadi gelap.",
         dict(cam="wide", sfx="holo")),
        ("Z", "Hutan ini biasanya sangat terang!", dict(cam="close:zetta", act={"zetta": "pikir"})),
        ("L", "Benar. Sensor menunjukkan energi cahaya sedang menurun.", dict(cam="close:lumo", act={"lumo": "tablet"}, sfx="holo_small")),
        ("B", "Kita harus membantu hutan ini!", dict(cam="medium:bimo", act={"bimo": "maju"})),
        ("T", "Kalau begitu, ayo berangkat sebelum semua lampunya mati!", dict(cam="wide", act={"all": "keluar"}, sfx="whoosh_late", hold=2.4)),
    ]),
    dict(id="a03", title="Adegan 3 - Terbang dengan ROBO FLYER X1", bg="aerial", music="happy", lead=1.0, cast=ALL4, ambient="mesin",
         efek=["awan"], awan_speed=380, flyer=dict(NAIK, x=900, ground=900, scale=1.05, eng=0.2, bob=14), lines=[
        ("N", "Keempat sahabat segera menaiki ROBO FLYER X1. Kendaraan buatan Lumo kini siap membawa mereka menuju Hutan Ajaib.", dict(cam="wide")),
        ("L", "Mesin aktif! Semua siap?", dict(cam="close:lumo", sfx="mesin", fly=dict(eng=1.0, dur=1.0))),
        ("B", "Siap!", dict(cam="close:bimo", act={"bimo": "lompat"})),
        ("T", "Aku sudah duduk dengan nyaman!", dict(cam="close:tiko", act={"tiko": "kagum"})),
        ("Z", "Arah perjalanan sudah ditentukan.", dict(cam="close:zetta", act={"zetta": "pikir"})),
        ("S", "Ayo terbang!", dict(cam="medium:flyer", act={"all": "lompat"}, sfx="wuush", fly=dict(dx=1600, dy=-180, dur=3.0, at=0.5), hold=1.8)),
    ]),
    dict(id="a04", title="Adegan 4 - Tiba di Hutan Ajaib", bg="forest", grade="redup", music="mystery", lead=0.8, cast=ALL4, ambient="sepi",
         flyer=dict(NAIK, x=960, ground=1000, scale=1.15, dy=-520, eng=1.0), lines=[
        ("N", "Setelah perjalanan singkat, mereka akhirnya tiba di Hutan Ajaib. Namun, suasananya benar-benar berbeda dari sebelumnya.",
         dict(cam="wide", fly=dict(dy=0, eng=0.15, dur=4.5))),
        ("B", "Wah, kenapa hutan ini menjadi sangat redup?", dict(cam="close:bimo", act={"bimo": "pikir"})),
        ("Z", "Aku juga merasakan perubahan energi di sekitar sini.", dict(cam="close:zetta", act={"zetta": "pikir"})),
        ("L", "Aku akan mengaktifkan pemindai cahaya.", dict(cam="close:lumo", act={"lumo": "scan"}, sfx="scan")),
        ("T", "Aku harap kita bisa membuat hutan ini cerah kembali!", dict(cam="medium:flyer", act={"tiko": "kagum"}, hold=0.6)),
    ]),
    dict(id="a05", title="Adegan 5 - Menemukan Jejak Cahaya", bg="forest", grade="redup", music="mystery", lead=1.8, cast=ALL4, ambient="sepi",
         intro_sfx="beep3", partikel="jejak", lines=[
        ("L", "Aku menemukan jejak energi!", dict(cam="close:lumo", act={"lumo": "scan"}, sfx="scan")),
        ("B", "Ke mana arahnya?", dict(cam="two:bimo,lumo", act={"bimo": "pikir"})),
        ("L", "Menuju bagian tengah hutan!", dict(cam="wide", act={"lumo": "alat"}, sfx="gadget")),
        ("Z", "Mungkin sumber cahaya hutan berada di sana.", dict(cam="medium:zetta", act={"zetta": "pikir"})),
        ("T", "Kalau begitu, ayo ikuti jejaknya!", dict(cam="close:tiko", act={"tiko": "lucu"})),
        ("N", "Mereka pun mengikuti jejak cahaya kecil yang terlihat di antara pepohonan.", dict(cam="wide", act={"all": "keluar"}, sfx="whoosh_late", hold=2.4)),
    ]),
    dict(id="a06", title="Adegan 6 - Sungai yang Kehilangan Kilau", bg="hill", grade="redup", music="soft", lead=0.8, cast=ALL4, ambient="sepi",
         sungai=0.0, tanaman=(960, 1000), lines=[
        ("Z", "Lihat! Sungai ini juga kehilangan cahayanya.", dict(cam="wide", act={"all": "masuk", "zetta": "tunjuk"})),
        ("B", "Apakah sungai ini berhubungan dengan sumber energi hutan?", dict(cam="medium:bimo", act={"bimo": "pikir"})),
        ("Z", "Mungkin. Kita harus memeriksa keadaan sekitarnya.", dict(cam="close:zetta", act={"zetta": "pikir"})),
        ("T", "Aku melihat tanaman kecil di dekat sungai!", dict(cam="close:tiko", act={"tiko": "tunjuk"})),
        ("L", "Benar! Tanaman itu terlihat membutuhkan cahaya.", dict(cam="two:lumo,tiko", act={"lumo": "pikir"})),
        ("N", "Keempat robot mulai memahami bahwa seluruh bagian hutan saling berhubungan.", dict(cam="wide", hold=0.6)),
    ]),
    dict(id="a07", title="Adegan 7 - Rahasia di Balik Pohon Besar", bg="forest", grade="redup", music="mystery", lead=0.8, cast=ALL4, pos=SPREAD, ambient="sepi",
         batu=dict(BATU, tutup=1.0), lines=[
        ("N", "Di tengah hutan, mereka menemukan sebuah pohon besar yang sangat tua. Di bawah pohon itu terdapat cahaya biru yang hampir tidak terlihat.",
         dict(cam="medium:batu", act={"all": "masuk"})),
        ("Z", "Teman-teman! Aku menemukan sesuatu!", dict(cam="close:zetta", act={"zetta": "kaget"}, sfx="kaget")),
        ("B", "Apa itu, Zetta?", dict(cam="medium:bimo", act={"bimo": "pikir"})),
        ("Z", "Ada batu energi di bawah akar pohon ini!", dict(cam="medium:batu", act={"zetta": "tunjuk"}, sfx="holo_small", batu=dict(terang=0.25, dur=1.5))),
        ("L", "Sepertinya batu ini merupakan sumber cahaya hutan.", dict(cam="close:lumo", act={"lumo": "scan"}, sfx="scan")),
        ("T", "Wah! Jadi kita sudah menemukan rahasianya!", dict(cam="close:tiko", act={"tiko": "kagum"}, hold=0.6)),
    ]),
    dict(id="a08", title="Adegan 8 - Batu Energi Tertutup Akar", bg="forest", grade="redup", music="soft", lead=0.8, cast=ALL4, pos=SPREAD, ambient="sepi",
         batu=dict(BATU, tutup=1.0, terang=0.25), lines=[
        ("L", "Batu energi ini tertutup akar dan dedaunan.", dict(cam="medium:batu", act={"lumo": "scan"})),
        ("Z", "Cahayanya tidak bisa menyebar dengan baik.", dict(cam="close:zetta", act={"zetta": "sedih"})),
        ("B", "Kita harus membantu membersihkan area di sekitarnya dengan hati-hati.", dict(cam="medium:bimo", act={"bimo": "maju"})),
        ("T", "Aku siap membantu!", dict(cam="close:tiko", act={"tiko": "lompat"}, sfx="boing")),
        ("N", "Mereka kemudian bekerja sama membersihkan dedaunan yang menutupi batu energi, tanpa merusak akar pohon.",
         dict(cam="wide", act={"bimo": "kerja", "lumo": "kerja", "zetta": "kerja", "tiko": "bawa"}, fx=["daun"], sfx="tools", batu=dict(tutup=0.6, dur=5), hold=0.8)),
    ]),
    dict(id="a09", title="Adegan 9 - Kerja Sama Empat Robot", bg="forest", grade="redup", music="happy", lead=0.8, cast=ALL4, pos=SPREAD, ambient="sepi",
         batu=dict(BATU, tutup=0.6, terang=0.25), lines=[
        ("B", "Aku akan membantu mengangkat ranting kecil ini.", dict(cam="close:bimo", act={"bimo": "kerja"}, fx=["daun"], batu=dict(tutup=0.45, dur=2.5))),
        ("L", "Aku sedang memeriksa aliran energinya.", dict(cam="close:lumo", act={"lumo": "scan"}, sfx="scan", batu=dict(tutup=0.35, dur=2.5))),
        ("Z", "Aku akan memastikan tanaman di sekitarnya tetap aman.", dict(cam="close:zetta", act={"zetta": "tablet"})),
        ("T", "Dan aku akan mengumpulkan dedaunan yang jatuh!", dict(cam="close:tiko", act={"tiko": "bawa"}, fx=["daun"], batu=dict(tutup=0.1, dur=3))),
        ("L", "Teman-teman! Cahayanya mulai kembali!", dict(cam="medium:batu", act={"lumo": "kagum"}, sfx="hum", pre=0.8, batu=dict(tutup=0.0, terang=0.7, dur=2))),
        ("Z", "Berhasil! Energi batu ini mulai menyebar!", dict(cam="wide", act={"zetta": "lompat", "tiko": "lompat"}, batu=dict(terang=1.0, dur=2), hold=0.8)),
    ]),
    dict(id="a10", title="Adegan 10 - Hutan Kembali Bercahaya", bg="forest", grade="redup", music="happy", lead=0.8, cast=ALL4, pos=SPREAD,
         ambient="hutan", partikel="kunang", bunga="pulih", batu=dict(BATU, tutup=0.0, terang=1.0), lines=[
        ("N", "Perlahan-lahan, cahaya biru menyebar ke seluruh Hutan Ajaib. Pepohonan kembali bersinar, bunga-bunga bermekaran, dan sungai kembali berkilau.",
         dict(cam="wide", fx=["pulih"], sfx="pulih")),
        ("B", "Lihat! Hutan ini kembali indah!", dict(cam="medium:bimo", act={"bimo": "kagum"}, sfx="mekar")),
        ("L", "Energi batu kristalnya sudah stabil!", dict(cam="close:lumo", act={"lumo": "cek"}, sfx="cek")),
        ("Z", "Ternyata alam membutuhkan keseimbangan agar semuanya tetap hidup.", dict(cam="close:zetta", act={"zetta": "kagum"})),
        ("T", "Hore! Hutan Ajaib kembali cerah!", dict(cam="wide", act={"all": "lompat"}, sfx="boing", hold=0.8)),
    ]),
    dict(id="a11", title="Adegan 11 - Perayaan di Hutan Ajaib", bg="forest", music="happy", lead=0.8, cast=ALL4, pos=SPREAD,
         ambient="hutan", partikel="kunang", bunga="mekar", batu=dict(BATU, tutup=0.0, terang=1.0), lines=[
        ("N", "Setelah hutan kembali bercahaya, suasana menjadi sangat menyenangkan. Hewan-hewan kecil mulai keluar dari tempat persembunyiannya.",
         dict(cam="wide", fx=["hewan"], sfx="hutan")),
        ("Z", "Aku senang sekali melihat hutan kembali sehat.", dict(cam="close:zetta", act={"zetta": "kagum"})),
        ("L", "Kita berhasil menemukan penyebab masalahnya!", dict(cam="close:lumo", act={"lumo": "lompat"})),
        ("B", "Karena kita bekerja sama dan saling membantu.", dict(cam="medium:bimo", act={"bimo": "maju"})),
        ("T", "Dan sekarang aku bisa menikmati pemandangan yang indah!", dict(cam="close:tiko", act={"tiko": "kagum"})),
        ("S", "Hahaha!", dict(cam="wide", act={"all": "tawa"}, sfx="tawa_semua", hold=0.8)),
    ]),
    dict(id="a12", title="Adegan 12 - Pesan Moral dan Penutup", bg="forest", music="soft", lead=0.8, cast=ALL4, pos=SPREAD,
         ambient="hutan", partikel="kunang", bunga="mekar", hewan=True, batu=dict(BATU, tutup=0.0, terang=1.0), lines=[
        ("N", "Petualangan hari ini mengajarkan kita bahwa alam harus selalu dijaga. Pohon, sungai, tanaman, dan hewan mempunyai peran penting bagi kehidupan.",
         dict(cam="wide", card="Jaga alam! Pohon, sungai, tanaman, dan hewan punya peran penting bagi kehidupan.")),
        ("Z", "Jangan lupa menjaga lingkungan, ya!", dict(cam="close:zetta", act={"zetta": "kagum"})),
        ("L", "Jangan membuang sampah sembarangan!", dict(cam="close:lumo", act={"lumo": "tunjuk"})),
        ("T", "Sayangi pohon dan bunga!", dict(cam="close:tiko", act={"tiko": "lucu"})),
        ("B", "Karena alam yang sehat membuat dunia menjadi lebih indah!", dict(cam="medium:bimo", act={"bimo": "maju"})),
        ("S", "Sampai jumpa di petualangan berikutnya!", dict(cam="wide", act={"all": "lompat"}, sfx="dadah", logo=True, hold=3.5)),
    ]),
]

# ---------------- YouTube Shorts (9:16) dengan hook
CAP = "Episode 3: Misteri Hutan Ajaib"
SHORT = dict(  # 1. misteri: hutan kehilangan cahaya
    hook=("HUTAN AJAIB", "KEHILANGAN CAHAYA?!"),
    bridge=("Apa yang terjadi?", "Yuk, lihat dari awal!"),
    cta=("Bisakah hutan bercahaya lagi?", "Tonton episode lengkapnya!"),
    caption=CAP,
    segs=[
        ("hook", "a04", 2, 2, -0.3, 0.6),     # Bimo di kendaraan: "kenapa hutan ini menjadi sangat redup?"
        ("bridge", "a01", 2, 2, -0.1, 2.5),   # peringatan SINYAL DARURAT
        ("main", "a01", 2, 3, -0.2, 0.3),     # Zetta: sinyal darurat! / Bimo: apa yang terjadi?
        ("main", "a02", 3, 3, -0.2, 0.3),     # Lumo: energi cahaya menurun (hologram)
        ("main", "a03", 6, 6, -0.2, 0.8),     # "Ayo terbang!"
        ("main", "a07", 4, 5, -0.2, 0.3),     # batu energi di bawah akar
        ("main", "a10", 1, 1, -0.2, 0.3),     # hutan kembali bercahaya
        ("cta", "a10", 5, 5, -0.2, 2.6),      # "Hore! Hutan Ajaib kembali cerah!" + subscribe
    ],
)
SHORTS = {
    "batu": dict(  # 2. visual: batu ajaib menyalakan hutan
        hook=("BATU AJAIB INI", "BISA MENYALAKAN HUTAN!"),
        bridge=("Di mana batu ini ditemukan?", "Yuk, lihat ceritanya!"),
        cta=("Hutan Ajaib bercahaya lagi!", "Tonton episode lengkapnya!"),
        caption=CAP,
        segs=[
            ("hook", "a09", 5, 5, -0.4, 0.6),     # Lumo: "Cahayanya mulai kembali!" + batu menyala
            ("bridge", "a07", 1, 1, 0.0, 2.5),    # pohon tua & cahaya biru samar
            ("main", "a07", 2, 4, -0.2, 0.3),     # Zetta menemukan batu energi
            ("main", "a08", 1, 2, -0.2, 0.3),     # tertutup akar, cahaya tidak menyebar
            ("main", "a09", 4, 5, -0.2, 0.4),     # Tiko kumpulkan daun -> cahaya kembali
            ("main", "a10", 1, 1, -0.2, 0.3),     # gelombang cahaya, bunga bermekaran
            ("cta", "a11", 1, 1, -0.2, 2.4),      # hewan-hewan keluar + subscribe
        ],
    ),
    "alam": dict(  # 3. edukasi: semua bagian alam saling berhubungan
        hook=("KENAPA SUNGAI INI", "KEHILANGAN KILAU?"),
        bridge=("Ternyata alam saling berhubungan!", "Yuk, cari tahu!"),
        cta=("Ayo jaga alam kita!", "Tonton episode lengkapnya!"),
        caption=CAP,
        segs=[
            ("hook", "a06", 1, 1, 0.0, 0.6),      # Zetta: sungai kehilangan cahayanya
            ("bridge", "a06", 2, 2, -0.1, 2.5),
            ("main", "a06", 4, 6, -0.2, 0.3),     # tanaman butuh cahaya, semua saling berhubungan
            ("main", "a10", 3, 4, -0.2, 0.3),     # alam butuh keseimbangan
            ("main", "a11", 1, 1, -0.2, 0.3),     # hewan-hewan keluar
            ("main", "a12", 2, 4, -0.2, 0.3),     # jaga lingkungan, jangan buang sampah, sayangi pohon
            ("cta", "a12", 6, 6, -0.2, 2.6),      # "Sampai jumpa!" + logo + subscribe
        ],
    ),
}
