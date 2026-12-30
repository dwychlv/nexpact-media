# Stāsts J1: "Jānis atvaļinājumā" (sērija "Jānis", FORMĀTS v3: 12-15 s)
# 0 s: zvana galda telefons -> Kolēģis nezina termiņu -> Jānim zvans neiet cauri -> Jānis pludmalē
# -> sistēma 3 s (Ervīns pagriež monitoru) -> "Lai Jānis atpūšas." -> jautājums.
# Sistēmai tikai vispārīgais: termiņi vienuviet, redzams visai komandai.
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dzinejs import *

def scene_galda_telefons(ctx, t, rel, info):
    """0. sekunde: zvana galda telefons (darbība jau pirmajā kadrā)."""
    bg_office(ctx); desk(ctx, 1150)
    sh = 10 * math.sin(rel * 90)                       # telefons dreb no pirmā kadra
    ctx.save(); ctx.translate(540 + sh, 1040); ctx.scale(1.45, 1.45)
    poly(ctx, [(-260, 0), (260, 0), (300, 150), (-300, 150)], hx("1E2124"))
    poly(ctx, [(-240, 10), (240, 10), (270, 130), (-270, 130)], hx("2A2E32"))
    for i in range(3):
        for j in range(3): poly(ctx, [(-60 + i * 50, 40 + j * 28), (-30 + i * 50, 40 + j * 28), (-30 + i * 50, 58 + j * 28), (-60 + i * 50, 58 + j * 28)], hx("C9CED2"))
    ctx.save(); ctx.translate(0, -30 - 25 * abs(math.sin(rel * 45))); ctx.rotate(0.08 * math.sin(rel * 60))
    poly(ctx, [(-280, -40), (280, -40), (300, 10), (-300, 10)], hx("17191B"))   # klausule
    poly(ctx, oct_(-250, -15, 55, 0.6), hx("17191B")); poly(ctx, oct_(250, -15, 55, 0.6), hx("17191B"))
    ctx.restore(); ctx.restore()
    for k in range(3):
        r = 90 + ((rel * 260 + k * 70) % 220); a = max(0, 1 - (r - 90) / 220)
        ctx.set_source_rgba(*WHITE, 0.7 * a); ctx.set_line_width(10)
        for sg in (-1, 1):
            ctx.arc(540 + sg * 10, 960, r * 1.3, -math.pi / 2 - 0.5 + (0 if sg > 0 else math.pi), -math.pi / 2 + 0.5 + (0 if sg > 0 else math.pi)); ctx.stroke()

def scene_sistema(ctx, t, rel, info):
    """Ervīns pagriež monitoru: visi termiņi vienuviet (3 s, vienīgā sistēmas reize)."""
    bg_wood(ctx); desk(ctx, 1240)
    k = lerp_e(0.25, 1.0, rel / 0.45)                  # monitors pagriežas pret kameru
    cx, cy, w, h = 540, 860, 820 * k, 600
    poly(ctx, [(cx - 60, cy + h / 2), (cx + 60, cy + h / 2), (cx + 80, 1240), (cx - 80, 1240)], hx("2E3136"))
    poly(ctx, [(cx - w / 2 - 22, cy - h / 2 - 22), (cx + w / 2 + 22, cy - h / 2 - 22 + 30 * (1 - k)), (cx + w / 2 + 22, cy + h / 2 + 22 - 30 * (1 - k)), (cx - w / 2 - 22, cy + h / 2 + 22)], hx("1A1C1F"))
    if k > 0.6:
        x0, x1 = cx - w / 2, cx + w / 2; y0 = cy - h / 2
        poly(ctx, [(x0, y0), (x1, y0), (x1, cy + h / 2), (x0, cy + h / 2)], hx("F2F3F4"))
        poly(ctx, [(x0, y0), (x1, y0), (x1, y0 + 90), (x0, y0 + 90)], hx("1E2A36"))
        poly(ctx, [(x0, y0 + 90), (x0 + 120 * k, y0 + 90), (x0 + 120 * k, cy + h / 2), (x0, cy + h / 2)], hx("2B3946"))
        ctx.select_font_face("Archivo Black"); ctx.set_font_size(64 * k); ctx.set_source_rgb(*WHITE)
        e = ctx.text_extents("TERMIŅI"); ctx.move_to(cx + 60 * k - e[4] / 2 - e[0], y0 + 68); ctx.show_text("TERMIŅI")
        n = int(min(5, 1 + (rel - 0.3) * 9)) if rel > 0.3 else 0
        for i in range(n):
            y = y0 + 120 + i * 92; xl = x0 + 150 * k
            poly(ctx, [(xl, y), (x1 - 30, y), (x1 - 30, y + 70), (xl, y + 70)], WHITE)
            poly(ctx, [(xl + 20, y + 26), (xl + 300 * k, y + 26), (xl + 300 * k, y + 44), (xl + 20, y + 44)], hx("B4BABE"))
            chip = ORG if i == 0 else (hx("4ADE80") if i % 2 else hx("C8CCCE"))   # vienīgais oranžais akcents kadrā
            poly(ctx, [(x1 - 200 * k, y + 20), (x1 - 60, y + 20), (x1 - 60, y + 50), (x1 - 200 * k, y + 50)], chip)
    # Ervīna roka (krāsas no definīcijas)
    hx0 = cx + w / 2 + 8
    poly(ctx, [(hx0 + 70, 860), (W + 40, 900), (W + 40, 1180), (hx0 + 90, 1060)], ERV["top"])          # piedurkne
    poly(ctx, [(hx0 + 60, 870), (hx0 + 100, 865), (hx0 + 110, 1050), (hx0 + 70, 1060)], ERV["top_l"])
    poly(ctx, [(hx0 - 30, 880), (hx0 + 75, 860), (hx0 + 95, 1050), (hx0 - 20, 1070)], ERV["skin"])     # plauksta uz monitora malas
    poly(ctx, [(hx0 - 30, 880), (hx0 + 10, 872), (hx0 + 18, 1062), (hx0 - 20, 1070)], ERV["skin_d"])

