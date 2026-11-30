# Dunia Robot Cilik - Episode 4: Tiko dan Mesin Pembuat Bola (naskah pemilik channel)
# Aset baru (mesin.py): ROBO BALL MAKER dan bola warna-warni.
#   mesin=dict(x, ground, scale, on, mode)   mode: "mati" | "siap" | "produksi" | "permainan"
#   di dialog: mesin=dict(on=1, mode=.., tekan=0/1/2)  (berubah langsung)
#   bola=dict(rate=bola per detik, tumpuk=jumlah bola di tanah sejak awal, kumpul=0..1)
#   di dialog: bola=dict(rate=.., kumpul=.., dur=..)  (berubah perlahan)
#   keranjang=[x merah, x kuning, x biru];  sorot="petunjuk" (lingkari papan petunjuk);  petunjuk=True (panel petunjuk)
#   aksi baru: tekan (menekan tombol mesin), panik, pilah (memilah bola)
TITLE = "Tiko dan Mesin Pembuat Bola"

VOICES = {"N": (0, 1.05), "B": (3, 0.95), "L": (4, 0.92), "T": (5, 0.88), "Z": (3, 1.0), "P": (6, 0.95)}

ALL4 = ["bimo", "lumo", "tiko", "zetta"]
MESIN = dict(x=1600, ground=1030, scale=0.75)
POS4 = [0.08, 0.22, 0.36, 0.50]
KRJ = [1090, 1215, 1340]

