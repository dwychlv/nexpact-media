# Stāsts J3: "Inspektors pie durvīm" (sērija "Jānis", FORMĀTS v3: ~13 s)
# 0 s: klauvējiens, durvis atveras, ienāk Inspektors: "Pārbaude. Šodien."
# -> Kolēģis pie tukšā Jāņa krēsla ar zīmi "BŪŠU RĪT": "Jānis būs rīt." -> Inspektors sakrusto rokas: "Es pagaidīšu."
# -> Ervīns: "Nevajag. Viss ir sistēmā." (sistēma 3 s) -> Inspektors: "…Un kur ir Jānis?" -> jautājums.
# Sistēmai tikai vispārīgais: viss vienuviet. Varoņi pilnā augumā ar draw_full (galva no tās pašas definīcijas).
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dzinejs import *
from dzinejs import _shade

# J2 sistēmas kadrs (Ervīna monitors bez oranžās laternas) - tas pats, lai sistēma izskatās vienādi
_sp = importlib.util.spec_from_file_location("j2", os.path.join(os.path.dirname(__file__), "2026-12-31-janis-parole.py"))
J2 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(J2)

FLOOR_Y = 1480   # kur siena satiekas ar grīdu


def office_room(ctx, t, door=True):
    """Detalizēts birojs plānā kadrā: siena ar paneļiem, logs ar gaismas kūli, plaukts, grīda perspektīvā."""
    poly(ctx, [(-600, -600), (W + 600, -600), (W + 600, FLOOR_Y), (-600, FLOOR_Y)], hx("34383E"))          # siena
    poly(ctx, [(-600, 1180), (W + 600, 1180), (W + 600, FLOOR_Y), (-600, FLOOR_Y)], hx("2C3035"))          # apakšējais panelis
    poly(ctx, [(-600, 1172), (W + 600, 1172), (W + 600, 1186), (-600, 1186)], hx("4A4F56"))                # lista
    poly(ctx, [(-600, FLOOR_Y - 16), (W + 600, FLOOR_Y - 16), (W + 600, FLOOR_Y), (-600, FLOOR_Y)], hx("1E2125"))   # grīdlīste
    # logs pa labi
    poly(ctx, [(800, 520), (1160, 520), (1160, 1060), (800, 1060)], hx("1C1F23"))
    poly(ctx, [(818, 538), (1142, 538), (1142, 1042), (818, 1042)], hx("8FB3CC"))
    poly(ctx, [(818, 538), (980, 538), (818, 760)], hx("B4CFE0"))
    poly(ctx, [(972, 538), (986, 538), (986, 1042), (972, 1042)], hx("1C1F23"))
    poly(ctx, [(818, 780), (1142, 780), (1142, 794), (818, 794)], hx("1C1F23"))
    poly(ctx, [(790, 1060), (1170, 1060), (1170, 1080), (790, 1080)], hx("4A4F56"))                        # palodze
    # grīda (parkets perspektīvā)
    poly(ctx, [(-600, FLOOR_Y), (W + 600, FLOOR_Y), (W + 600, H + 600), (-600, H + 600)], hx("6B5138"))
    for k in range(1, 7):
        y = FLOOR_Y + (k ** 1.5) * 26
        poly(ctx, [(-600, y), (W + 600, y), (W + 600, y + 4), (-600, y + 4)], hx("5A4330"))
    for k in range(-8, 9):
        xb = 540 + k * 110; xf = 540 + k * 260
        poly(ctx, [(xb - 2, FLOOR_Y), (xb + 2, FLOOR_Y), (xf + 4, H + 600), (xf - 4, H + 600)], hx("5E4733"))
    # gaismas kūlis no loga uz grīdas
    ctx.set_source_rgba(1, 0.97, 0.88, 0.08)
    ctx.move_to(818, 1042); ctx.line_to(1142, 1042); ctx.line_to(980, H); ctx.line_to(360, H); ctx.close_path(); ctx.fill()
    # plaukts ar mapēm pa kreisi
    poly(ctx, [(-160, 760), (250, 760), (250, 780), (-160, 780)], hx("5A4330"))
    for i, col in enumerate(("3E5C7A", "5A6E4A", "7A6A52", "4A4A56", "3E5C7A")):
        x = -120 + i * 60; poly(ctx, [(x, 640 + (i * 13) % 30), (x + 50, 640 + (i * 13) % 30), (x + 50, 760), (x, 760)], hx(col))
    ctx.set_source_rgba(0, 0, 0, 0.18); ctx.rectangle(-160, 780, 410, 30); ctx.fill()
    # griestu lampas gaisma
    ctx.set_source_rgba(1, 0.96, 0.86, 0.05); ctx.rectangle(-600, -600, W + 1200, 1000); ctx.fill()


