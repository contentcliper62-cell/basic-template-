# Dunia Robot Cilik - Episode 1: Kristal Energi yang Hilang
# Speaker: N=Narator, B=Bimo, L=Lumo, T=Tiko, Z=Zetta, P=Pipo
# Each line: (speaker, text, opts). opts keys: sfx, act, pre (pause before, seconds)

VOICES = {
    "N": ("XrExE9yKIg1WjnnlVkGX", 0),
    "B": ("TX3LPaxmHKxFdv7VOQHJ", 3),
    "L": ("IKne3meq5aSn9XLyUdCD", 4),
    "T": ("N2lVS1w4EtoT3dr4eOWO", 5),
    "Z": ("EXAVITQu4vr4xnSDxMaL", 3),
    "P": ("pFZP5JQG7iQjIQuC4Bku", 6),
}

SCENES = [
    dict(id="s01", title="Pagi Ceria di RoboLand", bg="city_day", music="happy", kind="aerial", chars=[],
         lines=[
             ("N", "Di sebuah kota yang sangat indah bernama RoboLand, hiduplah empat robot sahabat yang selalu siap menghadapi petualangan!", {}),
             ("N", "Mereka adalah Bimo, Lumo, Tiko, dan Zetta!", {"act": "intro"}),
         ]),
    dict(id="s02", title="Empat Sahabat Berkumpul", bg="hq", music="happy", chars=["bimo", "lumo", "tiko", "zetta"],
         lines=[
             ("B", "Selamat pagi, teman-teman!", {}),
             ("L", "Hari ini sepertinya akan menjadi hari yang luar biasa!", {}),
             ("T", "Aku sudah siap! Eh, ada yang punya baterai cadangan?", {}),
             ("Z", "Hahaha! Tiko, bateraimu masih penuh!", {}),
             ("T", "Oh iya! Hehehe.", {}),
             ("L", "Eh... kenapa lampunya berkedip-kedip?", {"act": "flicker", "sfx": "flicker"}),
         ]),
    dict(id="s03", title="Kota Padam", bg="hq", music="mystery", dark=0.75, chars=["bimo", "lumo", "tiko", "zetta"],
         lines=[
             ("N", "Tiba-tiba, semua lampu di RoboLand padam. Mesin-mesin berhenti bekerja.", {"sfx": "powerdown", "act": "blackout"}),
             ("T", "Waduh! Kok bisa begitu?", {}),
             ("Z", "Lihat layar itu! Kristal Energi... hilang!", {"act": "alarm", "sfx": "alarm"}),
             ("B", "Kristal Energi adalah sumber tenaga seluruh kota. Kita harus menemukannya!", {"act": "alarm"}),
             ("B", "Tenang teman-teman, kita pasti bisa!", {}),
         ]),
    dict(id="s04", title="Menara Energi", bg="crystal_room", music="mystery", chars=["bimo", "lumo", "tiko", "zetta"], fx="dust",
         lines=[
             ("N", "Keempat sahabat segera berlari ke Menara Energi, tempat Kristal Energi biasanya bersinar.", {"act": "enter"}),
             ("Z", "Ayo kita cari tahu bersama! Lihat, ada jejak kaki kecil di lantai.", {}),
             ("L", "Dan ada debu yang berkilau! Ini serbuk cahaya dari Kristal Energi.", {}),
             ("Z", "Kristal Energi itu seperti baterai raksasa. Ia menyimpan energi, lalu mengalirkannya ke seluruh kota lewat kabel.", {"act": "fact"}),
             ("T", "Jadi kalau kristalnya hilang, kota jadi seperti mainan yang kehabisan baterai?", {}),
             ("Z", "Tepat sekali, Tiko!", {}),
         ]),
    dict(id="s05", title="Taman RoboLand", bg="park", music="happy", chars=["bimo", "lumo", "tiko", "zetta"], fx="trail",
         lines=[
             ("N", "Mereka mengikuti jejak serbuk cahaya melewati Taman RoboLand.", {"act": "enter"}),
             ("L", "Aku punya ide luar biasa! Detektor Cahaya! Alat ini akan berbunyi kalau dekat dengan serbuk kristal.", {"act": "detector", "sfx": "gadget"}),
             ("T", "Biar aku yang pegang! Aku jalan di depan, ya!", {"act": "detector"}),
             ("T", "Waaah! Byuuur!", {"act": "splash", "sfx": "splash", "pre": 0.2}),
             ("T", "Waduh! Kok bisa ada kolam di sini?", {"act": "wet"}),
             ("Z", "Hihihi. Tiko, kamu tidak apa-apa? Untung tubuh kita tahan air.", {"act": "wet"}),
             ("B", "Ayo, jejaknya mengarah ke Hutan Kabel!", {}),
         ]),
    dict(id="s06", title="Gua di Hutan Kabel", bg="forest", music="mystery", chars=["bimo", "lumo", "tiko", "zetta"], fx="trail",
         lines=[
             ("N", "Di ujung Hutan Kabel, ada sebuah gua yang gelap.", {"act": "enter"}),
             ("L", "Detektornya berbunyi semakin cepat! Kristalnya pasti ada di dalam!", {"act": "detector_fast", "sfx": "beepfast"}),
             ("B", "Ayo cepat, aku masuk duluan!", {"act": "rush"}),
             ("B", "Aduh! Kepalaku terbentur batu.", {"act": "bonk", "sfx": "bonk", "pre": 0.1}),
             ("Z", "Bimo, jangan terburu-buru. Di tempat gelap, kita harus berjalan pelan dan saling menjaga.", {}),
             ("B", "Kamu benar, Zetta. Ayo kita masuk bersama-sama.", {}),
             ("N", "Mereka menyalakan lampu di tubuh mereka, lalu berjalan pelan-pelan ke dalam gua.", {"act": "glow"}),
         ]),
    dict(id="s07", title="Bayangan Raksasa", bg="cave", music="mystery", dark=0.35, chars=["bimo", "lumo", "tiko", "zetta"],
         lines=[
             ("N", "Tiba-tiba, sebuah bayangan raksasa muncul di dinding gua!", {"act": "shadow", "sfx": "rumble"}),
             ("T", "Huwaaa! Monster! Ada monster besar!", {"act": "shadow_scared"}),
             ("Z", "Tunggu dulu. Ayo kita cari tahu bersama. Bayangan bisa terlihat sangat besar kalau bendanya dekat dengan sumber cahaya.", {"act": "shadow"}),
             ("L", "Benar! Semakin dekat benda ke lampu, semakin besar bayangannya!", {"act": "shadow_shrink"}),
             ("N", "Dan ternyata... bayangan itu milik sebuah robot kecil.", {"act": "pipo_in", "sfx": "reveal"}),
             ("P", "Ma... maaf. Namaku Pipo.", {"act": "pipo"}),
         ]),
    dict(id="s08", title="Pipo yang Jujur", bg="cave", music="soft", dark=0.25, chars=["bimo", "lumo", "tiko", "zetta"], pipo=True, crystal=True,
         lines=[
             ("B", "Halo Pipo. Apakah kamu yang mengambil Kristal Energi?", {}),
             ("P", "Iya... aku yang mengambilnya. Rumahku di gua ini gelap sekali. Aku takut gelap, jadi aku ingin punya cahaya.", {}),
             ("P", "Tapi aku tidak tahu kalau seluruh kota jadi padam. Maafkan aku.", {}),
             ("Z", "Terima kasih sudah jujur, Pipo. Berkata jujur itu perbuatan yang berani.", {}),
             ("T", "Iya! Lebih berani daripada aku tadi, hehehe.", {}),
         ]),
    dict(id="s09", title="Lampu Tenaga Surya", bg="hill", music="happy", chars=["bimo", "lumo", "tiko", "zetta"], pipo=True,
         lines=[
             ("L", "Aku punya ide luar biasa! Kita buatkan Pipo lampu tenaga surya!", {"act": "enter"}),
             ("T", "Lampu tenaga surya? Lampu yang makan matahari?", {}),
             ("Z", "Hampir benar! Panel surya menangkap cahaya matahari di siang hari, lalu menyimpannya di baterai. Malam harinya, lampu bisa menyala.", {"act": "fact_solar"}),
             ("B", "Ayo semua, kita bekerja sama! Tenang teman-teman, kita pasti bisa!", {}),
             ("N", "Bimo menyusun rencana, Lumo merakit alat, Zetta memasang panel surya, dan Tiko... membantu memegang obeng!", {"act": "build", "sfx": "build"}),
             ("T", "Obeng siap! Eh, ini obeng atau sendok?", {"act": "build"}),
             ("P", "Wah! Lampunya menyala! Terang sekali! Terima kasih, teman-teman!", {"act": "lamp_on", "sfx": "ding"}),
         ]),
    dict(id="s10", title="RoboLand Bersinar Lagi", bg="city_night", music="happy", chars=["bimo", "lumo", "tiko", "zetta"], pipo=True,
         lines=[
             ("N", "Pipo mengembalikan Kristal Energi ke Menara Energi. Dan... RoboLand kembali bersinar!", {"act": "lights_on", "sfx": "powerup"}),
             ("B", "Hore! Kita berhasil!", {"act": "cheer", "sfx": "cheer"}),
             ("L", "Ini benar-benar hari yang luar biasa!", {"act": "cheer"}),
             ("P", "Bolehkah aku jadi teman kalian?", {}),
             ("Z", "Tentu saja, Pipo! Selamat datang di tim!", {"act": "cheer"}),
             ("T", "Asyik, teman baru! Eh, Pipo, kamu punya baterai cadangan?", {}),
             ("N", "Hahaha!", {"act": "cheer", "sfx": "laugh", "pre": 0.1}),
         ]),
    dict(id="s11", title="Pesan Moral", bg="city_night", music="soft", kind="moral", chars=["bimo", "lumo", "tiko", "zetta"], pipo=True,
         lines=[
             ("N", "Teman-teman, hari ini kita belajar bahwa kerja sama membuat masalah besar jadi lebih mudah.", {"card": "Kerja sama membuat masalah besar jadi lebih mudah"}),
             ("N", "Berkata jujur itu berani, dan tidak mudah menyerah membawa kita pada keberhasilan.", {"card": "Jujur itu berani & jangan mudah menyerah"}),
             ("N", "Kita juga belajar bahwa cahaya matahari bisa diubah menjadi energi listrik!", {"card": "Cahaya matahari bisa menjadi energi listrik"}),
             ("B", "Sampai jumpa di petualangan berikutnya!", {"act": "cheer"}),
             ("N", "Dunia Robot Cilik. Belajar, Bermain, dan Bertualang Bersama Robot Cilik!", {"act": "outro"}),
         ]),
]


def all_lines():
    k = 0
    for s in SCENES:
        for (sp, text, opts) in s["lines"]:
            k += 1
            yield f"l{k:03d}", s["id"], sp, text, opts


if __name__ == "__main__":
    import json
    out = [[lid, sp, VOICES[sp][0], text] for lid, sid, sp, text, o in all_lines()]
    print(len(out), sum(len(x[3]) for x in out))
    json.dump(out, open("tts_jobs.json", "w"), ensure_ascii=False)
