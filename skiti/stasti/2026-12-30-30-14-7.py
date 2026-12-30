# Stāsts 3: "30, 14, 7" (ugunsdrošība)
# Funkcija: apkopju atgādinājumi klientiem e-pastā (30, 14 un 7 dienas pirms).
# Skita varonis: KLIENTS (reģistrā, balss Eric).
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dzinejs import *

def scene_tagad(ctx, t, rel, info):
    poly(ctx, [(0, 0), (W, 0), (W, H), (0, H)], hx("15171A"))
    ctx.select_font_face("Archivo Black"); ctx.set_font_size(210); ctx.set_source_rgb(*WHITE)
    e = ctx.text_extents("TAGAD")
    x = 540 - e[4] / 2 - e[0] + lerp_e(60, 0, rel / 0.25)
    ctx.move_to(x, 900); ctx.show_text("TAGAD")
    w = lerp_e(0, 640, rel / 0.4)
    poly(ctx, [(540 - w / 2, 960), (540 + w / 2, 960), (540 + w / 2, 984), (540 - w / 2, 984)], WHITE)

def scene_epasts(ctx, t, rel, info):
    """Klienta telefons ar sistēmas atgādinājumu. Rokas krāsas no KLIENTS definīcijas."""
    days = info["opts"]["days"]
    bg_office(ctx)
    shake = 9 * math.sin(rel * 70) * max(0, 1 - rel / 0.45)
    ctx.save(); ctx.translate(540 + shake, 880); ctx.rotate(-0.05); ctx.scale(0.86, 0.86)   # telefona augša zem POV teksta (y > 470)
    poly(ctx, [(-300, -440), (300, -440), (300, 440), (-300, 440)], hx("101113"))
    poly(ctx, [(-270, -405), (270, -405), (270, 405), (-270, 405)], hx("F2F3F4"))
    poly(ctx, [(-270, -405), (270, -405), (270, -290), (-270, -290)], hx("1E2A36"))
    # aploksne
    poly(ctx, [(-70, -380), (70, -380), (70, -310), (-70, -310)], WHITE)
    ctx.set_source_rgb(*hx("1E2A36")); ctx.set_line_width(7)
    ctx.move_to(-70, -380); ctx.line_to(0, -340); ctx.line_to(70, -380); ctx.stroke()
    # skaitlis (vienīgais oranžais akcents kadrā)
    ctx.select_font_face("Archivo Black"); ctx.set_font_size(250); ctx.set_source_rgb(*ORG)
    s = str(days); e = ctx.text_extents(s)
    pop = lerp_e(0.6, 1.0, rel / 0.2)
    ctx.save(); ctx.translate(0, -60); ctx.scale(pop, pop)
    ctx.move_to(-e[4] / 2 - e[0], e[3] / 2); ctx.show_text(s); ctx.restore()
    ctx.set_font_size(76); ctx.set_source_rgb(*hx("1A1A1A"))
    e = ctx.text_extents("DIENAS"); ctx.move_to(-e[4] / 2 - e[0], 130); ctx.show_text("DIENAS")
    for k in range(3):
        y = 200 + k * 55; wl = (380, 300, 340)[k]
        poly(ctx, [(-wl / 2, y), (wl / 2, y), (wl / 2, y + 22), (-wl / 2, y + 22)], hx("B4BABE"))
    ctx.restore()
    # roka (KLIENTS āda + uzvalka piedurkne)
    poly(ctx, [(700, 1110), (860, 1080), (900, 1330), (720, 1290)], KLIENTS["skin"])
    poly(ctx, [(690, 1110), (760, 1100), (770, 1140), (690, 1155)], KLIENTS["skin_l"])
    poly(ctx, [(690, 1320), (930, 1290), (1080, 1630), (1080, H), (760, H)], KLIENTS["top"])
    poly(ctx, [(700, 1325), (930, 1295), (940, 1330), (712, 1362)], hx("F0F0EE"))

def sfx_epasts(add, s, dur, rng):
    for k in range(3):   # vibrācija
        x = np.arange(int(0.12 * 44100)) / 44100
        add(s + k * 0.15, 0.18 * np.sign(np.sin(2 * np.pi * 150 * x)) * np.exp(-x * 12))
    x = np.arange(int(0.25 * 44100)) / 44100
    add(s + 0.5, 0.2 * np.sin(2 * np.pi * 1046 * x) * np.exp(-x * 14))

def sfx_tagad(add, s, dur, rng):
    L = int(0.5 * 44100); x = np.arange(L) / 44100
    noise = np.convolve(rng.standard_normal(L), np.ones(20) / 20, mode="same")
    add(s, 0.6 * noise * np.sin(np.pi * x / x[-1]) ** 2)

SHOTS = [
    ("KLIENTS", "KLIENTS", "Jūs aizmirsāt par mums!", 2.2, "angry", {"turn": (0.8, 0.3, 0.35)}),
    ("KOLEGIS", "KOLEGIS", "Apkope bija jau martā…", 1.8, "worried"),
    ("KLIENTS", "KLIENTS", "Kāpēc neviens neteica?!", 2.0, "angry"),
    ("ERVINS", "ERVINS", "Jānis parasti zvana.", 1.6, "worried", {"turn": (0.9, 0.35, 0.35)}),
    ("chair", None, "", 1.0, ""),
    ("KLIENTS", "KLIENTS", "Es atradīšu citus!", 1.8, "angry", {"turn": (0.3, 0.7, 0.5)}),
    ("tagad", None, "", 1.2, ""),
    ("epasts", "SISTEMA", "Apkope pēc 30 dienām.", 2.2, "", {"days": 30}),
    ("KLIENTS", "KLIENTS", "Jā, jā. Vēl ir laiks.", 1.8, "smug"),
    ("epasts", "SISTEMA", "Apkope pēc 14 dienām.", 2.2, "", {"days": 14}),
    ("KLIENTS", "KLIENTS", "Nu… gan jau.", 1.6, "worried", {"turn": (0.3, -0.2, 0.6)}),
    ("epasts", "SISTEMA", "Apkope pēc 7 dienām!", 2.2, "", {"days": 7}),
    ("KLIENTS", "KLIENTS", "Labi, labi! Nāciet!", 1.8, "shock"),
    ("door", None, "Tuk, tuk.", 1.4, ""),
    ("INSPEKTORS", "INSPEKTORS", "Apkope. Tieši laikā.", 1.8, "neutral"),
    ("ERVINS", "ERVINS", "Sistēma atgādināja.", 1.7, "smug"),
    ("KLIENTS", "KLIENTS", "Es arī atcerējos.", 2.0, "smug", {"look_cam": True}),
    ("end", None, "", 3.6, ""),
]

if __name__ == "__main__":
    vf = {}
    vdir = os.environ.get("BALSIS")   # mape ar ElevenLabs failiem vo_<kadra nr>.mp3
    if vdir:
        for k in range(len(SHOTS)):
            for ext in ("mp3", "wav"):
                p = os.path.join(vdir, f"vo_{k}.{ext}")
                if os.path.exists(p): vf[k] = p
    render(SHOTS, pov=["POV: kā atgādināt", "par apkopi"], out=sys.argv[1],
           scenes={"tagad": scene_tagad, "epasts": scene_epasts},
           sfx={"epasts": sfx_epasts, "tagad": sfx_tagad},
           accent_words=("aizmirsāt", "laikā"), voice_files=vf,
           end_head=[("TERMIŅŠ", WHITE), ("NEPIENĀK", WHITE), ("NEGAIDOT", ORG)],
           end_body=["Raksti TERMIŅI –", "parādīsim sistēmu."])
