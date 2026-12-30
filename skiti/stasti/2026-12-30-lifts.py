# Stāsts S9: "Iestrēguši liftā" (sērija "Dzirdēji par NexPact?", vispārīgi) - PILNA AUGUMA skits
# Sistēmai tikai vispārīgais: viss vienuviet, komanda redz pati, pēc tava darba procesa.
# Skita varonis: JAUNAIS (reģistrā, balss Liam). Varoņi pilnā augumā ar draw_full (galva no tās pašas definīcijas).
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dzinejs import *

def bg_lift(ctx, t, dark=0.0, floor="3"):
    poly(ctx, [(0, 0), (W, 0), (W, H), (0, H)], hx("5E646A"))
    poly(ctx, [(120, 200), (960, 200), (960, 1700), (120, 1700)], hx("8A9096"))           # aizmugures siena
    for x in (330, 540, 750): poly(ctx, [(x - 3, 200), (x + 3, 200), (x + 3, 1700), (x - 3, 1700)], hx("767C82"))
    poly(ctx, [(0, 0), (120, 200), (120, 1700), (0, H)], hx("6E747A"))                      # sānu sienas
    poly(ctx, [(W, 0), (960, 200), (960, 1700), (W, H)], hx("666C72"))
    poly(ctx, [(0, H), (120, 1700), (960, 1700), (W, H)], hx("3A3D40"))                     # grīda
    poly(ctx, [(120, 1180), (960, 1180), (960, 1210), (120, 1210)], hx("B4BABE"))           # margas
    poly(ctx, [(0, 0), (W, 0), (960, 200), (120, 200)], hx("D8DCDE"))                       # griestu gaisma
    # stāvu tablo virs galvām (zem POV teksta)
    poly(ctx, [(470, 500), (610, 500), (610, 600), (470, 600)], hx("141516"))
    ctx.select_font_face("Archivo Black"); ctx.set_font_size(70); ctx.set_source_rgb(*hx("D23B2F"))
    e = ctx.text_extents(floor); ctx.move_to(540 - e[4] / 2 - e[0], 550 + e[3] / 2); ctx.show_text(floor)
    # pogu panelis
    poly(ctx, [(990, 760), (1060, 770), (1060, 1180), (990, 1170)], hx("9AA0A6"))
    for k in range(6): poly(ctx, oct_(1025, 810 + k * 62, 18), hx("E8EAEC") if k != 2 else hx("F2D04A"))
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
    draw_full(ctx, JAUNAIS, 290, 1830, 0.5, m if spk == "J" else 0, o.get("j", "neutral"), is_blink(t, .3),
              turn=o.get("jt", 0.3), tilt=info["idle"] * 0.5, bob=info["bob"] if spk == "J" else 0, arms=o.get("ja", "down"))
    draw_full(ctx, ERV, 790, 1830, 0.5, m if spk == "E" else 0, o.get("e", "neutral"), is_blink(t, .7),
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
    ("lift", "JAUNAIS", "Te nav zonas!", 1.8, "", {"spk": J, "state": "stuck", "j": "angry", "ja": "phone", "jt": -0.3, "zoom": (290, 1.35)}),
    ("lift", "JAUNAIS", "Klienti gaida atbildes!", 2.2, "", {"spk": J, "state": "stuck", "j": "worried", "jt": 0.5}),
    ("lift", "JAUNAIS", "Grafiks ir pielikumā!", 2.0, "", {"spk": J, "state": "stuck", "j": "angry", "jt": 0.5}),
    ("lift", "ERVINS", "Dzirdēji par NexPact?", 2.2, "", {"spk": E, "state": "stuck", "e": "smug", "j": "worried", "jt": 0.5, "zoom": (790, 1.3)}),
    ("lift", "JAUNAIS", "…Tagad?!", 1.6, "", {"spk": J, "state": "stuck", "j": "shock", "jt": 0.5, "zoom": (290, 1.4)}),
    ("lift", "ERVINS", "Viņi taisa sistēmas", 1.9, "", {"spk": E, "state": "stuck", "e": "neutral", "j": "worried", "jt": 0.5}),
    ("lift", "ERVINS", "pēc tava darba procesa.", 2.1, "", {"spk": E, "state": "stuck", "e": "smug", "j": "worried", "jt": 0.5, "zoom": (790, 1.3)}),
    ("lift", "ERVINS", "Komanda visu redz pati.", 2.2, "", {"spk": E, "state": "stuck", "e": "smug", "j": "neutral", "jt": 0.5}),
    ("ding", None, "", 1.6, "", {"state": "restart", "floor": "4", "j": "shock", "e": "smug", "jt": 0.0}),
    ("lift", "ERVINS", "Ātrāk nekā tavs e-pasts.", 2.4, "", {"spk": E, "floor": "4", "e": "smug", "et": 0.0, "j": "shock", "jt": 0.5, "zoom": (790, 1.35)}),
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