def jana_galds(ctx, cx=540):
    """Jāņa galds aiz krēsla: monitors (izslēgts), putekļi, kaktuss."""
    dy = 1250
    poly(ctx, [(cx - 330, dy), (cx + 330, dy), (cx + 330, dy + 30), (cx - 330, dy + 30)], hx("B08A62"))
    poly(ctx, [(cx - 330, dy), (cx + 330, dy), (cx + 330, dy + 8), (cx - 330, dy + 8)], hx("C9A27A"))
    poly(ctx, [(cx - 310, dy + 30), (cx - 280, dy + 30), (cx - 280, FLOOR_Y + 40), (cx - 310, FLOOR_Y + 40)], hx("8A6A4A"))
    poly(ctx, [(cx + 280, dy + 30), (cx + 310, dy + 30), (cx + 310, FLOOR_Y + 40), (cx + 280, FLOOR_Y + 40)], hx("7A5C40"))
    poly(ctx, [(cx - 40, dy - 40), (cx + 40, dy - 40), (cx + 56, dy), (cx - 56, dy)], hx("2E3136"))
    poly(ctx, [(cx - 190, 1010), (cx + 190, 1010), (cx + 190, 1215), (cx - 190, 1215)], hx("1A1C1F"))
    poly(ctx, [(cx - 176, 1024), (cx + 176, 1024), (cx + 176, 1201), (cx - 176, 1201)], hx("121417"))    # izslēgts ekrāns
    poly(ctx, [(cx - 176, 1024), (cx - 60, 1024), (cx - 176, 1110)], hx("1C2026"))
    # kaktuss
    poly(ctx, [(cx + 230, 1200), (cx + 290, 1200), (cx + 284, 1250), (cx + 236, 1250)], hx("9A5A3A"))
    poly(ctx, [(cx + 248, 1130), (cx + 272, 1130), (cx + 272, 1200), (cx + 248, 1200)], hx("4E7A4A"))
    poly(ctx, [(cx + 272, 1160), (cx + 290, 1160), (cx + 290, 1140), (cx + 300, 1140), (cx + 300, 1172), (cx + 272, 1172)], hx("4E7A4A"))


