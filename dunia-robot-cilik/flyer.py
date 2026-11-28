"""ROBO FLYER X1: kendaraan terbang tim Dunia Robot Cilik (digambar dengan kode).

Tampak samping menghadap kanan. Dua lapisan:
  belakang : kursi, sayap energi, api mesin   (digambar sebelum robot)
  depan    : badan, garis kuning, hidung, lampu, kaki landasan, panel hologram
Robot duduk di antara keduanya (kursi dari belakang ke depan: bimo, zetta, lumo, tiko).
"""
import math
from PIL import Image, ImageDraw, ImageFilter
import engine as E

CW, CH = 1000, 470            # ukuran kanvas dasar
ANCHOR = (500, 455)           # titik bawah-tengah kaki landasan
SEATS = {"bimo": 235, "zetta": 405, "lumo": 575, "tiko": 745}   # posisi x kursi
SEAT_FEET = 330               # posisi kaki robot (tertutup badan)
ROBOT_H = 285                 # tinggi robot di kanvas
BLUE, BLUE2, YEL, WHITE = (40, 110, 230), (25, 70, 170), (255, 205, 40), (240, 244, 250)
_C = {}


def _glow(size, box, col, blur, fill=230):
    a = Image.new("L", size, 0); ImageDraw.Draw(a).ellipse(box, fill=fill)
    im = Image.new("RGBA", size, col + (0,)); im.putalpha(a.filter(ImageFilter.GaussianBlur(blur)))
    return im


def back_layer():
    if "back" in _C: return _C["back"]
    S = 2; im = Image.new("RGBA", (CW * S, CH * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for x in SEATS.values():  # sandaran kursi
        d.rounded_rectangle(((x - 70) * S, 150 * S, (x - 40) * S, 300 * S), 14 * S, fill=(30, 50, 110))
        d.rounded_rectangle(((x - 70) * S, 150 * S, (x - 40) * S, 175 * S), 10 * S, fill=YEL)
    _C["back"] = im.resize((CW, CH), Image.LANCZOS)
    return _C["back"]


def wing(pulse):
    """sayap energi (di belakang badan), pulse 0..1"""
    q = round(pulse, 1); key = ("wing", q)
    if key in _C: return _C[key]
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    a = int(120 + 100 * q)
    d.polygon([(110, 250), (250, 250), (150, 90), (60, 70)], fill=(90, 220, 255, a))          # sirip ekor
    d.polygon([(130, 240), (225, 240), (150, 120), (90, 105)], fill=(210, 250, 255, int(a * 0.7)))
    d.polygon([(390, 345), (640, 345), (470, 465), (300, 470)], fill=(90, 220, 255, a))       # sayap bawah
    d.polygon([(420, 350), (600, 350), (465, 440), (350, 445)], fill=(210, 250, 255, int(a * 0.6)))
    g = _glow((CW, CH), (20, 30, 700, 470), (90, 220, 255), 45, int(80 + 80 * q))
    _C[key] = Image.alpha_composite(g, im)
    return _C[key]


def flame(t, power):
    """api biru mesin di belakang (kiri)"""
    if power <= 0.02: return None
    ln = 90 + 60 * power + 18 * math.sin(t * 40)
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(140, 255), (140 - ln, 290), (140, 325)], fill=(120, 220, 255, int(200 * power)))
    d.polygon([(140, 272), (140 - ln * 0.6, 290), (140, 308)], fill=(235, 250, 255, int(230 * power)))
    g = _glow((CW, CH), (0, 200, 220, 380), (90, 200, 255), 35, int(200 * power))
    return Image.alpha_composite(g, im)