SCENES = [
    dict(id="a01", title="Adegan 1 - Taman RoboLand yang Ceria", bg="park", music="happy", lead=1.2, cast=ALL4, ambient="taman", lines=[
        ("N", "Pada suatu pagi yang cerah di RoboLand, para robot kecil sedang bermain dengan gembira di Taman Robot. Bimo, Lumo, Tiko, dan Zetta juga sedang menikmati hari yang menyenangkan.",
         dict(cam="wide", act={"all": "masuk"})),
        ("B", "Wah, hari ini taman sangat ramai!", dict(cam="medium:bimo", act={"bimo": "kagum"})),
        ("Z", "Semua robot terlihat senang bermain.", dict(cam="close:zetta", act={"zetta": "kagum"})),
        ("T", "Aku juga ingin menemukan permainan yang seru!", dict(cam="close:tiko", act={"tiko": "lucu"}, hold=0.6)),
    ]),
    dict(id="a02", title="Adegan 2 - Tiko Menemukan Mesin Misterius", bg="park", music="mystery", lead=0.8, cast=["tiko"], pos=[0.42], ambient="taman",
         mesin=dict(MESIN, on=0, mode="mati"), lines=[
        ("N", "Ketika sedang berjalan-jalan, Tiko melihat sebuah mesin besar yang belum pernah ia lihat sebelumnya.", dict(cam="wide", act={"tiko": "masuk"})),
        ("T", "Eh? Mesin apa ini?", dict(cam="two:tiko,mesin", act={"tiko": "pikir"}, sfx="holo_small", mesin=dict(mode="siap"))),
        ("T", "Wah! Ada gambar bola warna-warni!", dict(cam="medium:mesin", act={"tiko": "kagum"}, sfx="sparkle")),
        ("T", "Mungkin mesin ini bisa membuat bola untuk bermain!", dict(cam="close:tiko", act={"tiko": "ide"}, sfx="ide", hold=0.6)),
    ]),
    dict(id="a03", title="Adegan 3 - Mesin Pembuat Bola", bg="park", music="mystery", lead=0.8, cast=["tiko"], pos=[0.42], ambient="taman",
         mesin=dict(MESIN, on=0, mode="siap"), lines=[
        ("T", "Wah! Ada tombol merah, kuning, dan biru!", dict(cam="medium:mesin", act={"tiko": "kagum"})),
        ("N", "Di bagian depan mesin terdapat sebuah petunjuk penggunaan. Namun, Tiko terlalu penasaran untuk membacanya terlebih dahulu.",
         dict(cam="two:tiko,mesin", sorot="petunjuk", act={"tiko": "lucu"})),
        ("T", "Kalau aku menekan tombol ini, pasti akan ada bola!", dict(cam="two:tiko,mesin", act={"tiko": "tekan"}, sfx="klik", mesin=dict(tekan=0, at=0.8))),
        ("T", "Waaaah! Mesinnya hidup!", dict(cam="wide", act={"tiko": "kaget"}, sfx="wuung", pre=0.6, mesin=dict(on=1, mode="siap"), hold=0.6)),
    ]),
    dict(id="a04", title="Adegan 4 - Bola Pertama Keluar", bg="park", music="happy", lead=0.8, cast=["tiko"], pos=[0.42], ambient="taman",
         mesin=dict(MESIN, on=1, mode="siap", tekan=0), bola=dict(rate=0.0), lines=[
        ("T", "Wah! Bola-bola warna-warni!", dict(cam="wide", act={"tiko": "kagum"}, sfx="popbanyak", bola=dict(rate=1.6, dur=0.5))),
        ("T", "Hahaha! Ini menyenangkan!", dict(cam="close:tiko", act={"tiko": "tawa"})),
        ("N", "Awalnya, hanya beberapa bola yang keluar. Tiko menganggap semuanya berjalan dengan baik.", dict(cam="wide", act={"tiko": "lucu"})),
        ("T", "Sepertinya aku harus mencoba tombol lainnya!", dict(cam="two:tiko,mesin", act={"tiko": "tekan"}, sfx="klik", mesin=dict(tekan=2, at=0.8), hold=0.6)),
    ]),
    dict(id="a05", title="Adegan 5 - Mesin Terus Menghasilkan Bola", bg="park", music="happy", lead=0.6, cast=["tiko"], pos=[0.42], ambient="taman",
         mesin=dict(MESIN, on=1, mode="produksi", tekan=2), bola=dict(rate=2.5, tumpuk=12), lines=[
        ("T", "Eh... kok semakin banyak?", dict(cam="medium:mesin", act={"tiko": "pikir"}, sfx="popbanyak", bola=dict(rate=6, dur=2))),
        ("T", "Woaaah! Bola-bolanya tidak berhenti!", dict(cam="wide", act={"tiko": "panik"}, sfx="popbanyak", bola=dict(rate=12, dur=1.5))),
        ("N", "Mesin itu ternyata berada dalam mode produksi otomatis. Bola-bola terus keluar dan memenuhi taman!", dict(cam="wide", act={"tiko": "panik"}, sfx="popbanyak")),
        ("T", "Oh tidak! Taman jadi penuh bola!", dict(cam="close:tiko", act={"tiko": "takut"}, hold=0.6)),
    ]),
    dict(id="a06", title="Adegan 6 - Bimo, Lumo, dan Zetta Datang", bg="park", music="happy", lead=0.6, cast=ALL4, pos=POS4, ambient="taman",
         mesin=dict(MESIN, on=1, mode="produksi"), bola=dict(rate=4, tumpuk=220), lines=[
        ("B", "Tiko! Apa yang terjadi di sini?", dict(cam="wide", act={"bimo": "masuk", "lumo": "masuk", "zetta": "masuk", "tiko": "panik"})),
        ("T", "Maaf, teman-teman! Aku mencoba mesin ini, tetapi bola-bolanya terus keluar!", dict(cam="close:tiko", act={"tiko": "sedih"})),
        ("L", "Mesin ini masih aktif dalam mode otomatis!", dict(cam="two:lumo,mesin", act={"lumo": "scan"}, sfx="scan")),
        ("Z", "Kita harus membantu menghentikannya dan mengamankan taman.", dict(cam="close:zetta", act={"zetta": "pikir"})),
        ("B", "Tenang, Tiko. Kita akan menyelesaikan masalah ini bersama-sama.", dict(cam="two:bimo,tiko", act={"bimo": "maju"}, hold=0.6)),
    ]),
    dict(id="a07", title="Adegan 7 - Membaca Petunjuk Mesin", bg="park", music="soft", lead=0.6, cast=ALL4, pos=POS4, ambient="taman",
         mesin=dict(MESIN, on=1, mode="produksi"), bola=dict(rate=3, tumpuk=300), lines=[
        ("L", "Teman-teman, kita harus membaca petunjuk mesin ini.", dict(cam="two:lumo,mesin", act={"lumo": "tunjuk"}, sorot="petunjuk")),
        ("Z", "Di sini tertulis bahwa mesin harus digunakan dalam mode permainan.", dict(cam="wide", act={"zetta": "tablet"}, petunjuk=True, sfx="holo_small")),
        ("B", "Jadi, mesin ini tidak boleh dibiarkan dalam mode produksi otomatis.", dict(cam="medium:bimo", act={"bimo": "pikir"}, petunjuk=True)),
        ("T", "Maaf, aku terlalu terburu-buru.", dict(cam="close:tiko", act={"tiko": "sedih"}, sfx="sedih")),
        ("Z", "Tidak apa-apa, Tiko. Yang penting kita belajar dari kesalahan.", dict(cam="two:tiko,zetta", act={"zetta": "maju"}, hold=0.6)),
    ]),
    dict(id="a08", title="Adegan 8 - Misi Menghentikan Mesin", bg="park", music="happy", lead=0.6, cast=ALL4, pos=POS4, ambient="taman",
         mesin=dict(MESIN, on=1, mode="produksi"), bola=dict(rate=3, tumpuk=360), lines=[
        ("B", "Kita bagi tugas agar semuanya lebih mudah!", dict(cam="medium:bimo", act={"bimo": "maju"})),
        ("L", "Aku akan memeriksa sistem mesin dan mencari tombol penghentian yang sesuai dengan petunjuk.", dict(cam="two:lumo,mesin", act={"lumo": "scan"}, sfx="scan")),
        ("Z", "Aku akan membantu mengarahkan bola-bola ke tempat penyimpanan.", dict(cam="close:zetta", act={"zetta": "tunjuk"})),
        ("B", "Aku akan membantu menjaga area taman agar tidak berantakan.", dict(cam="close:bimo", act={"bimo": "kerja"})),
        ("T", "Dan aku akan membantu mengumpulkan bola!", dict(cam="close:tiko", act={"tiko": "pilah"})),
        ("S", "Siap!", dict(cam="wide", act={"all": "lompat"}, sfx="boing", hold=0.6)),
    ]),
    dict(id="a09", title="Adegan 9 - Taman Dipenuhi Bola", bg="park", music="happy", lead=0.6, cast=ALL4, pos=POS4, ambient="taman",
         mesin=dict(MESIN, on=1, mode="produksi"), bola=dict(rate=1.5, tumpuk=380), keranjang=KRJ, lines=[
        ("N", "Keempat sahabat mulai bekerja sama. Mereka mengumpulkan bola-bola yang menggelinding dan memasukkannya ke dalam keranjang penyimpanan.",
         dict(cam="wide", act={"bimo": "kerja", "lumo": "kerja", "zetta": "pilah", "tiko": "pilah"}, bola=dict(kumpul=0.3, dur=7))),
        ("T", "Yang merah masuk keranjang merah! Yang kuning masuk keranjang kuning!", dict(cam="close:tiko", act={"tiko": "pilah"}, sfx="pop", bola=dict(kumpul=0.42, dur=3))),
        ("Z", "Bagus, Tiko! Kita bisa mengelompokkan bola berdasarkan warna.", dict(cam="two:tiko,zetta", act={"zetta": "kagum"}, bola=dict(kumpul=0.5, dur=3))),
        ("B", "Ayo, teman-teman! Sedikit lagi!", dict(cam="medium:bimo", act={"bimo": "lompat"}, bola=dict(kumpul=0.58, dur=2))),
        ("L", "Aku sudah menemukan pengaturan penghentian mesin sesuai petunjuk!", dict(cam="two:lumo,mesin", act={"lumo": "ide"}, sfx="ide", hold=0.6)),
    ]),
    dict(id="a10", title="Adegan 10 - Mesin Berhasil Dihentikan", bg="park", music="happy", lead=0.6, cast=ALL4, pos=POS4, ambient="taman",
         mesin=dict(MESIN, on=1, mode="produksi"), bola=dict(rate=1.5, tumpuk=160, kumpul=0.0), keranjang=KRJ, lines=[
        ("L", "Mode produksi otomatis berhasil dihentikan!", dict(cam="two:lumo,mesin", act={"lumo": "kerja"}, sfx="stop", bola=dict(rate=0, dur=1.0),
                                                                mesin=dict(mode="permainan", tekan=1, at=0.5))),
        ("T", "Hore! Bola-bolanya sudah berhenti keluar!", dict(cam="close:tiko", act={"tiko": "lompat"}, sfx="boing", pre=1.0, mesin=dict(on=0))),
        ("B", "Kerja bagus, Lumo!", dict(cam="two:bimo,lumo", act={"bimo": "kagum"})),
        ("Z", "Sekarang kita tinggal menyelesaikan pekerjaan kita.", dict(cam="close:zetta", act={"zetta": "maju"})),
        ("T", "Aku akan membantu sampai taman kembali rapi!", dict(cam="close:tiko", act={"tiko": "pilah"}, bola=dict(kumpul=0.3, dur=3), hold=0.6)),
    ]),
    dict(id="a11", title="Adegan 11 - Taman Kembali Rapi", bg="park", music="happy", lead=0.6, cast=ALL4, pos=POS4, ambient="taman",
         mesin=dict(MESIN, on=0, mode="permainan"), bola=dict(rate=0, tumpuk=110, kumpul=0.0), keranjang=KRJ, lines=[
        ("N", "Setelah mesin dihentikan, mereka menyelesaikan tugas bersama-sama. Bola-bola kembali tersusun rapi dan taman RoboLand kembali bersih.",
         dict(cam="wide", act={"bimo": "kerja", "lumo": "pilah", "zetta": "pilah", "tiko": "pilah"}, bola=dict(kumpul=1.0, dur=8), sfx="mekar")),
        ("B", "Terima kasih, teman-teman. Kita berhasil!", dict(cam="medium:bimo", act={"bimo": "kagum"})),
        ("L", "Mesinnya juga sudah berada dalam pengaturan yang benar.", dict(cam="two:lumo,mesin", act={"lumo": "cek"}, sfx="cek")),
        ("Z", "Taman kembali aman dan nyaman untuk bermain.", dict(cam="close:zetta", act={"zetta": "kagum"})),
        ("T", "Aku belajar sesuatu hari ini!", dict(cam="close:tiko", act={"tiko": "ide"}, sfx="ide")),
        ("B", "Apa yang kamu pelajari, Tiko?", dict(cam="two:bimo,tiko", act={"bimo": "pikir"})),
        ("T", "Kalau menemukan mesin baru, aku harus membaca petunjuknya terlebih dahulu!", dict(cam="close:tiko", act={"tiko": "maju"})),
        ("S", "Hahaha! Benar sekali!", dict(cam="wide", act={"all": "tawa"}, sfx="tawa_semua", hold=0.6)),
    ]),
    dict(id="a12", title="Adegan 12 - Pesan Moral dan Penutup", bg="park", music="soft", lead=0.8, cast=ALL4, pos=POS4, ambient="taman",
         mesin=dict(MESIN, on=0, mode="permainan"), keranjang=KRJ, bola=dict(rate=0, tumpuk=0, kumpul=1.0), lines=[
        ("N", "Petualangan hari ini mengajarkan kita untuk tidak terburu-buru. Sebelum menggunakan sesuatu, kita harus membaca petunjuk dan memahami cara menggunakannya.",
         dict(cam="wide", card="Jangan terburu-buru! Baca petunjuk sebelum menggunakan sesuatu.")),
        ("N", "Jika kita melakukan kesalahan, jangan takut untuk mengakuinya. Kita bisa memperbaiki kesalahan dengan belajar, bertanggung jawab, dan bekerja sama.",
         dict(cam="wide", card="Berani mengakui kesalahan, bertanggung jawab, dan bekerja sama!")),
        ("Z", "Jangan lupa membaca petunjuk sebelum menggunakan sesuatu!", dict(cam="close:zetta", act={"zetta": "tunjuk"})),
        ("L", "Belajar membuat kita semakin pintar!", dict(cam="close:lumo", act={"lumo": "ide"})),
        ("T", "Dan aku akan lebih hati-hati lain kali!", dict(cam="close:tiko", act={"tiko": "lucu"})),
        ("B", "Sampai jumpa di petualangan berikutnya!", dict(cam="wide", act={"bimo": "maju"})),
        ("S", "Dadaaaah!", dict(cam="wide", act={"all": "lompat"}, sfx="dadah", logo=True, hold=3.5)),
    ]),
]

