# Stāsts S3: "Pirtī" (sērija "Dzirdēji par NexPact?", vispārīgi - jebkurš uzņēmums)
# Sistēmai tikai vispārīgais: darbi vienuviet, redzams telefonā, pēc tava darba procesa.
# Skita varonis: MEISTARS (reģistrā, balss Bill). Pirtī abi bez krekla: seja, mati un ādas krāsas
# no reģistra definīcijas, ķermenis = ādas krāsas + dvielis.
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dzinejs import *

def bare(c):
    """Tas pats varonis pirtī: definīcija nemainīta, tikai krekla vietā āda."""
    return {**c, "top": c["skin"], "top_l": c["skin_l"], "top_d": c["skin_d"], "top_style": "bare"}

ERV_P, MEI_P = bare(ERV), bare(MEISTARS)
TOWEL = {"erv": (hx("E8E6DF"), hx("C9C6BC")), "meistars": (hx("8FAF7E"), hx("6F8C60"))}

def towel(ctx, c, ox=540, oy=975, s=1.18):
    col, cold = TOWEL[c["style"]]
    f = {**FACE_DEFAULT, **c.get("face", {})}
    ctx.save(); ctx.translate(ox, oy); ctx.scale(s, s); ctx.scale(f["sw"], 1)
    poly(ctx, [(-250, 320), (-110, 300), (-90, 820), (-200, 840)], col)
    poly(ctx, [(250, 320), (110, 300), (90, 820), (200, 840)], cold)
    poly(ctx, [(-250, 320), (-110, 300), (-60, 345), (60, 345), (110, 300), (250, 320), (170, 380), (-170, 380)], col)
    for y in (760, 790):
        poly(ctx, [(-200, y), (-92, y - 4), (-91, y + 10), (-199, y + 14)], cold)
    ctx.restore()

def bg_pirts(ctx, flip=False, t=0.0):
    poly(ctx, [(0, 0), (W, 0), (W, H), (0, H)], hx("B88452"))
    for k, y in enumerate(range(0, H, 92)):
        poly(ctx, [(0, y + 84), (W, y + 84), (W, y + 92), (0, y + 92)], hx("8E6238"))
        if k % 2: poly(ctx, [(0, y), (W, y), (W, y + 30), (0, y + 30)], hx("C69460"))
    sx = 870 if not flip else 210
    # krāsns ar akmeņiem
    poly(ctx, [(sx - 170, 1050), (sx + 170, 1050), (sx + 180, H), (sx - 180, H)], hx("2E2B29"))
    for k, (dx, dy, r) in enumerate([(-110, 1040, 46), (-40, 1015, 52), (40, 1030, 50), (110, 1045, 44), (-75, 985, 40), (10, 975, 44), (85, 990, 40)]):
        poly(ctx, oct_(sx + dx, dy, r, 0.8), (hx("6E6A66"), hx("58544F"), hx("7E7974"))[k % 3])
    # lampa ar koka režģi
    lx = 130 if not flip else 950   # lampa zem POV teksta (y > 600)
    poly(ctx, oct_(lx, 740, 85, 1.1), hx("F2C27A"))
    for d in (-45, 0, 45): poly(ctx, [(lx + d - 9, 646), (lx + d + 9, 646), (lx + d + 9, 834), (lx + d - 9, 834)], hx("7A5230"))
    # tvaiks
    for k in range(4):
        y = 1000 - ((t * 90 + k * 160) % 640)
        a = 0.18 * math.sin(math.pi * ((t * 90 + k * 160) % 640) / 640)
        ctx.set_source_rgba(1, 1, 1, a)
        for (dx, r) in ((-60, 70), (20, 90), (90, 60)):
            ctx.arc(sx + dx + 30 * math.sin(t + k), y, r, 0, 2 * math.pi); ctx.fill()

def scene_mei(ctx, t, rel, info):
    o = info["opts"]; turn = -0.25
    if "turn" in o: a, b, sec = o["turn"]; turn = lerp_e(a, b, rel / sec)
    if o.get("look_cam"): turn = lerp_e(-0.25, 0.0, rel / 0.5)
    bg_pirts(ctx, False, t)
    draw_char(ctx, MEI_P, 540, 975, 1.18, info["mouth"], info["expr"] or "neutral", is_blink(t, 0.3),
              look=turn, tilt=info["idle"], turn=turn, bob=info["bob"])
    towel(ctx, MEI_P)

def scene_erv(ctx, t, rel, info):
    o = info["opts"]; turn = 0.3
    if "turn" in o: a, b, sec = o["turn"]; turn = lerp_e(a, b, rel / sec)
    if o.get("look_cam"): turn = lerp_e(0.3, 0.0, rel / 0.5)
    bg_pirts(ctx, True, t)
    draw_char(ctx, ERV_P, 540, 975, 1.18, info["mouth"], info["expr"] or "smug", is_blink(t, 0.7),
              look=turn, tilt=info["idle"], turn=turn, bob=info["bob"])
    towel(ctx, ERV_P)