def scene_pludmale(ctx, t, rel, info):
    """Jānis pludmalē (dzinēja pastkarte), nolaista zem POV teksta."""
    poly(ctx, [(0, 0), (W, 0), (W, H), (0, H)], hx("3B2B1F"))
    ctx.save(); ctx.translate(0, 110); scene_postcard(ctx, t, rel); ctx.restore()

def scene_zvans_janim(ctx, t, rel, info):
    bg_wood(ctx)
    ctx.save(); ctx.translate(0, 90); scene_phone(ctx, t, rel); ctx.restore()

def sfx_ring(add, s, dur, rng):
    for k in range(2):
        x = np.arange(int(0.35 * 44100)) / 44100
        add(s + k * 0.45, 0.22 * (np.sign(np.sin(2 * np.pi * 440 * x)) + np.sign(np.sin(2 * np.pi * 480 * x))) * (np.sin(2 * np.pi * 20 * x) > 0))

def sfx_viļņi(add, s, dur, rng):
    L = int(1.3 * 44100); x = np.arange(L) / 44100
    noise = np.convolve(rng.standard_normal(L), np.ones(60) / 60, mode="same")
    add(s, 1.2 * noise * np.sin(np.pi * x / x[-1]) ** 2)

def sfx_whoosh(add, s, dur, rng):
    L = int(0.4 * 44100); x = np.arange(L) / 44100
    add(s, 0.25 * np.convolve(rng.standard_normal(L), np.ones(15) / 15, mode="same") * np.sin(np.pi * x / x[-1]))

SHOTS = [
    ("zvans", None, "", 0.9, ""),
    ("KOLEGIS", "KOLEGIS", "Termiņš? Mirklīti…", 1.6, "worried", {"turn": (-0.8, -0.35, 0.3)}),
    ("phone", None, "Abonents nav sasniedzams.", 1.9, ""),
    ("postcard", None, "", 1.2, ""),
    ("sistema", "ERVINS", "Termiņi ir sistēmā.", 3.0, ""),
    ("KOLEGIS", "KOLEGIS", "Lai Jānis atpūšas.", 1.7, "smug", {"look_cam": True}),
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
    render(SHOTS, pov=["POV: termiņus zina", "tikai Jānis"], out=sys.argv[1],
           scenes={"zvans": scene_galda_telefons, "sistema": scene_sistema, "phone": scene_zvans_janim, "postcard": scene_pludmale},
           sfx={"zvans": sfx_ring, "postcard": sfx_viļņi, "sistema": sfx_whoosh},
           accent_words=("Jānis",), voice_files=vf,
           end_head=[("KURŠ JŪSU", WHITE), ("UZŅĒMUMĀ", WHITE), ("IR JĀNIS?", ORG)], end_body=[])
