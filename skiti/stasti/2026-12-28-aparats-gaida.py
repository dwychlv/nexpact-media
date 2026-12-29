# Stāsts 2: "Aparāts gaida piecus gadus" (ugunsdrošība)
# Funkcija: aparātu apkopju grafiks (mazā katru gadu, lielā katru 5. gadu), atgādinājumi.
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dzinejs import *

RED, RED_L, RED_D = hx("C8322B"), hx("E24C40"), hx("97231D")

def bg_corner(ctx):
    poly(ctx, [(0, 0), (540, 0), (540, 1560), (0, 1660)], hx("2C2F34"))
    poly(ctx, [(540, 0), (W, 0), (W, 1660), (540, 1560)], hx("24272B"))
    poly(ctx, [(0, 1660), (540, 1560), (W, 1660), (W, H), (0, H)], hx("1A1C1F"))

def calendar(ctx, label):
    poly(ctx, [(95, 560), (415, 545), (425, 860), (105, 875)], hx("E8E6E0"))
    poly(ctx, [(95, 560), (415, 545), (417, 615), (97, 630)], hx("B23A2E"))
    ctx.select_font_face("Archivo Black"); ctx.set_font_size(74); ctx.set_source_rgb(*hx("1A1A1A"))
    e = ctx.text_extents(label)
    if e[4] > 250: ctx.set_font_size(74 * 250 / e[4]); e = ctx.text_extents(label)   # label stays inside the card
    ctx.move_to(260 - e[4] / 2 - e[0], 760 + e[3] / 2); ctx.show_text(label)

