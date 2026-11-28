# Dunia Robot Cilik - Episode 2: Penemuan Kendaraan Terbang (naskah pemilik channel)
# Format sama dengan episodes/ep01_asli/script.py, ditambah:
#   flyer : kendaraan ROBO FLYER X1 di adegan. mode "dibangun" | "parkir" | "naik" (robot duduk di dalam)
#           x, ground (posisi kaki landasan), scale, riders, dan keadaan awal (dx, dy, ang, eng, wob, bob, build)
#   fly   : (di dialog) ubah keadaan kendaraan: dx, dy, ang, s, eng (api mesin 0..1), wob (goyang),
#           bob (naik-turun), build (0..1 dibangun), dur (detik), at (mulai pada bagian dialog 0..1)
#   cam   : "close:<robot>" juga bekerja saat robot duduk; "medium:flyer" = fokus ke kendaraan
#   card  : kartu pesan moral; logo: logo + slogan di akhir; blueprint: hologram rancangan kendaraan
TITLE = "Penemuan Kendaraan Terbang"

VOICES = {"N": (0, 1.05), "B": (3, 0.95), "L": (4, 0.92), "T": (5, 0.88), "Z": (3, 1.0), "P": (6, 0.95)}

ALL4 = ["bimo", "lumo", "tiko", "zetta"]
SPREAD = [0.1, 0.26, 0.74, 0.9]
PARKIR = dict(mode="parkir", x=960, ground=905, scale=0.86)
NAIK = dict(mode="naik", riders=ALL4)