# ---------------- YouTube Shorts (9:16) dengan hook kuat untuk CTR tinggi
CAP = "Episode 4: Tiko dan Mesin Pembuat Bola"
SHORT = dict(  # 1. kekacauan: taman penuh bola
    hook=("TAMAN JADI", "PENUH BOLA?!"),
    bridge=("Kok bisa begitu?", "Yuk, lihat dari awal!"),
    cta=("Bagaimana cara menghentikannya?", "Tonton episode lengkapnya!"),
    caption=CAP,
    segs=[
        ("hook", "a05", 2, 2, -0.2, 0.6),     # Tiko panik: "Bola-bolanya tidak berhenti!"
        ("bridge", "a02", 1, 1, 0.0, 2.5),    # Tiko berjalan di taman
        ("main", "a02", 2, 3, -0.2, 0.3),     # "Eh? Mesin apa ini?" / gambar bola
        ("main", "a03", 3, 4, -0.2, 0.5),     # KLIK! -> mesin hidup
        ("main", "a04", 1, 2, -0.2, 0.3),     # bola pertama + "Hahaha!"
        ("main", "a05", 4, 4, -0.2, 0.4),     # "Oh tidak! Taman jadi penuh bola!"
        ("cta", "a06", 1, 1, -0.2, 2.6),      # Bimo datang: "Tiko! Apa yang terjadi?" + subscribe
    ],
)
SHORTS = {
    "tombol": dict(  # 2. rasa penasaran: tombol yang tidak boleh ditekan
        hook=("JANGAN TEKAN", "TOMBOL INI!"),
        bridge=("Tiko tidak membaca petunjuk...", "Lihat apa yang terjadi!"),
        cta=("Selalu baca petunjuk, ya!", "Tonton episode lengkapnya!"),
        caption=CAP,
        segs=[
            ("hook", "a03", 3, 3, -0.2, 0.4),     # Tiko menekan tombol: KLIK!
            ("bridge", "a03", 2, 2, 0.0, 2.5),    # papan petunjuk disorot
            ("main", "a03", 4, 4, -0.2, 0.4),     # WUUUNG! mesin hidup
            ("main", "a04", 4, 4, -0.2, 0.3),     # mencoba tombol lainnya
            ("main", "a05", 1, 2, -0.2, 0.4),     # bola semakin banyak, tidak berhenti
            ("main", "a07", 2, 2, -0.2, 0.3),     # panel petunjuk: mode permainan
            ("main", "a07", 4, 5, -0.2, 0.3),     # "Maaf, aku terlalu terburu-buru" / belajar dari kesalahan
            ("cta", "a11", 7, 8, -0.2, 2.4),      # "harus membaca petunjuk!" + "Hahaha!" + subscribe
        ],
    ),
    "pilah": dict(  # 3. memuaskan & edukasi warna: membereskan ratusan bola
        hook=("AYO PILAH BOLA", "SESUAI WARNA!"),
        bridge=("Taman penuh ratusan bola!", "Bisakah mereka membereskannya?"),
        cta=("Kerja sama itu hebat!", "Tonton episode lengkapnya!"),
        caption=CAP,
        segs=[
            ("hook", "a09", 2, 2, -0.2, 0.5),     # Tiko: merah ke keranjang merah, kuning ke kuning
            ("bridge", "a06", 1, 1, 0.0, 2.5),    # taman penuh bola
            ("main", "a08", 6, 6, -0.2, 0.4),     # "Siap!"
            ("main", "a09", 3, 4, -0.2, 0.3),     # mengelompokkan berdasarkan warna, "Sedikit lagi!"
            ("main", "a10", 1, 2, -0.2, 0.3),     # mesin berhenti, "Hore!"
            ("main", "a11", 1, 1, -0.2, 0.3),     # taman kembali rapi
            ("cta", "a11", 8, 8, -0.2, 2.6),      # "Hahaha! Benar sekali!" + subscribe
        ],
    ),
}