def extinguisher(ctx, t, info, mood="neutral", dust=0, web=0, clean=False):
    cx = 620
    # hose
    ctx.set_source_rgb(*hx("151515")); ctx.set_line_width(26)
    ctx.move_to(cx + 90, 720); ctx.curve_to(cx + 260, 760, cx + 250, 1100, cx + 190, 1250); ctx.stroke()
    # neck, valve, handle
    poly(ctx, [(cx - 60, 640), (cx + 60, 640), (cx + 70, 790), (cx - 70, 790)], hx("8A9096"))
    poly(ctx, [(cx - 120, 600), (cx + 130, 575), (cx + 135, 610), (cx - 115, 640)], hx("202020"))
    poly(ctx, oct_(cx - 110, 700, 48), WHITE); poly(ctx, oct_(cx - 110, 700, 36), hx("F4F4F0"))
    ang = -0.6 if mood in ("sad", "cry") else 0.5
    ctx.set_source_rgb(*hx("B23A2E")); ctx.set_line_width(7)
    ctx.move_to(cx - 110, 700); ctx.line_to(cx - 110 + 30 * math.cos(ang - 1.57), 700 + 30 * math.sin(ang - 1.57)); ctx.stroke()
    # body
    top, bot, hw = 790, 1720, 175
    poly(ctx, [(cx - hw + 30, top), (cx + hw - 30, top), (cx + hw, top + 60), (cx + hw, bot), (cx - hw, bot), (cx - hw, top + 60)], RED)
    poly(ctx, [(cx - hw, top + 60), (cx - hw + 30, top), (cx - hw + 75, top), (cx - hw + 60, bot), (cx - hw, bot)], RED_L)
    poly(ctx, [(cx + hw - 55, top + 20), (cx + hw - 30, top), (cx + hw, top + 60), (cx + hw, bot), (cx + hw - 60, bot)], RED_D)
    # label
    poly(ctx, [(cx - 120, 1290), (cx + 120, 1290), (cx + 120, 1500), (cx - 120, 1500)], hx("F2F0EA"))
    for k in range(4): poly(ctx, [(cx - 95, 1325 + k * 42), (cx + 60 - (k % 2) * 50, 1325 + k * 42), (cx + 60 - (k % 2) * 50, 1340 + k * 42), (cx - 95, 1340 + k * 42)], hx("9A9CA2"))
    # face
    m = info["mouth"]; bob = 4 * math.sin(t * 2.4)
    blink = is_blink(t, 0.5)
    for sgn in (-1, 1):
        ex = cx + sgn * 62
        if blink:
            poly(ctx, [(ex - 30, 1000), (ex + 30, 1000), (ex + 30, 1008), (ex - 30, 1008)], hx("1A1A1A"))
        else:
            poly(ctx, oct_(ex, 1000 + bob, 32, 1.2), WHITE)
            poly(ctx, oct_(ex + 4, 1004 + bob, 15), hx("1A1A1A"))
            poly(ctx, oct_(ex + 9, 997 + bob, 5), WHITE)
        # tilt lowers the OUTER end (sad); happy = lifted, level brows (a negative tilt would read as angry)
        tilt = {"happy": 4, "sad": 16, "cry": 18, "neutral": 0}[mood]
        by = 935 - (14 if mood == "happy" else 0)
        poly(ctx, [(ex - sgn * 40, by), (ex + sgn * 38, by + tilt), (ex + sgn * 38, by + 15 + tilt), (ex - sgn * 40, by + 15)], hx("5A1612"))
    my = 1110 + bob
    if m > 0.08:
        h = 12 + 40 * m
        poly(ctx, [(cx - 48, my), (cx + 48, my), (cx + 36, my + h), (cx - 36, my + h)], hx("3A0D0B"))
    elif mood == "happy":
        poly(ctx, [(cx - 55, my), (cx + 55, my), (cx + 35, my + 28), (cx - 35, my + 28)], hx("3A0D0B"))
    elif mood in ("sad", "cry"):
        poly(ctx, [(cx - 45, my + 22), (cx, my + 8), (cx + 45, my + 22), (cx + 45, my + 32), (cx, my + 18), (cx - 45, my + 32)], hx("3A0D0B"))
    else:
        poly(ctx, [(cx - 40, my + 10), (cx + 40, my + 10), (cx + 40, my + 20), (cx - 40, my + 20)], hx("3A0D0B"))
    if mood == "cry":
        ty = 1045 + (t * 160) % 140
        poly(ctx, [(cx - 62, ty - 22), (cx - 50, ty), (cx - 62, ty + 14), (cx - 74, ty)], hx("7EC8F0"))
    # dust
    rnd = random.Random(4)
    for k in range(dust * 70):
        x = rnd.uniform(cx - hw, cx + hw); y = rnd.choice([rnd.uniform(top, top + 40), rnd.uniform(top, bot)])
        r = rnd.uniform(4, 9)
        if abs(x - cx) < 125 and 895 < y < 1175: continue   # putekļi nekrīt uz sejas (citādi izskatās pēc liekām zīlītēm)
        poly(ctx, oct_(x, y, r), hx("8C8A84"))
    # cobweb from top-right corner
    if web:
        ctx.set_source_rgba(*hx("C9CCCF"), 0.8); ctx.set_line_width(4)
        ox, oy = 1080, 560
        for a in np.linspace(math.pi * 0.55, math.pi * 1.0, 6):
            ctx.move_to(ox, oy); ctx.line_to(ox + 420 * math.cos(a), oy + 420 * math.sin(a)); ctx.stroke()
        for r in (120, 210, 300, 390):
            ctx.arc(ox, oy, r, math.pi * 0.55, math.pi * 1.0); ctx.stroke()
        sy = 960 + 25 * math.sin(t * 1.5)
        ctx.move_to(880, 700); ctx.line_to(880, sy); ctx.stroke()
        poly(ctx, oct_(880, sy, 26), hx("111111")); poly(ctx, oct_(880, sy - 30, 16), hx("111111"))
        ctx.set_source_rgb(*hx("111111")); ctx.set_line_width(6)
        for sgn in (-1, 1):
            for k in range(4):
                ctx.move_to(880, sy); ctx.line_to(880 + sgn * 55, sy - 30 + k * 22); ctx.line_to(880 + sgn * 70, sy - 10 + k * 22); ctx.stroke()
        if web > 1:   # zirnekļa mazbērni
            ctx.set_line_width(3)
            for k in range(5):   # pa labi no aparāta (x > cx+hw), ar kājiņām, lai neizskatās pēc punktiem
                bx = 845 + k * 42 + 5 * math.sin(t * 3 + k); by = 1240 + 12 * math.sin(t * 2.5 + k)
                for sgn in (-1, 1):
                    for j in range(3):
                        ctx.move_to(bx, by); ctx.line_to(bx + sgn * 16, by - 8 + j * 8); ctx.stroke()
                poly(ctx, oct_(bx, by, 9), hx("111111"))
    if clean:
        for k, (sx, sy) in enumerate([(cx - 210, 880), (cx + 230, 1010), (cx - 200, 1220), (cx + 210, 1420)]):
            s = 22 + 10 * math.sin(t * 6 + k)
            poly(ctx, [(sx, sy - s), (sx + s * 0.25, sy - s * 0.25), (sx + s, sy), (sx + s * 0.25, sy + s * 0.25), (sx, sy + s),
                       (sx - s * 0.25, sy + s * 0.25), (sx - s, sy), (sx - s * 0.25, sy - s * 0.25)], WHITE)

def scene_aparats(ctx, t, rel, info):
    o = info["opts"]
    bg_corner(ctx)
    calendar(ctx, o.get("year", "1. GADS"))
    extinguisher(ctx, t, info, o.get("mood", "neutral"), o.get("dust", 0), o.get("web", 0), o.get("clean", False))