SCENES = [
    dict(id="a01", title="Adegan 1 - Pagi di Robot HQ", bg="hq", music="happy", lead=1.0, cast=ALL4, lines=[
        ("N", "Setelah petualangan seru menyelamatkan RoboLand, empat robot sahabat kembali berkumpul di markas mereka. Namun, hari ini Lumo mempunyai sebuah ide yang sangat istimewa!",
         dict(cam="wide", act={"lumo": "kerja"})),
        ("B", "Selamat pagi, semuanya!", dict(cam="medium:bimo", act={"bimo": "maju"})),
        ("T", "Pagi! Hari ini kita mau melakukan apa?", dict(cam="close:tiko", act={"tiko": "lucu"})),
        ("Z", "Sepertinya Lumo sedang sibuk dengan sesuatu.", dict(cam="two:lumo,zetta", act={"zetta": "pikir", "lumo": "kerja"})),
        ("L", "Benar! Aku sedang mempersiapkan penemuan terbesar dalam hidupku!", dict(cam="close:lumo", act={"lumo": "ide"}, sfx="ide", hold=0.6)),
    ]),
    dict(id="a02", title="Adegan 2 - Ide Besar Lumo", bg="hq", music="happy", lead=0.8, cast=ALL4, blueprint=True, lines=[
        ("L", "Teman-teman! Aku punya ide! Bagaimana kalau kita membuat kendaraan yang bisa terbang?", dict(cam="close:lumo", act={"lumo": "ide"}, sfx="ide")),
        ("B", "Kendaraan terbang? Wah, itu ide yang hebat!", dict(cam="medium:bimo", act={"bimo": "kagum"})),
        ("T", "Apakah bisa terbang sampai ke awan?", dict(cam="close:tiko", act={"tiko": "mimpi_awan"}, sfx="pop")),
        ("Z", "Kita bisa menjelajahi seluruh RoboLand dari udara!", dict(cam="close:zetta", act={"zetta": "kagum"}, sfx="sparkle")),
        ("L", "Tepat sekali! Aku akan membuat ROBO FLYER X1!", dict(cam="wide", act={"lumo": "maju"}, blueprint=True, sfx="holo")),
        ("S", "Waaaah!", dict(cam="wide", act={"all": "lompat"}, sfx="taraa", hold=0.8)),
    ]),
    dict(id="a03", title="Adegan 3 - Memulai Pembuatan Kendaraan", bg="hq", music="happy", lead=0.8, cast=ALL4, pos=SPREAD,
         intro_sfx="tools", flyer=dict(PARKIR, mode="dibangun", build=0.12), lines=[
        ("N", "Tanpa membuang waktu, mereka mulai mengerjakan kendaraan terbang impian mereka.",
         dict(cam="wide", act={"all": "kerja"}, fx=["percikan"], fly=dict(build=0.35, dur=4))),
        ("L", "Aku bertugas memasang sistem energi!", dict(cam="close:lumo", act={"lumo": "kerja"}, fly=dict(build=0.5, dur=2))),
        ("B", "Aku akan membantu memasang bagian sayap.", dict(cam="close:bimo", act={"bimo": "kerja"}, fly=dict(build=0.62, dur=2))),
        ("Z", "Aku akan memeriksa sistem navigasinya.", dict(cam="close:zetta", act={"zetta": "tablet"}, sfx="holo_small", fly=dict(build=0.72, dur=2))),
        ("T", "Kalau begitu, aku bagian apa?", dict(cam="close:tiko", act={"tiko": "pikir"})),
        ("B", "Kamu membantu membawa perlengkapan, Tiko!", dict(cam="medium:bimo", act={"bimo": "tunjuk"})),
        ("T", "Siap! Aku robot pengantar perlengkapan!", dict(cam="wide", act={"tiko": "bawa", "lumo": "kerja", "bimo": "kerja"}, sfx="tools",
                                                          fly=dict(build=0.9, dur=3), hold=1.6)),
    ]),
    dict(id="a04", title="Adegan 4 - Kendaraan Selesai Dibuat", bg="hq", music="happy", lead=0.8, cast=ALL4, pos=SPREAD,
         flyer=dict(PARKIR), reveal=True, lines=[
        ("L", "Teman-teman! Lihatlah! ROBO FLYER X1 sudah selesai!", dict(cam="wide", act={"lumo": "kagum"}, reveal=True, sfx="taraa")),
        ("T", "Waaaah! Keren sekali!", dict(cam="close:tiko", act={"tiko": "lompat"})),
        ("Z", "Desainnya sangat bagus, Lumo.", dict(cam="medium:zetta", act={"zetta": "kagum"})),
        ("B", "Sekarang kita tinggal mengujinya.", dict(cam="medium:bimo", act={"bimo": "maju"})),
        ("L", "Benar! Mari kita lakukan pengujian pertama!", dict(cam="close:lumo", act={"lumo": "ide"}, sfx="ide")),
        ("T", "Aku mau duduk paling depan!", dict(cam="close:tiko", act={"tiko": "lucu"}, hold=0.8)),
    ]),
    dict(id="a05", title="Adegan 5 - Percobaan Pertama", bg="city_day", music="happy", lead=1.6, cast=ALL4, intro_sfx="mesin", ambient="mesin",
         flyer=dict(NAIK, x=960, ground=1000, scale=1.25), lines=[
        ("L", "Sistem energi aktif!", dict(cam="close:lumo", fly=dict(eng=1.0, dur=0.8))),
        ("Z", "Navigasi aktif!", dict(cam="close:zetta")),
        ("B", "Semua siap?", dict(cam="close:bimo")),
        ("S", "Siap!", dict(cam="medium:flyer", act={"all": "lompat"}, sfx="boing")),
        ("T", "Woooow! Kita terbang!", dict(cam="wide", act={"tiko": "kagum"}, sfx="wuush", pre=1.2, fly=dict(dy=-280, dur=1.8, at=-0.6))),
        ("B", "Lumo! Kenapa kendaraannya berputar?", dict(cam="wide", fly=dict(ang=25, wob=6, dur=2.0))),
        ("L", "Eh? Tunggu! Sistem keseimbangannya belum stabil!", dict(cam="medium:flyer", fly=dict(ang=-20, wob=10, dur=1.5), hold=0.5)),
    ]),
    dict(id="a06", title="Adegan 6 - Tiko Terbang Berputar", bg="city_day", music="happy", lead=0.8, cast=ALL4, ambient="mesin",
         flyer=dict(NAIK, x=960, ground=1000, scale=1.25, dy=-280, ang=-20, wob=10, eng=1.0), lines=[
        ("T", "Waduuuh! Kenapa aku jadi pusing?", dict(cam="wide", act={"tiko": "pusing"}, sfx="pusing", fly=dict(ang=380, wob=12, dur=3.5))),
        ("Z", "Lumo, kita perlu menstabilkan kendaraan!", dict(cam="wide", act={"tiko": "pusing"}, fly=dict(ang=740, dur=3.5))),
        ("L", "Aku sedang mencoba memperbaiki pengatur keseimbangannya!", dict(cam="wide", act={"tiko": "pusing"}, fly=dict(ang=1080, wob=4, dur=3.5))),
        ("B", "Tenang semuanya! Kita hentikan pengujian dulu.", dict(cam="wide", fly=dict(dy=0, wob=0, eng=0.3, dur=3.0, at=0.2))),
        ("T", "Huh... ternyata terbang juga bisa membuat kepala pusing!", dict(cam="close:tiko", act={"tiko": "pusing"}, pre=0.8, fly=dict(eng=0.0, dur=1.0))),
        ("S", "Hahahaha!", dict(cam="medium:flyer", act={"all": "tawa"}, sfx="tawa_semua", hold=0.8)),
    ]),
    dict(id="a07", title="Adegan 7 - Mencari Kesalahan", bg="city_day", music="soft", lead=0.8, cast=ALL4, pos=SPREAD, flyer=dict(PARKIR), lines=[
        ("N", "Lumo merasa sedikit kecewa. Kendaraan yang sudah dibuat dengan susah payah ternyata belum bekerja dengan sempurna.",
         dict(cam="medium:lumo", act={"lumo": "sedih"}, sfx="sedih")),
        ("L", "Aduh! Kenapa penemuanku belum berhasil?", dict(cam="close:lumo", act={"lumo": "sedih"})),
        ("Z", "Jangan sedih, Lumo. Setiap penemuan membutuhkan percobaan.", dict(cam="two:lumo,zetta", act={"zetta": "maju"})),
        ("B", "Benar! Kita bisa memperbaikinya bersama-sama.", dict(cam="two:bimo,lumo", act={"bimo": "maju"})),
        ("T", "Aku juga siap membantu! Tapi kali ini aku mau duduk dengan nyaman!", dict(cam="close:tiko", act={"tiko": "lucu"})),
        ("L", "Terima kasih, teman-teman. Ayo kita periksa kembali!", dict(cam="wide", act={"lumo": "lompat"}, hold=0.6)),
    ]),
    dict(id="a08", title="Adegan 8 - Menemukan Solusi", bg="city_day", music="happy", lead=0.8, cast=ALL4, pos=SPREAD, flyer=dict(PARKIR), lines=[
        ("Z", "Aku menemukan sesuatu! Sistem keseimbangannya belum bekerja dengan baik.", dict(cam="close:zetta", act={"zetta": "tablet"}, sfx="holo_small")),
        ("L", "Wah! Benar juga! Kita harus memperbaiki pengatur keseimbangannya.", dict(cam="close:lumo", act={"lumo": "ide"}, sfx="ide")),
        ("B", "Aku akan membantu memeriksa bagian sayap.", dict(cam="medium:bimo", act={"bimo": "kerja"})),
        ("T", "Aku akan memastikan semua perlengkapan tersedia!", dict(cam="close:tiko", act={"tiko": "bawa"})),
        ("L", "Hebat! Sekarang kita kerjakan bersama-sama!", dict(cam="wide", act={"lumo": "lompat"})),
        ("N", "Mereka pun kembali bekerja dengan semangat. Kali ini setiap robot memberikan kemampuan terbaiknya.",
         dict(cam="wide", act={"bimo": "kerja", "lumo": "kerja", "zetta": "kerja", "tiko": "bawa"}, fx=["percikan"], sfx="tools", hold=1.0)),
    ]),
    dict(id="a09", title="Adegan 9 - ROBO FLYER X1 Diperbaiki", bg="city_day", music="happy", lead=0.8, cast=ALL4, pos=SPREAD, flyer=dict(PARKIR), lines=[
        ("L", "Sistem keseimbangan sudah diperbaiki!", dict(cam="close:lumo", act={"lumo": "cek"}, sfx="cek")),
        ("Z", "Navigasi sudah stabil!", dict(cam="close:zetta", act={"zetta": "cek"}, sfx="cek")),
        ("B", "Semua bagian siap!", dict(cam="close:bimo", act={"bimo": "cek"}, sfx="cek")),
        ("T", "Dan bekal sudah tersedia!", dict(cam="close:tiko", act={"tiko": "bekal"}, sfx="pop")),
        ("L", "Hahaha! Baiklah, Tiko. Kali ini kita coba lagi!", dict(cam="two:lumo,tiko", act={"lumo": "tawa"})),
        ("B", "Tim RoboLand, bersiap untuk penerbangan!", dict(cam="wide", act={"all": "lompat"}, sfx="boing", hold=1.0)),
    ]),
    dict(id="a10", title="Adegan 10 - Penerbangan Pertama Berhasil", bg="aerial", music="happy", lead=1.8, cast=ALL4, intro_sfx="wuush", ambient="mesin",
         efek=["awan"], awan_speed=380, flyer=dict(NAIK, x=900, ground=900, scale=1.05, eng=1.0, bob=18), lines=[
        ("T", "Waaaah! Kita berhasil!", dict(cam="close:tiko", act={"tiko": "kagum"})),
        ("B", "Lumo, penemuanmu luar biasa!", dict(cam="close:bimo")),
        ("L", "Kita berhasil karena semua saling membantu!", dict(cam="close:lumo", act={"lumo": "kagum"})),
        ("Z", "Lihat! Dari sini RoboLand terlihat sangat indah!", dict(cam="close:zetta", act={"zetta": "kagum"}, sfx="sparkle")),
        ("N", "Akhirnya ROBO FLYER X1 berhasil terbang dengan sempurna. Keempat sahabat menikmati pemandangan kota dari langit.",
         dict(cam="wide", fly=dict(dx=160, dy=-60, dur=6), hold=0.8)),
    ]),
    dict(id="a11", title="Adegan 11 - Petualangan Baru dari Udara", bg="hill", music="happy", lead=0.8, cast=ALL4, ambient="mesin",
         efek=["awan"], awan_speed=300, flyer=dict(NAIK, x=820, ground=760, scale=0.95, eng=1.0, bob=15), lines=[
        ("B", "Teman-teman, lihat ke arah sana!", dict(cam="close:bimo", act={"bimo": "kagum"})),
        ("Z", "Ada hutan yang sangat luas!", dict(cam="close:zetta", act={"zetta": "kagum"}, sfx="sparkle")),
        ("T", "Dan ada sungai yang berkilau!", dict(cam="close:tiko", act={"tiko": "kagum"})),
        ("L", "Dengan kendaraan ini, kita bisa menjelajahi tempat-tempat baru!", dict(cam="close:lumo")),
        ("B", "Ini baru awal petualangan kita!", dict(cam="medium:flyer", act={"all": "lompat"})),
        ("N", "Keempat sahabat kini memiliki kendaraan baru yang akan membawa mereka menuju petualangan yang lebih seru.",
         dict(cam="wide", sfx="wuush", fly=dict(dx=1500, dy=-200, dur=4.5, at=0.35), hold=0.8)),
    ]),
    dict(id="a12", title="Adegan 12 - Penutup", bg="city_day", grade="dusk", music="soft", lead=0.8, cast=ALL4, pos=SPREAD, flyer=dict(PARKIR), lines=[
        ("N", "Hari ini Lumo belajar bahwa sebuah penemuan tidak harus langsung sempurna. Dengan kesabaran, keberanian mencoba, dan bantuan teman-teman, setiap masalah bisa diselesaikan.",
         dict(cam="wide", card="Penemuan tidak harus langsung sempurna. Sabar, berani mencoba, dan saling membantu!")),
        ("L", "Terima kasih sudah membantu!", dict(cam="close:lumo", act={"lumo": "kagum"})),
        ("T", "Aku mau terbang lagi!", dict(cam="close:tiko", act={"tiko": "lompat"})),
        ("Z", "Tentu saja, tetapi setelah kita beristirahat!", dict(cam="close:zetta")),
        ("B", "Sampai jumpa di petualangan berikutnya!", dict(cam="wide", act={"bimo": "maju"})),
        ("S", "Dadaaaah!", dict(cam="wide", act={"all": "lompat"}, sfx="dadah", logo=True, hold=3.5)),
    ]),
]

