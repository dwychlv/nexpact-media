# Stāsts J1: "Jānis atvaļinājumā" (sērija "Jānis", FORMĀTS v3: ~14 s) - v2 pēc Ervīna "uzlabo stāstu"
# 0 s: Jānis pludmalē, zvana telefons -> zvani eskalē (termiņš, parole, inspektors pie durvīm)
# -> Jānis iemet telefonu jūrā -> sistēma 3 s -> puanta: "...Kāpēc neviens nezvana?" -> jautājums.
# Sistēmai tikai vispārīgais: viss vienuviet, redzams visai komandai.
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dzinejs import *

def bg_pludmale(ctx, t, horizon=880, palm_x=190):
    poly(ctx, [(-600, -600), (W + 600, -600), (W + 600, horizon), (-600, horizon)], hx("7EC1E8"))   # debesis (ar rezervi kameras šūpošanai)
    poly(ctx, [(-600, horizon - 260), (W + 600, horizon - 260), (W + 600, horizon), (-600, horizon)], hx("94CDEC"))
    poly(ctx, oct_(880, 780, 70), hx("F7D046")); poly(ctx, oct_(880, 780, 50), hx("FBE27A"))   # saule (zem POV arī plānajā kadrā)
    poly(ctx, [(-600, horizon), (W + 600, horizon), (W + 600, horizon + 220), (-600, horizon + 220)], hx("1F6FA8"))   # jūra
    for k in range(5):
        x = (k * 260 + t * 60) % (W + 200) - 100
        poly(ctx, [(x, horizon + 60 + k * 30), (x + 140, horizon + 56 + k * 30), (x + 140, horizon + 66 + k * 30), (x, horizon + 70 + k * 30)], hx("5BAEE0"))
    poly(ctx, [(-600, horizon + 220), (W + 600, horizon + 220), (W + 600, H + 700), (-600, H + 700)], hx("E9C98B"))   # smiltis
    poly(ctx, [(-600, horizon + 210), (W + 600, horizon + 205), (W + 600, horizon + 235), (-600, horizon + 240)], hx("F4EEDC"))  # putas
    # palma kreisajā pusē
    poly(ctx, [(palm_x - 100, H), (palm_x - 60, H), (palm_x + 10, 700), (palm_x - 12, 700)], hx("7A5532"))
    for ang in (-2.7, -2.1, -1.4, -0.7, -0.1):
        ctx.save(); ctx.translate(palm_x, 690); ctx.rotate(ang)
        poly(ctx, [(0, -16), (230, -36), (260, 0), (230, 28), (0, 16)], hx("3E8E4A")); ctx.restore()

def phone_hand(ctx, c, ring=0.0):
    """Tuvplānā: Jāņa roka ar telefonu pie auss (krāsas no definīcijas)."""
    sh = 6 * math.sin(ring * 80) if ring else 0
    ctx.save(); ctx.translate(540, 975); ctx.scale(1.18, 1.18)
    sl = c["top_l"]
    poly(ctx, [(470, 1200), (330, 1200), (205, 190), (300, 160)], sl)
    poly(ctx, [(205, 205), (300, 175), (306, 205), (212, 235)], c["top_d"])
    ctx.translate(sh, 0)
    poly(ctx, [(190, -120), (262, -120), (262, 120), (190, 120)], hx("111214"))
    poly(ctx, [(198, -108), (254, -108), (254, 108), (198, 108)], hx("2A2E34"))
    poly(ctx, [(205, 60), (290, 40), (305, 175), (215, 205)], c["skin"])
    poly(ctx, [(196, 20), (226, 14), (232, 70), (202, 76)], c["skin_d"])
    ctx.restore()
    if ring:
        for k in range(2):
            r = 40 + ((ring * 300 + k * 60) % 120); a = max(0, 1 - (r - 40) / 120)
            ctx.set_source_rgba(*WHITE, 0.8 * a); ctx.set_line_width(9)
            ctx.arc(860, 930, r, -0.9, 0.9); ctx.stroke()

HIP = (600, 1430); RS = 0.34   # Jāņa gurnu punkts un mērogs sauļošanās krēslā

def scene_janis(ctx, t, rel, info):
    """Jānis PILNĀ AUGUMĀ sauļojas krēslā pludmalē. opts: phone, ring, mood, zoom (1 = plāns kadrs), sweat, talk, look_cam."""
    o = info["opts"]
    z1 = o.get("zoom", 1.0); z0 = o.get("zoom_from", z1)
    z = lerp_e(z0, z1, rel / 0.35)
    # fokuss: plānā kadrā (z=1) viss augums centrā, no z>=1.45 - Jāņa galva centrā
    k = min(1, max(0, (z - 1.0) / 0.45)); k = k * k * (3 - 2 * k)
    fx = 670 * (1 - k) + 262 * k; fy = 1300 * (1 - k) + 1140 * k
    ctx.translate(540, 1050 - 110 * k); ctx.scale(z, z); ctx.translate(-fx, -fy)
    bg_pludmale(ctx, t, palm_x=1330)
    turn = o.get("turn", 0.25)
    if o.get("look_cam"): turn = lerp_e(0.25, 0.0, (rel - 0.6) / 0.4)
    m = info["mouth"] if o.get("talk") else 0
    hc = draw_recline(ctx, JAN, HIP[0], HIP[1], RS, m, o.get("mood", "neutral"), is_blink(t, 0.45),
                      turn=turn, bob=info["bob"] if o.get("talk") else 0, phone=o.get("phone", False))
    if o.get("sweat"):
        dy = (rel * 40) % 26
        poly(ctx, [(hc[0] - 48, hc[1] - 50 + dy), (hc[0] - 41, hc[1] - 36 + dy), (hc[0] - 48, hc[1] - 28 + dy), (hc[0] - 55, hc[1] - 36 + dy)], hx("BFE6FF"))
    if o.get("phone") and o.get("ring") and rel < 0.7:   # zvana viļņi pie telefona
        px, py = hc[0] + 80, hc[1] - 20
        for j in range(2):
            r = 14 + ((rel * 110 + j * 22) % 44); a = max(0, 1 - (r - 14) / 44)
            ctx.set_source_rgba(*WHITE, 0.85 * a); ctx.set_line_width(3.5); ctx.arc(px, py, r, -0.9, 0.9); ctx.stroke()