def scene_planshete(ctx, t, rel, info):
    bg_office(ctx)
    poly(ctx, [(170, 560), (910, 545), (925, 1190), (185, 1205)], hx("16181B"))
    poly(ctx, [(200, 590), (880, 576), (893, 1160), (213, 1174)], hx("EEF0F2"))
    poly(ctx, [(200, 590), (330, 588), (343, 1171), (213, 1174)], hx("1E2A36"))
    for k in range(6):
        y = 640 + k * 85
        hl = (k == 2)
        poly(ctx, [(365, y), (860, y - 9), (861, y + 55), (366, y + 64)], hx("FFF6D6") if hl else hx("FFFFFF"))
        poly(ctx, [(385, y + 18), (420, y + 17), (420, y + 47), (385, y + 48)], RED)
        poly(ctx, [(440, y + 22), (650, y + 18), (650, y + 32), (440, y + 36)], hx("9AA2A6"))
        chip = hx("F2C230") if hl else (hx("4ADE80") if k % 2 == 0 else hx("C8CCCE"))
        if hl and int(rel * 4) % 2: chip = hx("FFD95A")   # dzeltens: oranžais akcents šajā kadrā ir subtitru vārds "lielā"
        poly(ctx, [(720, y + 14), (840, y + 12), (840, y + 42), (720, y + 44)], chip)
    for sgn in (-1, 1):   # rokas
        hxp = 540 + sgn * 330
        poly(ctx, [(hxp - 70, 1080), (hxp + 70, 1075), (hxp + 85, 1300), (hxp - 80, 1310)], KOL["skin"])
        poly(ctx, [(hxp - 110, 1260), (hxp + 110, 1250), (hxp + 140, H), (hxp - 140, H)], KOL["top"])

SHOTS = [
    ("aparats", "D", "Man šodien apkope!", 2.0, "", {"year": "1. GADS", "mood": "happy"}),
    ("C", "C", "Mazā apkope. Viss kārtībā.", 2.2, "neutral"),
    ("aparats", "D", "Atkal mazā. Labi.", 1.8, "", {"year": "2. GADS", "mood": "neutral", "dust": 1}),
    ("aparats", "D", "Bet kad būs lielā?", 1.8, "", {"year": "3. GADS", "mood": "neutral", "dust": 2}),
    ("B", "B", "Lielā apkope? Kad tā bija?", 2.0, "worried"),
    ("A", "A", "Jānis zina.", 1.5, "neutral", {"turn": (0.9, 0.35, 0.3)}),
    ("aparats", "D", "Es vēl esmu šeit. Stūrī.", 2.2, "", {"year": "5. GADS", "mood": "sad", "dust": 3, "web": 1}),
    ("aparats", "D", "Zirneklim jau mazbērni.", 2.2, "", {"year": "6. GADS", "mood": "sad", "dust": 4, "web": 2}),
    ("planshete", "B", "Sistēma atgādina: lielā apkope!", 2.4, ""),
    ("door", None, "Tuk, tuk.", 1.4, ""),
    ("C", "C", "Lielā apkope!", 1.6, "neutral"),
    ("aparats", "D", "…Viņi atcerējās.", 2.4, "", {"year": "6. GADS", "mood": "cry", "clean": True}),
    ("end", None, "", 3.6, ""),
]

def sfx_aparats(add, s, dur, rng):
    x = np.arange(int(0.12 * 44100)) / 44100
    add(s, 0.18 * np.sin(2 * np.pi * 660 * x) * np.exp(-x * 25))      # kalendāra lapa "ding"

def sfx_planshete(add, s, dur, rng):
    for k in range(3):
        x = np.arange(int(0.08 * 44100)) / 44100
        add(s + 0.15 + k * 0.18, 0.25 * np.sin(2 * np.pi * (880 + k * 220) * x) * np.exp(-x * 30))

if __name__ == "__main__":
    vf = {}
    vdir = os.environ.get("BALSIS")   # mape ar ElevenLabs failiem vo_<kadra nr>.mp3 (ja ir)
    if vdir:
        for k in range(len(SHOTS)):
            for ext in ("mp3", "wav"):
                p = os.path.join(vdir, f"vo_{k}.{ext}")
                if os.path.exists(p): vf[k] = p
    render(SHOTS, pov=["POV: aparāts gaida", "lielo apkopi"], out=sys.argv[1],
           scenes={"aparats": scene_aparats, "planshete": scene_planshete},
           sfx={"aparats": sfx_aparats, "planshete": sfx_planshete},
           accent_words=("lielā", "Lielā", "Jānis"), voice_files=vf,
           end_head=[("APKOPES", WHITE), ("NEAIZMIRST", WHITE), ("SISTĒMA", ORG)],
           end_body=["Raksti TERMIŅI –", "parādīsim sistēmu."])