# YouTube Short (9:16) dengan hook: kendaraan berputar & Tiko pusing
SHORT = dict(
    hook=("KENDARAANNYA", "BERPUTAR-PUTAR?!"),
    bridge=("Kok bisa begitu?", "Yuk, lihat dari awal!"),
    cta=("Mereka berhasil terbang!", "Tonton episode lengkapnya!"),
    caption="Episode 2: Penemuan Kendaraan Terbang",
    segs=[
        ("hook", "a06", 1, 1, -0.1, 0.6),     # Tiko: "Waduuuh! Kenapa aku jadi pusing?"
        ("bridge", "a02", 5, 5, -0.1, 2.5),   # hologram rancangan, teks "Yuk, lihat dari awal!"
        ("main", "a02", 5, 6, -0.2, 0.5),     # "Aku akan membuat ROBO FLYER X1!" + "Waaaah!"
        ("main", "a04", 1, 2, -0.2, 0.3),     # TARAA! kendaraan selesai
        ("main", "a05", 4, 6, -0.2, 0.4),     # Siap! -> terbang -> mulai berputar
        ("main", "a06", 5, 6, -0.3, 0.5),     # Tiko pusing + semua tertawa
        ("main", "a10", 1, 3, -0.2, 0.3),     # terbang berhasil di atas kota
        ("cta", "a12", 6, 6, -0.2, 2.8),      # Dadaaah + logo + subscribe
    ],
)

