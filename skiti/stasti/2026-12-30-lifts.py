# Stāsts S9: "Iestrēguši liftā" (sērija "Dzirdēji par NexPact?", vispārīgi) - PILNA AUGUMA skits
# Sistēmai tikai vispārīgais: viss vienuviet, komanda redz pati, pēc tava darba procesa.
# Skita varonis: JAUNAIS (reģistrā, balss Liam). Varoņi pilnā augumā ar draw_full (galva no tās pašas definīcijas).
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dzinejs import *

def bg_lift(ctx, t, dark=0.0, floor="3"):
    # kabīne perspektīvā: aizmugures siena 140..940, griesti līdz y 230, grīda no y 1720
    poly(ctx, [(0, 0), (W, 0), (W, H), (0, H)], hx("4E5358"))
    BX0, BX1, BY0, BY1 = 140, 940, 230, 1720
    for i in range(4):   # aizmugures sienas tērauda paneļi ar gaismas atspīdumu
        x0 = BX0 + i * 200; x1 = x0 + 200
        poly(ctx, [(x0, BY0), (x1, BY0), (x1, BY1), (x0, BY1)], hx("8C9298") if i % 2 == 0 else hx("858B91"))
        poly(ctx, [(x0 + 40, BY0), (x0 + 70, BY0), (x0 + 70, BY1), (x0 + 40, BY1)], hx("9AA0A6"))
        poly(ctx, [(x1 - 4, BY0), (x1, BY0), (x1, BY1), (x1 - 4, BY1)], hx("6A7076"))
    poly(ctx, [(0, 0), (BX0, BY0), (BX0, BY1), (0, H)], hx("70767C"))     # kreisā siena
    poly(ctx, [(0, 300), (BX0, 420), (BX0, 1500), (0, 1700)], hx("787E84"))
    poly(ctx, [(W, 0), (BX1, BY0), (BX1, BY1), (W, H)], hx("62686E"))     # labā siena
    # grīda ar flīzēm
    poly(ctx, [(0, H), (BX0, BY1), (BX1, BY1), (W, H)], hx("2E3134"))
    for k in range(1, 4):
        y = BY1 + k * (H - BY1) / 4
        xl = BX0 * (1 - (y - BY1) / (H - BY1)); xr = W - (W - BX1) * (1 - (y - BY1) / (H - BY1))
        poly(ctx, [(xl, y - 2), (xr, y - 2), (xr, y + 2), (xl, y + 2)], hx("3B3F43"))
    for k in range(1, 6):
        xb = BX0 + k * (BX1 - BX0) / 6; xf = k * W / 6
        poly(ctx, [(xb - 2, BY1), (xb + 2, BY1), (xf + 3, H), (xf - 3, H)], hx("3B3F43"))
    # griesti ar iebūvētām gaismām
    poly(ctx, [(0, 0), (W, 0), (BX1, BY0), (BX0, BY0)], hx("C9CDD0"))
    for gx in (330, 540, 750):
        poly(ctx, oct_(gx, 130, 46, 0.45), hx("FFF8E6")); poly(ctx, oct_(gx, 130, 30, 0.45), WHITE)
    # margas uz aizmugures sienas
    poly(ctx, [(BX0, 1150), (BX1, 1150), (BX1, 1178), (BX0, 1178)], hx("C4C9CD"))
    poly(ctx, [(BX0, 1178), (BX1, 1178), (BX1, 1186), (BX0, 1186)], hx("5E6469"))
    for x in (BX0 + 30, BX1 - 30): poly(ctx, [(x - 8, 1150), (x + 8, 1150), (x + 8, 1230), (x - 8, 1230)], hx("A8AEB2"))
    # stāvu tablo (zem POV teksta)
    poly(ctx, [(462, 494), (618, 494), (618, 606), (462, 606)], hx("2A2D30"))
    poly(ctx, [(472, 504), (608, 504), (608, 596), (472, 596)], hx("101112"))
    ctx.select_font_face("Archivo Black"); ctx.set_font_size(70); ctx.set_source_rgb(*hx("D23B2F"))
    e = ctx.text_extents(floor); ctx.move_to(540 - e[4] / 2 - e[0], 550 + e[3] / 2); ctx.show_text(floor)
    # pogu panelis labajā sienā
    poly(ctx, [(975, 760), (1050, 772), (1050, 1190), (975, 1180)], hx("9CA2A8"))
    poly(ctx, [(975, 760), (985, 761), (985, 1181), (975, 1180)], hx("BCC2C6"))
    for k in range(6):
        poly(ctx, oct_(1013, 812 + k * 62, 19), hx("6A7076"))
        poly(ctx, oct_(1013, 810 + k * 62, 15), hx("E8EAEC") if k != 2 else hx("F2D04A"))
    if dark > 0:
        ctx.set_source_rgba(0, 0, 0, dark); ctx.rectangle(0, 0, W, H); ctx.fill()

