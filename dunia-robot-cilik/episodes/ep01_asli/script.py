# Dunia Robot Cilik - Episode 1 (naskah asli pemilik channel), dikerjakan per adegan.
# Pembicara: N=Narator, B=Bimo, L=Lumo, T=Tiko, Z=Zetta, P=Pipo, S=Semua
# Arahan per dialog (dict):
#   cam  : "wide" | "close:<robot>" | "medium:<robot>" | "two:<robot>,<robot>"
#   act  : {robot: aksi} atau {"all": aksi}. Aksi: kaget, scan, pikir, lucu, tawa, maju,
#          alat, tablet, bekal, lompat, keluar
#   fx   : daftar efek adegan: flicker, zzz
#   sfx  : efek suara di awal dialog
#   pre  : jeda sebelum dialog (detik), hold: jeda tambahan setelah dialog

# Suara lokal (Piper, gratis): (naik nada dalam semitone, kecepatan bicara)
VOICES = {
    "N": (0, 1.05),
    "B": (3, 0.95),
    "L": (4, 0.92),
    "T": (5, 0.88),
    "Z": (3, 1.0),
    "P": (6, 0.95),
}

SCENES = [
    dict(id="a03", title="Adegan 3 - Kristal Energi Bermasalah", bg="city_day", grade="dusk",
         music="mystery", lead=2.0, intro_sfx="beep3",
         cast=["bimo", "lumo", "tiko", "zetta"],
         lines=[
             ("N", "Tiba-tiba, sesuatu yang aneh terjadi di RoboLand. Lampu-lampu kota mulai berkedip, dan mesin-mesin berhenti bekerja!",
              dict(cam="wide", fx=["flicker"], sfx="powerdown")),
             ("B", "Eh! Apa yang terjadi?", dict(cam="close:bimo", act={"bimo": "kaget"}, sfx="kaget")),
             ("L", "Tunggu! Sensor energiku mendeteksi sesuatu yang tidak beres!",
              dict(cam="close:lumo", act={"lumo": "scan"}, sfx="scan")),
             ("Z", "Sepertinya sumber energi utama kota mengalami gangguan.",
              dict(cam="medium:zetta", act={"zetta": "pikir"})),
             ("T", "Jangan-jangan listriknya sedang tidur!", dict(cam="close:tiko", act={"tiko": "lucu"}, fx=["zzz"])),
             ("L", "Hahaha! Bukan begitu, Tiko. Kristal Energi kita sedang tidak stabil!",
              dict(cam="two:lumo,tiko", act={"lumo": "tawa"})),
             ("B", "Kalau begitu, kita harus segera mencari tahu apa yang terjadi!",
              dict(cam="wide", act={"bimo": "maju"}, hold=0.6)),
         ]),
    dict(id="a04", title="Adegan 4 - Misi Penyelamatan RoboLand", bg="hq", grade=None,
         music="happy", lead=1.0, hologram=True,
         cast=["bimo", "lumo", "tiko", "zetta"],
         lines=[
             ("N", "Di dalam Robot HQ, sebuah layar hologram menampilkan kondisi Kristal Energi.",
              dict(cam="wide", sfx="holo", pre=0.6)),
             ("B", "Teman-teman, RoboLand membutuhkan bantuan kita!", dict(cam="medium:bimo", act={"bimo": "maju"})),
             ("L", "Aku akan membawa alat pemindai energi.", dict(cam="close:lumo", act={"lumo": "alat"}, sfx="gadget")),
             ("Z", "Aku akan menganalisis semua petunjuk yang kita temukan.",
              dict(cam="close:zetta", act={"zetta": "tablet"}, sfx="holo_small")),
             ("T", "Dan aku akan membawa bekal!", dict(cam="close:tiko", act={"tiko": "bekal"}, sfx="pop")),
             ("B", "Hahaha! Baiklah, Tiko. Tapi jangan lupa membawa semangat juga!",
              dict(cam="two:bimo,tiko", act={"bimo": "tawa"})),
             ("S", "Siap!", dict(cam="wide", act={"all": "lompat"}, sfx="boing", pre=0.3)),
             ("B", "Tim RoboLand, ayo berangkat!", dict(cam="wide", act={"all": "keluar"}, sfx="whoosh_late", hold=2.4)),
         ]),
]