# Short tambahan (pilih dengan SHORT=<nama>)
SHORTS = {
    # Hook: hasil kendaraan terbang yang keren -> proses membuatnya
    "bangun": dict(
        hook=("ROBOT CILIK BIKIN", "KENDARAAN TERBANG!"),
        bridge=("Bagaimana cara membuatnya?", "Yuk, lihat dari awal!"),
        cta=("Bisakah ROBO FLYER X1 terbang?", "Tonton episode lengkapnya!"),
        caption="Episode 2: Penemuan Kendaraan Terbang",
        segs=[
            ("hook", "a04", 2, 2, -0.3, 0.5),     # Tiko: "Waaaah! Keren sekali!" di depan kendaraan
            ("bridge", "a02", 1, 1, 0.0, 2.5),    # lampu ide Lumo
            ("main", "a02", 1, 1, -0.2, 0.3),     # "Aku punya ide! ... kendaraan yang bisa terbang?"
            ("main", "a02", 5, 6, -0.2, 0.5),     # hologram ROBO FLYER X1 + "Waaaah!"
            ("main", "a03", 2, 4, -0.2, 0.3),     # dibangun bertahap: energi, sayap, navigasi
            ("main", "a03", 7, 7, -0.2, 0.6),     # Tiko pengantar perlengkapan
            ("main", "a04", 1, 1, -0.2, 0.3),     # TARAA! selesai
            ("main", "a04", 6, 6, -0.2, 0.4),     # "Aku mau duduk paling depan!"
            ("cta", "a05", 4, 5, -0.2, 2.6),      # "Siap!" + lepas landas + subscribe
        ],
    ),
    # Hook: Lumo sedih karena gagal -> pantang menyerah dan berhasil
    "pantang": dict(
        hook=("PENEMUAN LUMO", "GAGAL?!"),
        bridge=("Apa yang terjadi?", "Yuk, lihat ceritanya!"),
        cta=("Jangan mudah menyerah!", "Tonton episode lengkapnya!"),
        caption="Episode 2: Penemuan Kendaraan Terbang",
        segs=[
            ("hook", "a07", 2, 2, -0.2, 0.6),     # Lumo: "Aduh! Kenapa penemuanku belum berhasil?"
            ("bridge", "a06", 1, 1, 0.0, 2.5),    # kendaraan berputar-putar
            ("main", "a06", 1, 1, -0.1, 0.4),     # Tiko pusing
            ("main", "a06", 4, 4, -0.2, 0.6),     # Bimo: hentikan pengujian, kendaraan turun
            ("main", "a07", 3, 4, -0.2, 0.4),     # Zetta & Bimo menghibur
            ("main", "a08", 2, 2, -0.2, 0.3),     # Lumo menemukan solusi (lampu ide)
            ("main", "a09", 1, 3, -0.2, 0.4),     # BERES! BERES! BERES!
            ("main", "a10", 3, 3, -0.2, 0.4),     # "Kita berhasil karena semua saling membantu!"
            ("cta", "a12", 6, 6, -0.2, 2.8),      # Dadaaah + logo + subscribe
        ],
    ),
}