def scene_metiens(ctx, t, rel, info):
    """Jānis iemet telefonu jūrā: lidojums + šļakatas."""
    bg_pludmale(ctx, t, horizon=980)
    k = min(1, rel / 0.55)
    x = 300 + 520 * k; y = 1500 - 900 * k + 1150 * k * k
    if k < 1:
        ctx.save(); ctx.translate(x, y); ctx.rotate(rel * 14)
        poly(ctx, [(-34, -60), (34, -60), (34, 60), (-34, 60)], hx("111214")); ctx.restore()
    else:
        q = min(1, (rel - 0.55) / 0.5)
        for j in range(9):
            a = -math.pi * (0.15 + 0.7 * j / 8); r = 40 + 180 * q
            poly(ctx, oct_(820 + r * math.cos(a), 1060 + r * math.sin(a) * 1.2 + 260 * q * q, 16 * (1 - q) + 4), WHITE)
        ctx.set_source_rgba(1, 1, 1, 0.8 * (1 - q)); ctx.set_line_width(8)
        ctx.save(); ctx.translate(820, 1070); ctx.scale(1, 0.3); ctx.arc(0, 0, 60 + 160 * q, 0, 2 * math.pi); ctx.restore(); ctx.stroke()
    # Jāņa roka metiena beigās (krāsas no definīcijas)
    poly(ctx, [(120, H), (300, H), (330, 1560), (250, 1520)], JAN["top_l"])
    poly(ctx, oct_(300, 1510, 55), JAN["skin"])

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

def sfx_ring(add, s, dur, rng):
    for k in range(2):
        x = np.arange(int(0.3 * 44100)) / 44100
        add(s + k * 0.38, 0.2 * (np.sign(np.sin(2 * np.pi * 1200 * x)) * (np.sin(2 * np.pi * 18 * x) > 0)))

def sfx_splash(add, s, dur, rng):
    L = int(0.9 * 44100); x = np.arange(L) / 44100
    add(s + 0.5, 0.6 * rng.standard_normal(L) * np.exp(-x * 5) * np.clip(x * 30, 0, 1))
    add(s, 0.15 * np.convolve(rng.standard_normal(L), np.ones(40) / 40, mode="same") * np.sin(np.pi * x / x[-1]))

def sfx_waves(add, s, dur, rng):
    L = int(dur * 44100); x = np.arange(L) / 44100
    add(s, 0.9 * np.convolve(rng.standard_normal(L), np.ones(80) / 80, mode="same") * (0.6 + 0.4 * np.sin(2 * np.pi * x / 2.5)))

def sfx_whoosh(add, s, dur, rng):
    L = int(0.4 * 44100); x = np.arange(L) / 44100
    add(s, 0.25 * np.convolve(rng.standard_normal(L), np.ones(15) / 15, mode="same") * np.sin(np.pi * x / x[-1]))

def sfx_ring_scene(add, s, dur, rng): sfx_ring(add, s, dur, rng); sfx_waves(add, s, dur, rng)

SHOTS = [
    ("zvans1", "KOLEGIS", "Jāni, kad termiņš?", 1.8, "", {"phone": True, "ring": True, "mood": "neutral", "zoom": 1.0}),
    ("zvans2", "KOLEGIS", "Jāni, kāda parole?", 1.6, "", {"phone": True, "ring": True, "mood": "worried", "zoom_from": 1.45, "zoom": 1.6}),
    ("zvans3", "INSPEKTORS", "Jāni, esmu pie durvīm!", 1.8, "", {"phone": True, "ring": True, "mood": "shock", "zoom_from": 1.85, "zoom": 2.0, "sweat": True}),
    ("metiens", None, "", 0.9, ""),
    ("sistema", "ERVINS", "Viss ir sistēmā, Jāni.", 3.0, ""),
    ("janis", "JANIS", "…Kāpēc neviens nezvana?", 2.4, "", {"talk": True, "mood": "worried", "look_cam": True, "zoom_from": 1.0, "zoom": 1.6}),
    ("end", None, "", 1.9, ""),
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
           scenes={"zvans1": scene_janis, "zvans2": scene_janis, "zvans3": scene_janis, "janis": scene_janis,
                   "metiens": scene_metiens, "sistema": scene_sistema},
           sfx={"zvans1": sfx_ring_scene, "zvans2": sfx_ring, "zvans3": sfx_ring, "metiens": sfx_splash,
                "sistema": sfx_whoosh, "janis": sfx_waves},
           accent_words=("nezvana",), voice_files=vf,
           end_head=[("KURŠ JŪSU", WHITE), ("UZŅĒMUMĀ", WHITE), ("IR JĀNIS?", ORG)], end_body=[])