def scene_lift(ctx, t, rel, info):
    o = info["opts"]; spk = o.get("spk"); m = info["mouth"]
    state = o.get("state", "ok")
    dy = 0
    if state == "jolt": dy = 26 * math.sin(rel * 55) * max(0, 1 - rel / 0.5)
    if state == "restart": dy = 12 * math.sin(rel * 40) * max(0, 1 - rel / 0.4)
    dark = 0.0
    if state in ("jolt", "stuck"):
        dark = 0.35 + (0.25 if int(t * 9) % 7 == 0 else 0)
    ctx.save(); ctx.translate(0, dy)
    if "zoom" in o:   # viegls pietuvinājums runātājam (pilns augums paliek kadrā līdz ceļiem)
        zx, zf = o["zoom"]; zf = lerp_e(1.0, zf, rel / 0.35)
        ctx.translate(zx, 560); ctx.scale(zf, zf); ctx.translate(-zx, -560)   # centrs tablo līmenī, lai tas nepalien zem POV
    bg_lift(ctx, t, dark, o.get("floor", "3"))
    fl = 0.3 * dark   # varoņi tumsā arī mazliet tumšāki
    draw_full(ctx, JAUNAIS, 300, 1840, 0.4, m if spk == "J" else 0, o.get("j", "neutral"), is_blink(t, .3),
              turn=o.get("jt", 0.3), tilt=info["idle"] * 0.5, bob=info["bob"] if spk == "J" else 0, arms=o.get("ja", "down"))
    draw_full(ctx, ERV, 780, 1840, 0.4, m if spk == "E" else 0, o.get("e", "neutral"), is_blink(t, .7),
              turn=o.get("et", -0.3), tilt=info["idle"] * 0.5, bob=info["bob"] if spk == "E" else 0, arms=o.get("ea", "cross"))
    if fl > 0: ctx.set_source_rgba(0, 0, 0, fl); ctx.rectangle(0, 0, W, H); ctx.fill()
    ctx.restore()

def sfx_lift(add, s, dur, rng):
    pass

def sfx_jolt(add, s, dur, rng):
    x = np.arange(int(0.5 * 44100)) / 44100
    add(s, 0.7 * np.sin(2 * np.pi * 60 * x) * np.exp(-x * 9) + 0.2 * rng.standard_normal(len(x)) * np.exp(-x * 20))

def sfx_ding(add, s, dur, rng):
    x = np.arange(int(0.8 * 44100)) / 44100
    add(s + 0.4, 0.3 * np.sin(2 * np.pi * 1318 * x) * np.exp(-x * 4))
    add(s + 0.65, 0.3 * np.sin(2 * np.pi * 1046 * x) * np.exp(-x * 4))

J, E = "J", "E"
SHOTS = [
    ("lift", "JAUNAIS", "Viss bizness ir e-pastā.", 2.2, "", {"spk": J, "j": "worried", "ja": "phone", "e": "neutral"}),
    ("jolt", None, "", 1.4, "", {"state": "jolt", "j": "shock", "e": "neutral", "ja": "phone"}),
    ("lift", "JAUNAIS", "Nē, nē, nē!", 1.6, "", {"spk": J, "state": "stuck", "j": "shock", "ja": "phone", "jt": 0.0}),
    ("lift", "JAUNAIS", "Te nav zonas!", 1.8, "", {"spk": J, "state": "stuck", "j": "angry", "ja": "phone", "jt": -0.3, "zoom": (300, 1.35)}),
    ("lift", "JAUNAIS", "Klienti gaida atbildes!", 2.2, "", {"spk": J, "state": "stuck", "j": "worried", "jt": 0.5}),
    ("lift", "JAUNAIS", "Grafiks ir pielikumā!", 2.0, "", {"spk": J, "state": "stuck", "j": "angry", "jt": 0.5}),
    ("lift", "ERVINS", "Dzirdēji par NexPact?", 2.2, "", {"spk": E, "state": "stuck", "e": "smug", "j": "worried", "jt": 0.5, "zoom": (780, 1.3)}),
    ("lift", "JAUNAIS", "…Tagad?!", 1.6, "", {"spk": J, "state": "stuck", "j": "shock", "jt": 0.5, "zoom": (300, 1.4)}),
    ("lift", "ERVINS", "Viņi taisa sistēmas", 1.9, "", {"spk": E, "state": "stuck", "e": "neutral", "j": "worried", "jt": 0.5}),
    ("lift", "ERVINS", "pēc tava darba procesa.", 2.1, "", {"spk": E, "state": "stuck", "e": "smug", "j": "worried", "jt": 0.5, "zoom": (780, 1.3)}),
    ("lift", "ERVINS", "Komanda visu redz pati.", 2.2, "", {"spk": E, "state": "stuck", "e": "smug", "j": "neutral", "jt": 0.5}),
    ("ding", None, "", 1.6, "", {"state": "restart", "floor": "4", "j": "shock", "e": "smug", "jt": 0.0}),
    ("lift", "ERVINS", "Ātrāk nekā tavs e-pasts.", 2.4, "", {"spk": E, "floor": "4", "e": "smug", "et": 0.0, "j": "shock", "jt": 0.5, "zoom": (780, 1.35)}),
    ("end", None, "", 3.6, ""),
]

if __name__ == "__main__":
    vf = {}
    vdir = os.environ.get("BALSIS")
    if vdir:
        for k in range(len(SHOTS)):
            for ext in ("mp3", "wav"):
                p = os.path.join(vdir, f"vo_{k}.{ext}")
                if os.path.exists(p): vf[k] = p
    render(SHOTS, pov=["POV: viss bizness", "tavā e-pastā"], out=sys.argv[1],
           scenes={"lift": scene_lift, "jolt": scene_lift, "ding": scene_lift},
           sfx={"jolt": sfx_jolt, "ding": sfx_ding},
           accent_words=("e-pastā", "NexPact", "e-pasts"), voice_files=vf,
           end_head=[("DARBI", WHITE), ("NEDZĪVO", WHITE), ("E-PASTĀ", ORG)],
           end_body=["Raksti TERMIŅI –", "parādīsim sistēmu."])