def front_layer():
    if "front" in _C: return _C["front"]
    S = 2; im = Image.new("RGBA", (CW * S, CH * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    s = lambda *p: [v * S for v in p]
    # kaki landasan
    for x in (320, 680):
        d.line(s(x, 360, x - 25, 440), fill=(150, 160, 175), width=10 * S)
    d.rounded_rectangle(s(230, 432, 790, 452), 10 * S, fill=(120, 130, 150))
    # badan
    d.rounded_rectangle(s(130, 225, 860, 385), 80 * S, fill=WHITE)
    d.rounded_rectangle(s(130, 300, 860, 385), 60 * S, fill=BLUE)
    d.rectangle(s(180, 300, 820, 330), fill=BLUE)
    d.rectangle(s(150, 288, 850, 306), fill=YEL)
    # hidung
    d.polygon(s(840, 228, 975, 300, 840, 385), fill=WHITE)
    d.polygon(s(840, 300, 975, 300, 840, 385), fill=BLUE2)
    d.ellipse(s(905, 282, 945, 318), fill=YEL)
    # mesin belakang
    d.rounded_rectangle(s(100, 245, 175, 335), 25 * S, fill=(90, 100, 120))
    d.rounded_rectangle(s(118, 262, 160, 318), 16 * S, fill=(40, 60, 90))
    # tulisan
    d.text((400 * S, 335 * S), "ROBO FLYER X1", font=E.font(34 * S), fill=(255, 255, 255))
    # kilau
    d.rounded_rectangle(s(200, 236, 760, 250), 7 * S, fill=(255, 255, 255))
    _C["front"] = im.resize((CW, CH), Image.LANCZOS)
    return _C["front"]


def lights(t, on):
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    if not on: return im
    blink = (t * 2) % 1 < 0.5
    for (x, y, c, b) in ((150, 238, (255, 70, 70), blink), (930, 300, (90, 255, 120), not blink), (205, 360, (255, 230, 90), True)):
        if b: im.alpha_composite(_glow((CW, CH), (x - 30, y - 30, x + 30, y + 30), c, 10, 255))
    return im


def holo_panel(t):
    if "holo" not in _C:
        p = Image.new("RGBA", (170, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
        d.rounded_rectangle((0, 0, 169, 109), 14, fill=(80, 210, 255, 110), outline=(170, 240, 255, 255), width=3)
        for i in range(4): d.line((18, 25 + i * 20, 150 - i * 20, 25 + i * 20), fill=(220, 250, 255, 220), width=4)
        _C["holo"] = p
    return _C["holo"]


def compose(t, riders, sprite_fn, build=1.0, engine=0.0, on=True, scale=1.0, ang=0.0, env=None, extra=None):
    """gambar kendaraan + robot di dalamnya.
    riders: daftar nama robot yang duduk; sprite_fn(name, h) -> RGBA;
    build: 0..1 (sebagian terbangun, sisanya garis biru hologram); engine: kekuatan api 0..1;
    env: {nama: (dy, skala)} gerak bicara; extra(canvas): fungsi menggambar tambahan (mis. bintang pusing).
    Hasil: (gambar_RGBA, posisi_kepala{nama: (x,y) relatif pusat gambar})"""
    can = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    if on:
        can.alpha_composite(wing(0.5 + 0.5 * math.sin(t * 3)))
        f = flame(t, engine)
        if f: can.alpha_composite(f)
    can.alpha_composite(back_layer())
    heads = {}
    for n in riders:
        dy, sc = (env or {}).get(n, (0, 1.0))
        sp = sprite_fn(n, int(ROBOT_H * sc))
        x = SEATS[n]; y = SEAT_FEET + dy
        can.alpha_composite(sp, (int(x - sp.width / 2), int(y - sp.height)))
        heads[n] = (x - CW / 2, y - sp.height - CH / 2)
    can.alpha_composite(front_layer()); can.alpha_composite(lights(t, on))
    if on:
        hp = holo_panel(t); can.alpha_composite(hp, (860, int(130 + 6 * math.sin(t * 2))))
    if build < 0.999:  # bagian yang belum jadi tampil sebagai garis hologram biru
        full = can; edge = full.split()[3].filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(5))
        ghost = Image.new("RGBA", (CW, CH), (110, 220, 255, 0)); ghost.putalpha(edge)
        m = Image.new("L", (CW, CH), 0); ImageDraw.Draw(m).rectangle((0, 0, int(CW * build), CH), fill=255)
        can = Image.composite(full, ghost, m)
    if extra: extra(can)
    if scale != 1.0:
        can = can.resize((max(1, int(CW * scale)), max(1, int(CH * scale))), Image.BILINEAR)
        heads = {k: (x * scale, y * scale) for k, (x, y) in heads.items()}
    if abs(ang) > 0.3:
        can = can.rotate(ang, resample=Image.BICUBIC, expand=True)
        a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
        heads = {k: (x * ca + y * sa, -x * sa + y * ca) for k, (x, y) in heads.items()}
    return can, heads


def center_from_ground(wx, wy, scale):
    """pusat kanvas di dunia bila kaki landasan menyentuh tanah di (wx, wy)"""
    return wx, wy - (ANCHOR[1] - CH / 2) * scale
