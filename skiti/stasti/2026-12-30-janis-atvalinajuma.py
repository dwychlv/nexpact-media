# Stāsts J1: "Jānis atvaļinājumā" (sērija "Jānis", FORMĀTS v3: ~14 s) - v2 pēc Ervīna "uzlabo stāstu"
# 0 s: Jānis pludmalē, zvana telefons -> zvani eskalē (termiņš, parole, inspektors pie durvīm)
# -> Jānis iemet telefonu jūrā -> sistēma 3 s -> puanta: "...Kāpēc neviens nezvana?" -> jautājums.
# Sistēmai tikai vispārīgais: viss vienuviet, redzams visai komandai.
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dzinejs import *
from dzinejs import _shade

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

# ---------- SKATS NO AIZMUGURES (labajā pusē): Jānis sēž krēslā, kājas pret jūru ----------
def back_head(ctx, c, cx, cy, sc, look=0.0):
    """Varoņa pakausis no definīcijas krāsām: apaļš galvaskauss ar matiem, ausis, īss kakls, briļļu kājiņa."""
    f = {**FACE_DEFAULT, **c.get("face", {})}
    ctx.save(); ctx.translate(cx, cy); ctx.scale(sc * f["hw"], sc); ctx.rotate(look)
    P = lambda pts, col: poly(ctx, pts, col)
    nk = f["nk"]
    P([(-78 * nk, 150), (78 * nk, 150), (88 * nk, 280), (-88 * nk, 280)], c["skin_d"])                  # īss kakls
    P([(-10 * nk, 150), (78 * nk, 150), (88 * nk, 280), (0, 280)], c["skin"])
    for sg, col in ((-1, c["skin_d"]), (1, c["skin"])):                                                  # ausis
        P([(sg * 192, -30), (sg * 232, -46), (sg * 238, 34), (sg * 196, 58)], col)
        P([(sg * 200, -14), (sg * 220, -24), (sg * 224, 22), (sg * 202, 36)], c["skin_dd"])
    rnd = lambda r, sy, n=14, a0=0: [(r * math.cos(a0 + 2 * math.pi * i / n), r * sy * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]
    P([(x, y - 20) for x, y in rnd(205, 1.13)], c["skin_d"])                                             # galvaskauss
    P([(-120, 120), (120, 120), (80, 205), (-80, 205)], c["skin"])                                       # pakauša āda
    P([(-110, 150), (110, 150), (70, 205), (-70, 205)], c["skin_d"])
    arc = [(212 * math.cos(a), 233 * math.sin(a) - 34) for a in np.linspace(math.pi, 2 * math.pi, 15)]
    hair = arc + [(216, 60), (180, 122), (90, 138), (0, 142), (-90, 138), (-180, 122), (-216, 60)]
    P(hair, c["hair"])
    P([p for p in arc if p[0] > -20] + [(216, 60), (180, 122), (90, 138), (-10, 142)], c["hair_l"])       # gaismas puse (labā)
    P([(-212, -34), (-200, -120), (-150, -200), (-110, -150), (-150, 40), (-190, 100), (-216, 60)], c["hair_d"])   # ēnas puse (kreisā)
    P([(30, -150), (90, -190), (140, -120), (100, -110)], _shade(c["hair_l"], 1.06))                                # gaismas atspīdums
    P([(-20, -250), (40, -262), (80, -236), (10, -228)], c["hair_l"])
    P([(-150, 128), (150, 128), (120, 152), (-120, 152)], c["hair_d"])                                    # apcirpta mala
    P([(190, -44), (290, -66), (292, -52), (192, -30)], hx("111214"))                                     # brilles kājiņa (labā)
    ctx.restore()

def phone_screen(ctx, x, y, w, h, n_notif, badge=None, ang=0.0, t=0.0):
    """Telefons ar ekrānu pret skatītāju: paziņojumu joslas (bez sīka teksta) + sarkans skaitītājs."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    poly(ctx, [(-w / 2 - 8, -h / 2 - 8), (w / 2 + 8, -h / 2 - 8), (w / 2 + 8, h / 2 + 8), (-w / 2 - 8, h / 2 + 8)], hx("111214"))
    poly(ctx, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], hx("1E2A36"))
    bh = h * 0.13; gap = h * 0.035
    for i in range(min(n_notif, 6)):
        yy = -h / 2 + gap + i * (bh + gap)
        pop = lerp_e(0.0, 1.0, (t - i * 0.12) / 0.15) if t else 1.0
        if pop <= 0: continue
        poly(ctx, [(-w / 2 + gap, yy), (-w / 2 + gap + (w - 2 * gap) * pop, yy), (-w / 2 + gap + (w - 2 * gap) * pop, yy + bh), (-w / 2 + gap, yy + bh)], hx("EEF0F2"))
        poly(ctx, oct_(-w / 2 + gap + bh * 0.55, yy + bh / 2, bh * 0.32), hx("3FA7D6") if i % 2 else hx("4ADE80"))
        poly(ctx, [(-w / 2 + gap + bh * 1.1, yy + bh * 0.3), (w / 2 - gap * 3, yy + bh * 0.3), (w / 2 - gap * 3, yy + bh * 0.45), (-w / 2 + gap + bh * 1.1, yy + bh * 0.45)], hx("9AA2A6"))
    if badge:
        poly(ctx, oct_(w / 2, -h / 2, w * 0.24), hx("D23B2F"))
        ctx.select_font_face("Archivo Black"); ctx.set_font_size(w * 0.26); ctx.set_source_rgb(*WHITE)
        e = ctx.text_extents(badge); ctx.move_to(w / 2 - e[4] / 2 - e[0], -h / 2 + e[3] / 2); ctx.show_text(badge)
    ctx.restore()

def scene_aizmugure(ctx, t, rel, info):
    """Jānis no aizmugures/labās: sēž krēslā ar kājām pret jūru, pār plecu redzams telefons ar spamu.
    opts: notif (cik paziņojumu), badge, zoom (pietuvinājums uz telefonu), throw (telefons lido jūrā), calm."""
    o = info["opts"]; c = JAN
    z1 = o.get("zoom", 1.0); z0 = o.get("zoom_from", z1); z = lerp_e(z0, z1, rel / 0.35)
    k = min(1, max(0, (z - 1.0) / 0.8))
    fx, fy = 560 * (1 - k) + 760 * k, 1100 * (1 - k) + 980 * k
    ctx.translate(540, 1050 - 100 * k); ctx.scale(z, z); ctx.translate(-fx, -fy)
    bg_pludmale(ctx, t, horizon=860, palm_x=1330)
    # sēdeklis aiziet uz jūras pusi (perspektīvā pa kreisi), uz tā Jāņa izstieptās kājas un pēdas
    poly(ctx, [(305, 1262), (420, 1262), (215, 1092), (150, 1096)], hx("C9CED2"))
    poly(ctx, [(318, 1255), (405, 1255), (220, 1105), (165, 1108)], hx("2C86B0"))
    for k in range(4):
        y = 1240 - k * 38; x = 330 - k * 46
        poly(ctx, [(x, y), (x + 70, y), (x + 50, y - 18), (x - 16, y - 18)], WHITE)
    for (fx_, fy_, ww) in ((206, 1094, 20), (236, 1090, 21)):   # pēdas sēdekļa galā (pirksti uz augšu, pret jūru)
        poly(ctx, [(fx_ - ww / 2, fy_ + 14), (fx_ - ww / 2 + 2, fy_ - 20), (fx_ + ww / 2, fy_ - 24), (fx_ + ww / 2, fy_ + 14)], c["skin"])
        poly(ctx, [(fx_ - ww / 2, fy_ + 14), (fx_ - ww / 2 + 2, fy_ - 20), (fx_ - ww / 2 + 7, fy_ - 21), (fx_ - ww / 2 + 6, fy_ + 14)], c["skin_d"])
    # Jānis: pleci un galva virs atzveltnes
    poly(ctx, [(330, 1260), (380, 1150), (470, 1122), (560, 1132), (660, 1122), (760, 1150), (820, 1260)], c["top"])
    poly(ctx, [(560, 1132), (660, 1122), (760, 1150), (820, 1260), (600, 1260)], c["top_l"])
    poly(ctx, [(500, 1124), (560, 1140), (630, 1124), (560, 1160)], c["top_d"])                            # apkakle
    for (dx, dy) in [(410, 1200), (520, 1230), (690, 1200), (760, 1235), (600, 1185)]:
        poly(ctx, oct_(dx, dy, 13), WHITE); poly(ctx, oct_(dx, dy, 5), hx("F2D04A"))
    look = -0.10 if not o.get("calm") else 0.0
    back_head(ctx, c, 562, 975, 0.56, look=look)
    # atzveltne (aizsedz muguru): svītrota, ar baltu rāmi, nedaudz no labās perspektīvā
    poly(ctx, [(300, 1250), (835, 1262), (820, 1760), (318, 1720)], hx("D8DCDE"))
    for i in range(7):
        x0 = 318 + i * 72; x1 = x0 + 36
        poly(ctx, [(x0, 1262), (x1, 1263), (x1 + 2, 1726 + i * 4), (x0 + 2, 1722 + i * 4)], hx("2C86B0"))
    poly(ctx, [(300, 1250), (835, 1262), (835, 1282), (300, 1270)], WHITE)
    for lx in (330, 800): poly(ctx, [(lx - 10, 1720), (lx + 10, 1724), (lx + 16, 1880), (lx - 4, 1880)], hx("9AA0A6"))
    ctx.save(); ctx.translate(570, 1890); ctx.scale(1, 0.1); ctx.set_source_rgba(0, 0, 0, 0.22); ctx.arc(0, 0, 330, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    # labā roka uz roku balsta ar telefonu pār plecu
    if not o.get("calm"):
        if o.get("throw"):
            q = min(1, rel / 0.5)
            ex, ey = 760 - 80 * q, 960 - 300 * q
            poly(ctx, [(780, 1170), (850, 1160), (ex + 34, ey), (ex - 30, ey + 10)], c["skin"])                 # roka augšup
            poly(ctx, [(820, 1165), (850, 1160), (ex + 34, ey), (ex + 8, ey + 4)], c["skin_d"])
            poly(ctx, [(770, 1130), (850, 1125), (860, 1185), (775, 1195)], c["top_l"])                          # piedurkne
            poly(ctx, oct_(ex + 2, ey - 6, 34), c["skin"])                                                       # plauksta
            if rel < 0.55:
                px = ex - 300 * q; py = ey - 200 * q + 260 * q * q
                ctx.save(); ctx.translate(px, py); ctx.rotate(rel * 16)
                poly(ctx, [(-24, -44), (24, -44), (24, 44), (-24, 44)], hx("111214")); ctx.restore()
            else:
                qq = min(1, (rel - 0.55) / 0.45)
                for j in range(10):
                    a = -math.pi * (0.1 + 0.8 * j / 9); r = 20 + 110 * qq
                    poly(ctx, oct_(390 + r * math.cos(a), 930 + r * math.sin(a) * 1.4 + 90 * qq * qq, 11 * (1 - qq) + 4), WHITE)
                ctx.set_source_rgba(1, 1, 1, 0.9 * (1 - qq)); ctx.set_line_width(7)
                ctx.save(); ctx.translate(390, 940); ctx.scale(1, 0.3); ctx.arc(0, 0, 40 + 120 * qq, 0, 2 * math.pi); ctx.restore(); ctx.stroke()
        else:
            bob = 6 * math.sin(t * 3)
            poly(ctx, [(800, 1260), (862, 1250), (820, 1060 + bob), (770, 1070 + bob)], c["skin"])             # apakšdelms
            poly(ctx, [(840, 1255), (862, 1250), (822, 1062 + bob), (805, 1066 + bob)], c["skin_d"])
            phone_screen(ctx, 790, 985 + bob, 120, 220, o.get("notif", 3), o.get("badge"), ang=0.12,
                         t=rel if o.get("pop") else 0.0)
            poly(ctx, [(770, 1078 + bob), (845, 1068 + bob), (850, 1110 + bob), (775, 1118 + bob)], c["skin"])   # plauksta zem telefona
            poly(ctx, [(842, 1000 + bob), (862, 996 + bob), (866, 1070 + bob), (846, 1074 + bob)], c["skin_d"])  # pirksti telefona sānā
            poly(ctx, [(722, 1040 + bob), (742, 1034 + bob), (748, 1086 + bob), (728, 1092 + bob)], c["skin"])   # īkšķis malā
            if o.get("buzz") and int(t * 12) % 2:
                for sg in (-1, 1): poly(ctx, [(790 + sg * 80, 960), (790 + sg * 92, 960), (790 + sg * 92, 1010), (790 + sg * 80, 1010)], WHITE)

def scene_prieksa(ctx, t, rel, info):
    """Jānis no priekšas tuvplānā: SĒŽ tajā pašā krēslā (svītrota atzveltne aiz pleciem), jūra aiz kameras -> fonā pludmale/kāpas.
    opts: phone, ring, mood, sweat, talk, look_cam, zoom."""
    o = info["opts"]
    z1 = o.get("zoom", 1.0); z0 = o.get("zoom_from", z1); z = lerp_e(z0, z1, rel / 0.3)
    ctx.translate(540, 700); ctx.scale(z, z); ctx.translate(-540, -700)
    # skats pretī jūrai -> aiz Jāņa pludmale, kāpas un priedes
    poly(ctx, [(-600, -600), (W + 600, -600), (W + 600, 900), (-600, 900)], hx("8CCBEE"))
    for k, (x0, w0, h0) in enumerate([(-200, 420, 160), (180, 520, 210), (640, 560, 170)]):
        poly(ctx, [(x0, 900), (x0 + w0 * 0.3, 900 - h0), (x0 + w0 * 0.7, 900 - h0 * 0.9), (x0 + w0, 900)], hx("D9B977") if k % 2 else hx("CFAE6C"))
    for px in (60, 140, 930, 1010):
        poly(ctx, [(px - 6, 900), (px + 6, 900), (px + 4, 720), (px - 4, 720)], hx("6B4A2E"))
        poly(ctx, oct_(px, 700, 46, 1.2), hx("2E6B3A"))
    poly(ctx, [(-600, 880), (W + 600, 880), (W + 600, H + 700), (-600, H + 700)], hx("E9C98B"))
    # krēsla atzveltne aiz pleciem (tā pati svītrotā)
    poly(ctx, [(180, 1060), (900, 1060), (920, H + 100), (160, H + 100)], hx("D8DCDE"))
    for i in range(10):
        x0 = 190 + i * 72; poly(ctx, [(x0, 1070), (x0 + 36, 1070), (x0 + 38, H + 100), (x0 + 2, H + 100)], hx("2C86B0"))
    poly(ctx, [(170, 1050), (910, 1050), (910, 1074), (170, 1074)], WHITE)
    turn = o.get("turn", 0.15)
    if o.get("look_cam"): turn = lerp_e(0.3, 0.0, (rel - 0.4) / 0.4)
    m = info["mouth"] if o.get("talk") else 0
    draw_char(ctx, JAN, 540, 975, 1.18, m, o.get("mood", "neutral"), is_blink(t, 0.45), look=turn, tilt=info["idle"], turn=turn,
              bob=info["bob"] if o.get("talk") else 0)
    if o.get("sweat"):
        dy = (rel * 120) % 80
        poly(ctx, [(395, 820 + dy), (415, 860 + dy), (395, 882 + dy), (375, 860 + dy)], hx("BFE6FF"))
    if o.get("phone"):
        phone_hand(ctx, JAN, rel if (o.get("ring") and rel < 0.6) else 0.0)

def sfx_ping(add, s, dur, rng):
    for k in range(4):
        x = np.arange(int(0.12 * 44100)) / 44100
        add(s + k * 0.33, 0.22 * np.sin(2 * np.pi * (1320 + 220 * (k % 2)) * x) * np.exp(-x * 25))
    sfx_waves(add, s, dur, rng)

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