def scene_akmeni(ctx, t, rel, info):
    """Ervīns uzmet garu: kauss ar ūdeni pār akmeņiem, tvaika mākonis."""
    poly(ctx, [(0, 0), (W, 0), (W, H), (0, H)], hx("B88452"))
    for y in range(0, H, 92): poly(ctx, [(0, y + 84), (W, y + 84), (W, y + 92), (0, y + 92)], hx("8E6238"))
    poly(ctx, [(140, 1150), (940, 1150), (980, H), (100, H)], hx("2E2B29"))
    for k in range(14):
        x = 210 + (k % 7) * 110 + (k // 7) * 50; y = 1130 - (k // 7) * 80
        poly(ctx, oct_(x, y, 62, 0.8), (hx("6E6A66"), hx("58544F"), hx("7E7974"))[k % 3])
    ang = lerp_e(-0.15, 0.45, rel / 0.35)
    ctx.save(); ctx.translate(700, 840); ctx.rotate(ang)
    poly(ctx, [(0, -16), (460, -16), (460, 16), (0, 16)], hx("7A5230"))       # kauss: kāts pa labi, trauks virs akmeņiem
    poly(ctx, oct_(-50, 0, 75, 0.75), hx("8E6238")); poly(ctx, oct_(-50, -12, 55, 0.4), hx("5C3E22"))
    poly(ctx, [(300, -60), (420, -70), (430, 70), (310, 60)], ERV["skin"])   # Ervīna roka (ādas krāsa no definīcijas)
    ctx.restore()
    if rel > 0.3:
        k = min(1, (rel - 0.3) / 0.6)
        for j, (dx, r) in enumerate([(-200, 160), (0, 220), (200, 170), (-90, 140), (110, 150)]):
            ctx.set_source_rgba(1, 1, 1, 0.55 * k)
            ctx.arc(540 + dx, 1060 - 330 * k - j * 30, r * (0.6 + 0.5 * k), 0, 2 * math.pi); ctx.fill()

def scene_telefons(ctx, t, rel, info):
    """Ervīns pirtī parāda sistēmu telefonā (shēma bez sīka teksta)."""
    bg_pirts(ctx, True, t)
    ctx.save(); ctx.translate(540, 880); ctx.rotate(0.05); ctx.scale(0.86, 0.86)
    poly(ctx, [(-300, -440), (300, -440), (300, 440), (-300, 440)], hx("101113"))
    poly(ctx, [(-270, -405), (270, -405), (270, 405), (-270, 405)], hx("F2F3F4"))
    poly(ctx, [(-270, -405), (270, -405), (270, -270), (-270, -270)], hx("1E2A36"))
    ctx.select_font_face("Archivo Black"); ctx.set_font_size(78); ctx.set_source_rgb(*WHITE)
    e = ctx.text_extents("ŠONEDĒĻ"); ctx.move_to(-e[4] / 2 - e[0], -312); ctx.show_text("ŠONEDĒĻ")
    n = int(min(6, 1 + rel * 7))
    for k in range(n):
        y = -230 + k * 100
        poly(ctx, [(-240, y), (240, y), (240, y + 78), (-240, y + 78)], WHITE)
        poly(ctx, [(-220, y + 28), (40, y + 28), (40, y + 48), (-220, y + 48)], hx("B4BABE"))
        chip = ORG if k == 0 else (hx("4ADE80") if k % 2 else hx("C8CCCE"))   # vienīgais oranžais akcents kadrā
        poly(ctx, [(90, y + 22), (220, y + 22), (220, y + 56), (90, y + 56)], chip)
    ctx.restore()
    poly(ctx, [(700, 1110), (860, 1080), (900, 1330), (720, 1290)], ERV["skin"])
    poly(ctx, [(690, 1110), (760, 1100), (770, 1140), (690, 1155)], ERV["skin_l"])
    poly(ctx, [(690, 1320), (930, 1290), (1080, 1630), (1080, H), (760, H)], ERV["skin_d"])

def sfx_akmeni(add, s, dur, rng):
    L = int(1.2 * 44100); x = np.arange(L) / 44100
    hiss = rng.standard_normal(L) * np.exp(-x * 2.2) * np.clip((x - 0.3) * 8, 0, 1)
    add(s, 0.35 * hiss)

def sfx_telefons(add, s, dur, rng):
    for k in range(3):
        x = np.arange(int(0.08 * 44100)) / 44100
        add(s + 0.15 + k * 0.18, 0.25 * np.sin(2 * np.pi * (880 + k * 220) * x) * np.exp(-x * 30))

SHOTS = [
    ("mei", "MEISTARS", "Rīt astoņi darbi…", 1.8, "worried"),
    ("mei", "MEISTARS", "Un viss ir kladē.", 1.6, "angry"),
    ("erv", "ERVINS", "Un kur ir klade?", 1.5, "smug"),
    ("mei", "MEISTARS", "Mašīnā.", 1.2, "worried", {"turn": (-0.25, -0.6, 0.4)}),
    ("erv", "ERVINS", "Un mašīna?", 1.2, "neutral"),
    ("mei", "MEISTARS", "Pie sievas.", 1.4, "shock"),
    ("akmeni", None, "", 1.4, ""),
    ("erv", "ERVINS", "Dzirdēji par NexPact?", 1.8, "smug", {"turn": (0.8, 0.3, 0.4)}),
    ("mei", "MEISTARS", "Nē. Kas tas?", 1.4, "worried"),
    ("erv", "ERVINS", "Viņi taisa sistēmas", 1.6, "neutral"),
    ("telefons", "ERVINS", "pēc tava darba procesa.", 2.0, ""),
    ("mei", "MEISTARS", "Var arī telefonā?!", 1.6, "shock"),
    ("erv", "ERVINS", "Var.", 1.2, "smug"),
    ("mei", "MEISTARS", "…Uzmet vēl garu.", 2.0, "smug", {"look_cam": True}),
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
    render(SHOTS, pov=["POV: pirts, bet", "galvā rītdienas darbi"], out=sys.argv[1],
           scenes={"mei": scene_mei, "erv": scene_erv, "akmeni": scene_akmeni, "telefons": scene_telefons},
           sfx={"akmeni": sfx_akmeni, "telefons": sfx_telefons},
           accent_words=("kladē", "NexPact"), voice_files=vf,
           end_head=[("DARBI", WHITE), ("NEDZĪVO", WHITE), ("KLADĒ", ORG)],
           end_body=["Raksti TERMIŅI –", "parādīsim sistēmu."])