def kresls(ctx, cx=540, sign=True, sway=0.0):
    """Tukšs biroja krēsls ar kartona zīmi "BŪŠU RĪT" (vienīgais oranžais akcents kadrā)."""
    base = FLOOR_Y + 300
    ctx.set_source_rgba(0, 0, 0, 0.3); ctx.save(); ctx.translate(cx, base + 20); ctx.scale(1, 0.14); ctx.arc(0, 0, 230, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    for a in (-1.0, -0.45, 0.2, 0.75, 1.3):   # piecstaru kāja
        ex = cx + 200 * math.sin(a); ey = base + 18 * math.cos(a)
        poly(ctx, [(cx - 14, base - 70), (cx + 14, base - 70), (ex + 10, ey), (ex - 10, ey)], hx("26282C"))
        poly(ctx, oct_(ex, ey + 8, 16, 0.7), hx("121314"))
    poly(ctx, [(cx - 16, base - 250), (cx + 16, base - 250), (cx + 16, base - 60), (cx - 16, base - 60)], hx("8A9096"))   # gāzes pacēlājs
    poly(ctx, [(cx - 4, base - 250), (cx + 8, base - 250), (cx + 8, base - 60), (cx - 4, base - 60)], hx("B4BAC0"))
    ctx.save(); ctx.translate(cx, base - 270); ctx.rotate(sway)
    poly(ctx, [(-210, 0), (210, 0), (230, 50), (-230, 50)], hx("2E3136"))                                  # sēdeklis
    poly(ctx, [(-210, 0), (210, 0), (214, 12), (-214, 12)], hx("44484E"))
    poly(ctx, [(-24, -40), (24, -40), (24, 0), (-24, 0)], hx("26282C"))
    poly(ctx, [(-190, -440), (190, -440), (210, -60), (-210, -60)], hx("2B2E33"))                           # atzveltne
    poly(ctx, [(-190, -440), (190, -440), (186, -410), (-186, -410)], hx("3C4046"))
    poly(ctx, [(100, -430), (190, -440), (210, -60), (130, -60)], hx("34383E"))
    for sg in (-1, 1):                                                                                       # roku balsti
        poly(ctx, [(sg * 230, -140), (sg * 270, -140), (sg * 270, -120), (sg * 230, -120)], hx("1E2024"))
        poly(ctx, [(sg * 240, -120), (sg * 256, -120), (sg * 250, 10), (sg * 236, 10)], hx("1E2024"))
    if sign:   # kartona zīme atslieta pret atzveltni
        ctx.save(); ctx.translate(0, -350); ctx.rotate(-0.05); ctx.scale(0.85, 0.85)   # augšā uz atzveltnes, virs subtitriem
        ctx.set_source_rgba(0, 0, 0, 0.35); ctx.rectangle(-165 + 10, -120 + 12, 330, 240); ctx.fill()
        poly(ctx, [(-165, -120), (165, -120), (165, 120), (-165, 120)], ORG)
        poly(ctx, [(-165, -120), (165, -120), (165, -104), (-165, -104)], _shade(ORG, 0.85))
        poly(ctx, [(120, 120), (165, 120), (165, 80)], _shade(ORG, 0.72))
        ctx.select_font_face("Archivo Black"); ctx.set_font_size(74); ctx.set_source_rgb(*hx("1A1410"))
        for k, l in enumerate(("BŪŠU", "RĪT")):
            e = ctx.text_extents(l); ctx.move_to(-e[4] / 2 - e[0], -14 + k * 92); ctx.show_text(l)
        ctx.restore()
    ctx.restore()


def scene_durvis(ctx, t, rel, info):
    """0 s: klauvējiens (durvis nodreb, viļņi), durvis atveras, Inspektors stāv durvīs pilnā augumā."""
    office_room(ctx, t)
    dx0, dx1, dy0 = 290, 790, 560                                  # durvju aile
    poly(ctx, [(dx0 - 40, dy0 - 40), (dx1 + 40, dy0 - 40), (dx1 + 40, FLOOR_Y), (dx0 - 40, FLOOR_Y)], hx("4A3324"))   # aploda
    poly(ctx, [(dx0 - 40, dy0 - 40), (dx1 + 40, dy0 - 40), (dx1 + 40, dy0 - 28), (dx0 - 40, dy0 - 28)], hx("6B4A35"))
    poly(ctx, [(dx0, dy0), (dx1, dy0), (dx1, FLOOR_Y), (dx0, FLOOR_Y)], hx("9EA6AC"))                  # gaitenis (gaišs)
    poly(ctx, [(dx0, dy0), (dx1, dy0), (dx1, dy0 + 60), (dx0, dy0 + 60)], hx("C4CACE"))                 # gaiteņa lampa
    poly(ctx, [(dx0, 1300), (dx1, 1300), (dx1, FLOOR_Y), (dx0, FLOOR_Y)], hx("7E868C"))
    op = lerp_e(0.0, 1.0, (rel - 0.18) / 0.3)                     # durvju atvēršanās
    if op > 0.02:
        step = lerp_e(0.0, 1.0, (rel - 0.3) / 0.5)
        s = 0.38 + 0.03 * step
        ctx.save(); ctx.rectangle(dx0, -600, dx1 - dx0 + 400 * step, 3000); ctx.clip()
        draw_full(ctx, INS, 560, FLOOR_Y + 330 * step + 20, s, info["mouth"], "neutral", is_blink(t, .4),
                  turn=0.0, tilt=info["idle"] * 0.5, bob=info["bob"], arms="down", step=0.5 * math.sin(step * math.pi))
        ctx.restore()
    # durvju vērtne: eņģes pa kreisi, atveras uz istabu (brīvā mala tuvojas kamerai un pa kreisi)
    shake = 8 * math.sin(rel * 120) * (1 if rel < 0.18 else 0)
    fx = dx1 + shake - (dx1 - dx0 + 160) * op
    grow = 90 * op
    door = [(dx0, dy0), (fx, dy0 - grow), (fx, FLOOR_Y + grow * 0.6), (dx0, FLOOR_Y)]
    poly(ctx, door, hx("7A5238") if op < 0.5 else hx("6A4630"))
    if op < 0.6:
        k = 1 - op
        poly(ctx, [(dx0 + 50 * k, dy0 + 70), (dx0 + (fx - dx0) - 50 * k, dy0 + 70 - grow * 0.6), (dx0 + (fx - dx0) - 50 * k, 960 - grow * 0.3), (dx0 + 50 * k, 960)], hx("8A6044"))
        poly(ctx, [(dx0 + 50 * k, 1040), (dx0 + (fx - dx0) - 50 * k, 1040), (dx0 + (fx - dx0) - 50 * k, 1420 + grow * 0.3), (dx0 + 50 * k, 1420)], hx("8A6044"))
        poly(ctx, oct_(fx - 44 * k, 1030, 18), hx("C9A75A"))
    for kt in (0.0, 0.1):   # klauvējiena viļņi (jau nultajā kadrā)
        if rel >= kt and rel < kt + 0.35:
            a = max(0, 1 - (rel - kt) / 0.35)
            ctx.set_source_rgba(*WHITE, 0.9 * a); ctx.set_line_width(12)
            for r in (50 + 120 * (rel - kt), 100 + 120 * (rel - kt)):
                ctx.arc(540, 900, r, -0.7, 0.7); ctx.stroke(); ctx.arc(540, 900, r, math.pi - 0.7, math.pi + 0.7); ctx.stroke()


def scene_kresls(ctx, t, rel, info):
    """Plāns kadrs: Ervīns un Kolēģis pilnā augumā abās pusēs tukšajam Jāņa krēslam (vai Inspektors ar sakrustotām rokām)."""
    o = info["opts"]; m = info["mouth"]; spk = o.get("spk")
    if "zoom" in o:
        zx, zf = o["zoom"]; zf = lerp_e(1.0, zf, rel / 0.35)
        ctx.translate(zx, 1150); ctx.scale(zf, zf); ctx.translate(-zx, -1150)   # centrs zemāk: zīme paliek virs subtitriem
    office_room(ctx, t)
    jana_galds(ctx)
    left, right = o.get("left", "KOL"), o.get("right", "ERV")
    C = {"KOL": KOL, "ERV": ERV, "INS": INS}
    def who(name, x, key):
        c = C[name]
        look = lerp_e(o.get(key + "t0", 0.0), o.get(key + "t", 0.0), (rel - 0.1) / 0.3)
        draw_full(ctx, c, x, 1860, 0.4, m if spk == name else 0, o.get(key, "neutral"), is_blink(t, 0.3 if x < 540 else 0.7),
                  turn=look, tilt=info["idle"] * 0.5, bob=info["bob"] if spk == name else 0, arms=o.get(key + "a", "down"))
    who(left, 215, "l")
    who(right, 865, "r")
    kresls(ctx, 540, sway=0.02 * math.sin(t * 1.3))


def scene_sistema(ctx, t, rel, info):
    J2.scene_sistema(ctx, t, rel, info)


def scene_jautajums(ctx, t, rel, info):
    """Inspektors tuvplānā (pie durvīm, no definīcijas), lēnām pagriežas pret kameru: "…Un kur ir Jānis?"."""
    bg_door(ctx)
    turn = lerp_e(0.55, 0.0, (rel - 0.2) / 0.5)
    draw_char(ctx, INS, 540, 975, 1.18, info["mouth"], "worried", is_blink(t, .4), look=turn, tilt=info["idle"], turn=turn, bob=info["bob"])
    clipboard(ctx, 0)


def sfx_knock(add, s, dur, rng):
    for kt in (0.0, 0.1):
        x = np.arange(int(0.15 * 44100)) / 44100
        add(s + kt, 0.7 * np.sin(2 * np.pi * 95 * x) * np.exp(-x * 30) + 0.15 * rng.standard_normal(len(x)) * np.exp(-x * 60))
    L = int(0.45 * 44100); x = np.arange(L) / 44100       # durvju čīkstēšana
    add(s + 0.22, 0.06 * np.sin(2 * np.pi * (520 + 180 * np.sin(x * 9)) * x) * np.sin(np.pi * x / x[-1]))


def sfx_chair(add, s, dur, rng):
    L = int(0.3 * 44100); x = np.arange(L) / 44100        # krēsls nočīkst
    add(s + 0.05, 0.05 * np.sin(2 * np.pi * (300 + 60 * x) * x) * np.sin(np.pi * x / x[-1]))


def sfx_cloth(add, s, dur, rng):
    L = int(0.25 * 44100); x = np.arange(L) / 44100        # rokas sakrusto (auduma švīkstiens)
    add(s + 0.05, 0.12 * np.convolve(rng.standard_normal(L), np.ones(10) / 10, mode="same") * np.sin(np.pi * x / x[-1]))


SHOTS = [
    ("durvis", "INSPEKTORS", "Pārbaude. Šodien.", 1.6, ""),
    ("kresls", "KOLEGIS", "Jānis būs rīt.", 1.6, "", {"spk": "KOL", "left": "KOL", "right": "ERV", "l": "worried", "r": "worried",
                                                      "lt0": 0.0, "lt": 0.45, "rt0": 0.0, "rt": -0.45, "zoom": (380, 1.15)}),
    ("gaida", "INSPEKTORS", "Es pagaidīšu.", 1.6, "", {"spk": "INS", "left": "KOL", "right": "INS", "l": "shock", "r": "smug",
                                                      "lt0": 0.45, "lt": 0.45, "rt0": -0.3, "rt": -0.3, "ra": "cross", "zoom": (700, 1.15)}),
    ("sistema", "ERVINS", "Nevajag. Viss ir sistēmā.", 3.0, ""),
    ("jautajums", "INSPEKTORS", "…Un kur ir Jānis?", 1.8, ""),
    ("end", None, "", 2.5, ""),
]


if __name__ == "__main__":
    vf = {}
    vdir = os.environ.get("BALSIS")
    if vdir:
        for k in range(len(SHOTS)):
            for ext in ("mp3", "wav"):
                p = os.path.join(vdir, f"vo_{k}.{ext}")
                if os.path.exists(p): vf[k] = p
    render(SHOTS, pov=["POV: pārbaude šodien,", "Jānis – rīt"], out=sys.argv[1],
           scenes={"durvis": scene_durvis, "kresls": scene_kresls, "gaida": scene_kresls,
                   "sistema": scene_sistema, "jautajums": scene_jautajums},
           sfx={"durvis": sfx_knock, "kresls": sfx_chair, "gaida": sfx_cloth, "sistema": J2.J1.sfx_whoosh},
           accent_words=("Jānis?",), voice_files=vf,
           end_head=[("KURŠ JŪSU", WHITE), ("UZŅĒMUMĀ", WHITE), ("IR JĀNIS?", ORG)], end_body=[])
