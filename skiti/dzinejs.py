"""NexPact pikseļu skitu dzinējs (PS2 / low-poly stils).

Lietošana: stāsta failā (skiti/stasti/GGGG-MM-DD-nosaukums.py):

    import sys; sys.path.insert(0, "skiti")
    from dzinejs import *
    SHOTS = [ ("A", "A", "Kad ugunsdrošības pārbaude?", 2.4, "neutral"), ... , ("end", None, "", 3.6, "") ]
    render(SHOTS, pov=["POV: termiņus", "zina tikai Jānis"], out="reels/....mp4")

Kadrs = (aina, runātājs, teksts, ilgums_s, izteiksme[, opts])
  aina: "A" (Ervīns, koka līstes), "B" (Kolēģis, birojs), "C" (Inspektors, durvis),
        "stare" (Ervīns skatās kamerā, tuvinās), "wide" (Ervīns + Kolēģis, abi pagriežas pret kameru),
        "Btype" (Kolēģis raksta pie datora), "chair" (tukšs Jāņa galds), "phone" (zvans Jānim),
        "postcard" (Jānis pludmalē), "excel" (bloķēta tabula), "door" (klauvē), "end" (beigu kadrs)
        vai jebkura jauna aina no render(scenes={...}).
  runātājs: "A"/"B"/"C"/"phone" vai None (nav balss).
  izteiksme: neutral / angry / worried / smug / shock
  opts (nav obligāts): {"turn": (no, uz, sek)} galvas pagrieziens, {"look_cam": True} pagriežas pret kameru.
Jaunas ainas: scenes={"nosaukums": f(ctx, t, rel, shot)} un sfx={"nosaukums": f(add, start, dur, rng)}.
Pasaule tiek zīmēta 1080x1920 koordinātās; dzinējs to pikseļo. Subtitri un POV ir asi virsū.
"""
import cairocffi as cairo, subprocess, numpy as np, wave, math, sys

W, H, FPS = 1080, 1920, 30
PX = 4                       # pikseļa izmērs: pasaule zīmēta 270x480 un palielināta x4
LW_, LH_ = W // PX, H // PX

def hx(s): s = s.lstrip("#"); return tuple(int(s[i:i+2], 16) / 255 for i in (0, 2, 4))
WHITE = hx("EDF0EF"); ORG = hx("E4551C")

# ---------------- characters ----------------
ERV = dict(style="erv", skin=hx("E9B89A"), skin_l=hx("F5CDB2"), skin_d=hx("CC957C"), skin_dd=hx("A8735E"),
           hair=hx("6B4529"), hair_l=hx("8E6440"), hair_d=hx("45291A"), iris=hx("6F93AE"),
           top=hx("1B1B1D"), top_l=hx("303034"), top_d=hx("0E0E10"), lip=hx("B5706A"))
KOL = dict(style="kol", skin=hx("8C5A3C"), skin_l=hx("A26C4C"), skin_d=hx("704530"), skin_dd=hx("553321"),
           hair=hx("221C19"), hair_l=hx("3E342E"), hair_d=hx("120F0D"), iris=hx("3A2A20"),
           top=hx("2F8F83"), top_l=hx("41A99B"), top_d=hx("226860"), lip=hx("6E3A2E"))
INS = dict(style="ins", skin=hx("D9A47F"), skin_l=hx("E8B994"), skin_d=hx("B98563"), skin_dd=hx("98694C"),
           hair=hx("8A8A8A"), hair_l=hx("A0A0A0"), hair_d=hx("5E5E5E"), iris=hx("5A6E4A"),
           top=hx("6B7075"), top_l=hx("80868B"), top_d=hx("50555A"), lip=hx("A86A5C"))
JAN = dict(style="jan", skin=hx("F0C6A0"), skin_l=hx("F8D6B6"), skin_d=hx("D6A882"), skin_dd=hx("B88A66"),
           hair=hx("D9B45A"), hair_l=hx("EBCB78"), hair_d=hx("B08E3E"), iris=hx("4A6A8A"),
           top=hx("3FA7D6"), top_l=hx("62BCE3"), top_d=hx("2C86B0"), lip=hx("C07A6A"))

def poly(ctx, pts, col, ox=0, oy=0):
    ctx.move_to(ox + pts[0][0], oy + pts[0][1])
    for x, y in pts[1:]: ctx.line_to(ox + x, oy + y)
    ctx.close_path(); ctx.set_source_rgb(*col); ctx.fill()

def mirror(pts): return [(-x, y) for x, y in pts]

def oct_(cx, cy, r, sy=1.0): return [(cx + r * math.cos(a), cy + r * sy * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]

def draw_char(ctx, c, ox, oy, s=1.0, mouth=0.0, expr="neutral", blink=False, look=0.0, tilt=0.0, turn=0.0, bob=0.0):
    ctx.save(); ctx.translate(ox, oy); ctx.scale(s, s)
    P = lambda pts, col: poly(ctx, pts, col)
    # neck
    P([(-80, 180), (80, 180), (88, 340), (-88, 340)], c["skin_d"])
    P([(-75, 240), (75, 240), (82, 292), (-82, 292)], c["skin_dd"])
    # torso
    torso = [(-430, 1150), (-390, 380), (-265, 318), (-98, 296), (-60, 322), (0, 332), (60, 322), (98, 296), (265, 318), (390, 380), (430, 1150)]
    P(torso, c["top"])
    P([(98, 296), (265, 318), (390, 380), (430, 1150), (210, 1150), (150, 390)], c["top_l"])
    P([(-390, 380), (-265, 318), (-200, 330), (-300, 1150), (-430, 1150)], c["top_d"])
    if c["style"] == "erv":   # crew-neck band
        P([(-100, 292), (-60, 318), (0, 328), (60, 318), (100, 292), (106, 306), (62, 334), (0, 346), (-62, 334), (-106, 306)], c["top_l"])
    elif c["style"] == "kol":  # hoodie strings + hood
        P([(-150, 300), (-98, 296), (-60, 322), (0, 332), (60, 322), (98, 296), (150, 300), (120, 360), (0, 380), (-120, 360)], c["top_d"])
        P([(-40, 360), (-30, 360), (-30, 470), (-40, 470)], WHITE); P([(30, 360), (40, 360), (40, 470), (30, 470)], WHITE)
    elif c["style"] == "ins":  # hi-vis vest
        V = hx("D9E021"); Vd = hx("B5BB18"); R = hx("C9CED2")
        P([(-330, 360), (-150, 315), (-70, 330), (-150, 1150), (-380, 1150)], V)
        P([(330, 360), (150, 315), (70, 330), (150, 1150), (380, 1150)], Vd)
        P([(-370, 470), (-110, 470), (-100, 500), (-375, 500)], R); P([(370, 470), (110, 470), (100, 500), (375, 500)], R)
    elif c["style"] == "jan":  # flower dots
        for (dx, dy) in [(-250, 420), (-150, 520), (-300, 560), (180, 430), (280, 520), (120, 560), (-60, 450), (40, 540)]:
            P(oct_(dx, dy, 18), WHITE)
    ctx.save(); ctx.translate(0, bob); ctx.translate(0, 230); ctx.rotate(tilt); ctx.translate(0, -230)
    turn = max(-1.0, min(1.0, turn))
    hs = turn * 6      # skull + hair shift together, so the hairline always sits on the head
    fs = turn * 34     # eyes, nose and mouth move further (3/4 view)
    ctx.save(); ctx.translate(hs, 0)
    # ears: the ear on the side the face turns towards narrows and tucks behind the head
    wl = 1 - max(0.0, -turn) * 0.85; wr = 1 - max(0.0, turn) * 0.85
    P([(-202, -40), (-202 - 44 * wl, -62), (-202 - 50 * wl, 38), (-200, 70)], c["skin_d"])
    P([(202, -40), (202 + 44 * wr, -62), (202 + 50 * wr, 38), (200, 70)], c["skin"])
    P([(-204, -24), (-204 - 26 * wl, -36), (-204 - 30 * wl, 24), (-203, 40)], c["skin_dd"])
    P([(204, -24), (204 + 26 * wr, -36), (204 + 30 * wr, 24), (203, 40)], c["skin_d"])
    # head: the light/shadow ridge follows the nose
    jaw = 1.08 if c["style"] == "kol" else 1.0
    head = [(-150, -235), (150, -235), (200, -120), (208, 10), (175 * jaw, 150), (75 * jaw, 245), (-75 * jaw, 245), (-175 * jaw, 150), (-208, 10), (-200, -120)]
    P(head, c["skin"])
    r = fs - hs
    P([(r, -235), (150, -235), (200, -120), (208, 10), (175 * jaw, 150), (75 * jaw, 245), (r * 0.5, 245)], c["skin_l"])
    P([(-208, 10), (-175 * jaw, 150), (-75 * jaw, 245), (-40 + r * 0.5, 245), (-110 + r, 140), (-150 + r * 0.7, 30)], c["skin_d"])
    P([(208, 10), (175 * jaw, 150), (75 * jaw, 245), (110 + r, 150), (160 + r * 0.5, 40)], c["skin"])
    ctx.restore(); ctx.save(); ctx.translate(fs, 0)
    P([(-130, -50), (-30, -55), (-35, 5), (-125, 5)], c["skin_d"])
    P([(30, -55), (130, -50), (125, 5), (35, 5)], c["skin"])
    # nose
    P([(-12, -30), (12, -30), (22, 72), (-22, 72)], c["skin_l"])
    P([(-12, -30), (-22, 72), (-46, 86), (-30, 40)], c["skin_d"])
    P([(-42, 86), (42, 86), (26, 102), (-26, 102)], c["skin_dd"])
    # eyes
    look = max(-1.0, min(1.0, look))
    for sgn in (-1, 1):
        ex = sgn * 82
        if blink:
            P([(ex - 32, -30), (ex + 32, -30), (ex + 30, -24), (ex - 30, -24)], c["hair_d"])
        else:
            P([(ex - 30, -30), (ex - 16, -43), (ex + 16, -43), (ex + 30, -30), (ex + 16, -19), (ex - 16, -19)], hx("F2F2F0"))
            P(oct_(ex + look * 12, -31, 11.5), c["iris"])
            P(oct_(ex + look * 12, -31, 5), hx("111111"))
            P([(ex - 33, -31), (ex - 17, -47), (ex + 17, -47), (ex + 33, -31), (ex + 17, -42), (ex - 17, -42)], hx("2A1A12"))
    # brows
    btilt = {"neutral": 0, "angry": 14, "worried": -12, "smug": -4}.get(expr, 0)
    for sgn in (-1, 1):
        inner = sgn * 38; outer = sgn * 130
        P([(outer, -70), (inner, -82 + btilt), (inner, -66 + btilt), (outer, -56)], c["hair_d"])
    # mouth
    if mouth > 0.08:
        h = 10 + 36 * mouth
        P([(-48, 140), (48, 140), (38, 140 + h), (-38, 140 + h)], hx("3A1515"))
        P([(-42, 141), (42, 141), (40, 152), (-40, 152)], hx("F0F0EE"))
    elif expr == "shock":
        P(oct_(0, 165, 24, 1.2), hx("3A1515"))
    elif expr == "smug":
        P([(-55, 152), (0, 156), (60, 138), (64, 130), (0, 146), (-58, 145)], c["lip"])
    else:
        P([(-55, 150), (0, 157), (55, 146), (60, 140), (0, 149), (-58, 144)], c["lip"])
        P([(-18, 166), (18, 166), (12, 171), (-12, 171)], c["skin_d"])
    ctx.restore(); ctx.save(); ctx.translate(hs, 0)
    # hair / headwear
    st = c["style"]
    if st == "erv":
        P([(-205, -48), (-206, -160), (-172, -250), (-92, -300), (0, -320), (100, -314), (176, -262), (210, -170), (205, -48),
           (192, -112), (150, -166), (60, -192), (-30, -190), (-120, -172), (-182, -122)], c["hair"])
        P([(-70, -298), (30, -350), (135, -308), (70, -290), (-10, -300)], c["hair_l"])
        P([(0, -320), (100, -314), (60, -252), (-20, -262)], c["hair_l"])
        P([(30, -350), (135, -308), (176, -262), (150, -280)], c["hair_d"])
        P([(-205, -48), (-206, -160), (-182, -122)], c["hair_d"]); P([(205, -48), (210, -170), (192, -112)], c["hair"])
    elif st == "kol":
        P([(-206, -80), (-200, -200), (-140, -276), (-50, -302), (50, -302), (140, -276), (200, -200), (206, -80),
           (172, -150), (80, -186), (-80, -186), (-172, -150)], c["hair"])
        for (bx, by) in [(-150, -240), (-80, -280), (0, -290), (80, -280), (150, -240), (-110, -210), (40, -230), (120, -200)]:
            P(oct_(bx, by, 16), c["hair_l"])
        G = hx("8A9096"); Gd = hx("5C6268")
        ctx.set_line_width(16); ctx.set_source_rgb(*G)
        ctx.save(); ctx.translate(0, -30); ctx.scale(1, 280 / 230); ctx.arc(0, 0, 230, math.pi, 0); ctx.restore(); ctx.stroke()
        P([(-262, -66), (-198, -66), (-198, 64), (-262, 64)], Gd); P([(198, -66), (262, -66), (262, 64), (198, 64)], Gd)
        ctx.set_line_width(12); ctx.set_source_rgb(*Gd); ctx.move_to(230, 60); ctx.line_to(100, 172); ctx.stroke()
        P(oct_(92, 176, 14), hx("2A2E32"))
    elif st == "ins":
        Hm = WHITE; Hd = hx("C4C9CC")
        P([(-238, -126), (-222, -240), (-140, -322), (0, -346), (140, -322), (222, -240), (238, -126)], Hm)
        P([(-238, -126), (-222, -240), (-140, -322), (0, -346), (0, -126)], Hd)
        P([(-268, -138), (268, -138), (262, -110), (-262, -110)], hx("B0B6BA"))
        P([(-20, -344), (20, -344), (24, -136), (-24, -136)], hx("DADDE0"))
    elif st == "jan":
        P([(-205, -48), (-204, -190), (-130, -290), (0, -320), (130, -295), (206, -200), (205, -48), (150, -170), (60, -150), (-40, -175), (-140, -150)], c["hair"])
        P([(-60, -300), (60, -318), (20, -250)], c["hair_l"])
        # sunglasses over eyes
        for sgn in (-1, 1):
            P([(sgn * 30, -55), (sgn * 135, -55), (sgn * 125, 0), (sgn * 40, 0)], hx("101010"))
        P([(-30, -45), (30, -45), (30, -35), (-30, -35)], hx("101010"))
    ctx.restore(); ctx.restore()
    ctx.restore()

# ---------------- backgrounds ----------------
def bg_wood(ctx):
    poly(ctx, [(0, 0), (W, 0), (W, H), (0, H)], hx("3B2B1F"))
    for x in range(-20, W, 76):
        poly(ctx, [(x, 0), (x + 46, 0), (x + 46, H), (x, H)], hx("7C5B3F"))
        poly(ctx, [(x + 34, 0), (x + 46, 0), (x + 46, H), (x + 34, H)], hx("94704E"))
    # lantern
    poly(ctx, oct_(950, 720, 85, 1.15), hx("B8652F")); poly(ctx, oct_(950, 720, 50, 1.15), hx("F0A65A"))
    poly(ctx, [(944, 0), (956, 0), (956, 622), (944, 622)], hx("1A1410"))

def bg_office(ctx):
    poly(ctx, [(0, 0), (W, 0), (W, H), (0, H)], hx("24282D"))
    poly(ctx, [(60, 330), (1020, 330), (1020, 1000), (60, 1000)], hx("3A4048"))
    for i in range(3):
        for j in range(2):
            x0 = 84 + i * 316; y0 = 354 + j * 322
            poly(ctx, [(x0, y0), (x0 + 292, y0), (x0 + 292, y0 + 298), (x0, y0 + 298)], hx("7E9DB2"))
            poly(ctx, [(x0, y0), (x0 + 120, y0), (x0, y0 + 120)], hx("A3BFD0"))
    poly(ctx, [(0, 1000), (W, 1000), (W, H), (0, H)], hx("1C1F23"))

def bg_door(ctx):
    poly(ctx, [(0, 0), (W, 0), (W, H), (0, H)], hx("2A2D31"))
    poly(ctx, [(170, 260), (910, 260), (910, H), (170, H)], hx("CFC6B0"))
    poly(ctx, [(170, 260), (210, 260), (210, H), (170, H)], hx("4A3324")); poly(ctx, [(870, 260), (910, 260), (910, H), (870, H)], hx("4A3324"))

def desk(ctx, y=1090):
    poly(ctx, [(0, y), (W, y), (W, y + 40), (0, y + 40)], hx("B08A62"))
    poly(ctx, [(0, y + 40), (W, y + 40), (W, H), (0, H)], hx("6E5238"))

def scene_chair(ctx, t, rel):
    bg_wood(ctx)
    # empty chair back
    poly(ctx, [(330, 760), (750, 760), (770, 1100), (310, 1100)], hx("2B2B2E")); poly(ctx, [(330, 760), (750, 760), (740, 800), (340, 800)], hx("3A3A3E"))
    desk(ctx)
    # monitor
    poly(ctx, [(300, 560), (780, 560), (780, 900), (300, 900)], hx("2E3136")); poly(ctx, [(322, 582), (758, 582), (758, 878), (322, 878)], hx("15202C"))
    poly(ctx, [(510, 900), (570, 900), (580, 1000), (500, 1000)], hx("2E3136")); poly(ctx, [(420, 1000), (660, 1000), (660, 1020), (420, 1020)], hx("2E3136"))
    poly(ctx, [(495, 730), (585, 730), (585, 810), (495, 810)], WHITE)
    ctx.set_source_rgb(*WHITE); ctx.set_line_width(14); ctx.arc(540, 730, 30, math.pi, 0); ctx.stroke()
    # sticky note
    ctx.save(); ctx.translate(760, 520); ctx.rotate(0.12)
    poly(ctx, [(0, 0), (200, 0), (200, 180), (0, 180)], ORG)
    ctx.select_font_face("Archivo Black"); ctx.set_font_size(52); ctx.set_source_rgb(0, 0, 0)
    e = ctx.text_extents("JĀNIS"); ctx.move_to(100 - e[4] / 2, 112); ctx.show_text("JĀNIS"); ctx.restore()
    # cold mug
    poly(ctx, [(150, 990), (250, 990), (245, 1090), (155, 1090)], WHITE); poly(ctx, [(250, 1010), (285, 1015), (285, 1060), (248, 1065)], hx("C4C9CC"))

def scene_phone(ctx, t, rel):
    bg_wood(ctx)
    poly(ctx, [(330, 420), (750, 420), (750, 1260), (330, 1260)], hx("101113"))
    poly(ctx, [(350, 450), (730, 450), (730, 1230), (350, 1230)], hx("1E2A36"))
    for k in range(3):
        r = 70 + ((rel * 120 + k * 50) % 150)
        a = max(0, 1 - (r - 70) / 150)
        ctx.set_source_rgba(*WHITE, 0.5 * a); ctx.set_line_width(6); ctx.arc(540, 640, r, 0, 2 * math.pi); ctx.stroke()
    poly(ctx, oct_(540, 640, 70), hx("6B4529"))
    ctx.select_font_face("Archivo Black"); ctx.set_font_size(70); ctx.set_source_rgb(*WHITE)
    e = ctx.text_extents("J"); ctx.move_to(540 - e[4] / 2, 666); ctx.show_text("J")
    ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(72)
    e = ctx.text_extents("Jānis"); ctx.set_source_rgb(*ORG); ctx.move_to(540 - e[4] / 2, 830); ctx.show_text("Jānis")
    poly(ctx, oct_(540, 1100, 56), hx("D23B2F"))

def scene_postcard(ctx, t, rel):
    poly(ctx, [(0, 0), (W, 0), (W, H), (0, H)], hx("3B2B1F"))
    ctx.save(); ctx.translate(540, 820); ctx.rotate(-0.06)
    poly(ctx, [(-420, -430), (420, -430), (420, 430), (-420, 430)], WHITE)
    poly(ctx, [(-390, -400), (390, -400), (390, 0), (-390, 0)], hx("5BAEE0"))
    poly(ctx, [(-390, 0), (390, 0), (390, 120), (-390, 120)], hx("1F6FA8"))
    poly(ctx, [(-390, 120), (390, 120), (390, 400), (-390, 400)], hx("E9C98B"))
    poly(ctx, oct_(260, -270, 70), hx("F7D046"))
    poly(ctx, [(-300, 330), (-280, 330), (-240, -120), (-262, -120)], hx("7A5532"))
    for ang in (-2.6, -2.0, -1.2, -0.5, 0.1):
        ctx.save(); ctx.translate(-250, -130); ctx.rotate(ang)
        poly(ctx, [(0, -14), (180, -30), (200, 0), (180, 24), (0, 14)], hx("3E8E4A")); ctx.restore()
    draw_char(ctx, JAN, 80, 70, 0.48, expr="smug")
    poly(ctx, [(-120, 330), (290, 330), (300, 360), (-130, 360)], hx("2C86B0"))
    ctx.restore()

def scene_excel(ctx, t, rel):
    bg_wood(ctx); desk(ctx)
    poly(ctx, [(140, 460), (940, 460), (940, 1010), (140, 1010)], hx("2E3136"))
    poly(ctx, [(162, 482), (918, 482), (918, 988), (162, 988)], hx("F2F2F0"))
    poly(ctx, [(162, 482), (918, 482), (918, 530), (162, 530)], hx("4F7A5C"))
    for r in range(9):
        y = 560 + r * 46
        poly(ctx, [(170, y), (910, y), (910, y + 2), (170, y + 2)], hx("C8CCCE"))
        for cidx, w_ in enumerate((130, 210, 150, 120)):
            x = 190 + sum((130, 210, 150, 120)[:cidx]) + cidx * 30
            poly(ctx, [(x, y + 14), (x + w_ * 0.8, y + 14), (x + w_ * 0.8, y + 30), (x, y + 30)], hx("9AA2A6"))
    # password dialog
    poly(ctx, [(300, 620), (780, 620), (780, 860), (300, 860)], hx("1E2A36"))
    poly(ctx, [(500, 660), (580, 660), (580, 720), (500, 720)], WHITE)
    ctx.set_source_rgb(*WHITE); ctx.set_line_width(12); ctx.arc(540, 660, 26, math.pi, 0); ctx.stroke()
    poly(ctx, [(340, 760), (740, 760), (740, 820), (340, 820)], hx("F2F2F0"))
    n = int(min(6, rel * 8))
    for k in range(n): poly(ctx, oct_(380 + k * 40, 790, 10), hx("1E2A36"))

def scene_door(ctx, t, rel):
    bg_door(ctx)
    poly(ctx, [(210, 260), (870, 260), (870, H), (210, H)], hx("5A3D2B"))
    poly(ctx, [(270, 330), (810, 330), (810, 900), (270, 900)], hx("6B4A35")); poly(ctx, [(270, 980), (810, 980), (810, 1500), (270, 1500)], hx("6B4A35"))
    poly(ctx, oct_(780, 1000, 20), hx("C9A75A"))
    for k, kt in enumerate((0.15, 0.55)):
        if rel > kt:
            a = max(0, 1 - (rel - kt) * 1.5)
            ctx.set_source_rgba(*WHITE, a); ctx.set_line_width(10)
            for r in (60, 100):
                ctx.arc(540, 700, r, -0.6, 0.6); ctx.stroke()


# ---------------- generic helpers ----------------
def lerp_e(a, b, x):
    x = min(max(x, 0), 1); x = x * x * (3 - 2 * x); return a + (b - a) * x

def is_blink(t, seed): return ((t * 0.33 + seed) % 1.0) < 0.045

def end_card(ctx, head=None, body=None, brand="NEXPACT"):
    head = head or [("TERMIŅI", WHITE), ("NEDZĪVO", WHITE), ("VIENĀ GALVĀ", ORG)]
    body = body or ["Raksti TERMIŅI –", "parādīsim sistēmu."]
    ctx.set_source_rgb(0, 0, 0); ctx.paint()
    ctx.select_font_face("Archivo Black"); ctx.set_font_size(112)
    total = len(head) * 132 + 40 + len(body) * 100
    y = 760 - total / 2 + 90
    for t_, col in head:
        e = ctx.text_extents(t_); ctx.set_source_rgb(*col); ctx.move_to(540 - e[4] / 2, y); ctx.show_text(t_); y += 132
    ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); ctx.set_font_size(82)
    y += 40
    for t_ in body:
        e = ctx.text_extents(t_); ctx.set_source_rgb(*WHITE); ctx.move_to(540 - e[4] / 2, y); ctx.show_text(t_); y += 100
    ctx.select_font_face("Archivo Black"); ctx.set_font_size(44)
    e = ctx.text_extents(brand); ctx.set_source_rgba(*WHITE, 0.75); ctx.move_to(540 - e[4] / 2, 330); ctx.show_text(brand)

def scene_btype(ctx, t, rel, mouth, blink):
    bg_office(ctx)
    draw_char(ctx, KOL, 560, 760, 0.74, mouth, "worried", blink, look=-0.6, turn=-0.25,
              tilt=0.02 * math.sin(t * 1.4), bob=-5 * mouth)
    desk(ctx, 1110)
    poly(ctx, [(300, 1085), (820, 1085), (840, 1125), (280, 1125)], hx("3A3E44"))
    for k, hx0 in enumerate((420, 660)):
        dy = 10 * max(0, math.sin(t * 22 + k * 1.7))
        poly(ctx, [(hx0 - 55, 1040 - dy), (hx0 + 55, 1040 - dy), (hx0 + 60, 1100 - dy), (hx0 - 60, 1100 - dy)], KOL["skin"])
        poly(ctx, [(hx0 - 75, 960 - dy), (hx0 + 75, 960 - dy), (hx0 + 55, 1045 - dy), (hx0 - 55, 1045 - dy)], KOL["top"])
    poly(ctx, [(20, 700), (360, 720), (360, 1110), (20, 1110)], hx("16181B"))
    poly(ctx, [(150, 1110), (230, 1110), (240, 1200), (140, 1200)], hx("16181B"))

def clipboard(ctx, dy):
    poly(ctx, [(660, 1420 + dy), (920, 1390 + dy), (950, 1760 + dy), (680, 1780 + dy)], hx("8A6440"))
    poly(ctx, [(685, 1450 + dy), (905, 1422 + dy), (925, 1740 + dy), (705, 1755 + dy)], WHITE)

def outlined(ctx, text, x, y, size, accent_words=(), bold=True):
    ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    space = ctx.text_extents("a a")[4] - ctx.text_extents("aa")[4]
    cx = x - ctx.text_extents(text)[4] / 2
    for tok in text.split(" "):
        col = ORG if any(a in tok for a in accent_words) else WHITE
        ctx.move_to(cx, y); ctx.text_path(tok)
        ctx.set_source_rgb(0, 0, 0); ctx.set_line_width(13); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
        ctx.set_source_rgb(*col); ctx.fill()
        cx += ctx.text_extents(tok)[4] + space

def wrap(ctx, text, size, maxw):
    ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    lines, cur = [], ""
    for w_ in text.split():
        tst = (cur + " " + w_).strip()
        if ctx.text_extents(tst)[4] > maxw and cur: lines.append(cur); cur = w_
        else: cur = tst
    return lines + [cur]

VOICES = {"A": ("lv+m3", 48, 158), "B": ("lv+m1", 28, 148), "C": ("lv+m7", 62, 165), "phone": ("lv+f2", 72, 150),
          "D": ("lv+m4", 38, 152), "E": ("lv+f3", 66, 155)}
CHAR_BY_SPK = {"A": ERV, "B": KOL, "C": INS}
BG_BY_SPK = {"A": bg_wood, "B": bg_office, "C": bg_door}

def _load_audio(path):
    """Ielādē jebkuru audio failu (mp3/wav) kā mono 44,1 kHz float masīvu (caur ffmpeg)."""
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", "44100", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.int16).astype(float) / 32768
    nz = np.where(np.abs(a) > 0.01)[0]
    return a[max(0, nz[0] - 400): nz[-1] + 400] if len(nz) else a

def _speech(shots, workdir, voices, voice_files=None):
    speech, out = {}, []
    voice_files = voice_files or {}
    for k, sh in enumerate(shots):
        scene, spk, text, dur, expr = sh[:5]; opts = sh[5] if len(sh) > 5 else {}
        key = spk if spk else ("phone" if scene == "phone" else None)
        if k in voice_files:                       # gatavs balss fails (piem. ElevenLabs)
            speech[k] = _load_audio(voice_files[k])
            dur = max(dur, 0.12 + len(speech[k]) / 44100 + 0.35)
        elif voices and text and key in VOICES:
            v, pitch, spd = VOICES[key]
            fn = f"{workdir}/vo_{k}.wav"
            subprocess.run(["espeak-ng", "-v", v, "-p", str(pitch), "-s", str(spd), "-w", fn, text.replace("…", "")], check=True)
            with wave.open(fn) as wf:
                sr0 = wf.getframerate(); raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(float) / 32768
            nz = np.where(np.abs(raw) > 0.01)[0]; raw = raw[max(0, nz[0] - 200): nz[-1] + 200]
            x_new = np.arange(0, len(raw) / sr0, 1 / 44100)
            speech[k] = np.interp(x_new, np.arange(len(raw)) / sr0, raw)
            dur = max(dur, 0.12 + len(speech[k]) / 44100 + 0.35)
        elif text:
            speech[k] = np.zeros(int((0.2 + len(text) * 0.05) * 44100))   # mouth timing without voice
        out.append((scene, spk, text, round(dur, 2), expr, opts))
    return out, speech

def render(shots, pov, out, scenes=None, sfx=None, accent_words=("Jāni", "JĀNI"), end_head=None, end_body=None,
           voices=False, brand="NEXPACT", voice_files=None, retro_voice=True, require_all_voices=None):
    """voices=True ieslēdz espeak robotbalsi (Ervīns to NEGRIB - neizmanto).
    voice_files={kadra_nr: ceļš} - ElevenLabs balsis. Ja tās dotas, VISĀM replikām jābūt balsij
    (require_all_voices), citādi renderēšana apstājas ar kļūdu - nekad nejauc balsis.
    Bez voice_files un voices=False: tikai subtitri + skaņas efekti."""
    import os, tempfile
    scenes = scenes or {}; sfx = sfx or {}
    work = tempfile.mkdtemp()
    if require_all_voices is None: require_all_voices = bool(voice_files)
    if voice_files and voices:
        raise ValueError("Nejauc ElevenLabs balsis ar espeak robotbalsi (voices=True kopā ar voice_files).")
    if require_all_voices:
        missing = [k for k, sh in enumerate(shots)
                   if sh[2] and (sh[1] or sh[0] == "phone") and sh[0] != "door" and k not in (voice_files or {})]
        if missing:
            raise ValueError(f"Trūkst ElevenLabs balss kadriem {missing}. Ģenerē tās vai renderē bez balsīm (voice_files={{}}).")
    SHOTS, SPEECH = _speech(shots, work, voices, voice_files)
    DUR = sum(s[3] for s in SHOTS)
    starts = np.cumsum([0] + [s[3] for s in SHOTS])[:-1]
    NF = int(round(DUR * FPS))

    def mouth_amt(i, rel):
        if i not in SPEECH: return 0
        sp = len(SPEECH[i]) / 44100
        if rel < 0.12 or rel > 0.12 + sp: return 0
        return max(0, math.sin(rel * 2 * math.pi * 5.5)) ** 0.7

    def draw_world(ctx, i, t, rel):
        sh = SHOTS[i]; scene, spk, text, dur, expr, opts = sh
        push = {"stare": 0.25}.get(scene, 0.04)
        z = 1 + push * (rel / dur)
        m = mouth_amt(i, rel)
        idle = 0.025 * math.sin(t * 1.4 + i) + (0.02 * math.sin(t * 7.5) if m > 0 else 0)
        bob = -6 * m + 3 * math.sin(t * 2.1)
        ctx.save()
        ctx.translate(540 + 7 * math.sin(t * 1.3), 860 + 6 * math.sin(t * 1.9 + 1)); ctx.rotate(0.006 * math.sin(t * 0.9))
        ctx.scale(z, z); ctx.translate(-540, -860)
        base_turn = {"A": 0.35, "B": -0.35, "C": 0.0}
        if scene in ("A", "B", "C"):
            turn = base_turn[scene]
            if "turn" in opts: a, b_, sec = opts["turn"]; turn = lerp_e(a, b_, rel / sec)
            if opts.get("look_cam"): turn = lerp_e(base_turn[scene], 0.0, rel / 0.5)
            BG_BY_SPK[scene](ctx)
            draw_char(ctx, CHAR_BY_SPK[scene], 540, 975, 1.18, m, expr, is_blink(t, {"A": .2, "B": .6, "C": .4}[scene]),
                      look=turn, tilt=idle, turn=turn, bob=bob)
            if scene == "C": clipboard(ctx, lerp_e(260, 0, rel / 0.4))
        elif scene == "stare":
            turn = lerp_e(0.35, 0.0, rel / 0.6)
            bg_wood(ctx); draw_char(ctx, ERV, 540, 975, 1.18, 0, expr or "angry", False, look=turn, turn=turn)
        elif scene == "Btype":
            scene_btype(ctx, t, rel, m, is_blink(t, .6))
        elif scene == "wide":
            bg_office(ctx)
            ta = lerp_e(0.7, 0.0, (rel - 0.15) / 0.25); tb = lerp_e(-0.7, 0.0, (rel - 0.25) / 0.25)
            draw_char(ctx, ERV, 320, 860, 0.62, 0, expr or "shock", False, look=ta, turn=ta)
            draw_char(ctx, KOL, 770, 880, 0.62, 0, expr or "shock", False, look=tb, turn=tb)
            desk(ctx, 1150)
        elif scene in scenes: scenes[scene](ctx, t, rel, dict(text=text, dur=dur, expr=expr, opts=opts, mouth=m, idle=idle, bob=bob))
        elif scene == "chair": scene_chair(ctx, t, rel)
        elif scene == "phone": scene_phone(ctx, t, rel)
        elif scene == "postcard": scene_postcard(ctx, t, rel)
        elif scene == "excel": scene_excel(ctx, t, rel)
        elif scene == "door": scene_door(ctx, t, rel)
        else: raise ValueError(f"Nezināma aina: {scene}")
        ctx.restore()

    # ---- audio (before Popen) ----
    SR = 44100; n = int(DUR * SR); audio = np.zeros(n)
    rng = np.random.default_rng(7)
    def add(sec, sig):
        k = int(sec * SR); mm = min(len(sig), n - k)
        if mm > 0 and k >= 0: audio[k:k + mm] += sig[:mm]
    def env_x(L): return np.arange(L) / SR
    b = 0.0
    while b < starts[-1]:
        x = env_x(int(0.25 * SR)); add(b, 0.06 * np.sin(2 * np.pi * (110 * np.exp(-x * 18) + 40) * x) * np.exp(-x * 12))
        x = env_x(int(0.05 * SR)); add(b + 0.25, 0.025 * rng.standard_normal(len(x)) * np.exp(-x * 80))
        b += 0.5
    for (scene, spk, text, dur, expr, opts), s in zip(SHOTS, starts):
        if text and scene != "door":
            x = env_x(int(0.04 * SR)); add(s + 0.02, 0.10 * np.sin(2 * np.pi * 1500 * x) * np.exp(-x * 90))
        if scene in sfx: sfx[scene](add, s, dur, rng)
        elif scene == "chair":
            x = env_x(int(0.6 * SR)); add(s, 0.45 * np.sin(2 * np.pi * (170 - 100 * x) * x) * np.exp(-x * 6))
        elif scene == "phone":
            for k in range(2):
                x = env_x(int(0.4 * SR)); add(s + 0.1 + k * 0.9, 0.12 * (np.sin(2 * np.pi * 440 * x) + np.sin(2 * np.pi * 480 * x)))
        elif scene == "postcard":
            L = int(1.6 * SR); x = env_x(L); noise = np.convolve(rng.standard_normal(L), np.ones(40) / 40, mode="same")
            add(s, 0.5 * noise * np.sin(np.pi * x / x[-1]) ** 2)
        elif scene == "stare":
            for k in range(4):
                x = env_x(int(0.03 * SR)); add(s + 0.1 + k * 0.28, 0.3 * np.sin(2 * np.pi * 2200 * x) * np.exp(-x * 150))
        elif scene == "door":
            for kt in (0.15, 0.55):
                x = env_x(int(0.15 * SR)); add(s + kt, 0.6 * np.sin(2 * np.pi * 95 * x) * np.exp(-x * 30) + 0.1 * rng.standard_normal(len(x)) * np.exp(-x * 60))
        elif scene == "wide":
            for k, f in enumerate((220, 207)):
                x = env_x(int(0.5 * SR)); add(s + k * 0.45, 0.15 * np.sign(np.sin(2 * np.pi * f * x)) * np.exp(-x * 4))
        elif scene == "end":
            x = env_x(int(0.5 * SR)); add(s, 0.4 * np.sin(2 * np.pi * 990 * x) * np.exp(-x * 8) + 0.2 * np.sin(2 * np.pi * 1485 * x) * np.exp(-x * 10))
    if voices or voice_files:
        for k, clip in SPEECH.items():
            if np.abs(clip).max() > 0:
                c2 = np.round(clip * 24) / 24 if (retro_voice and k not in (voice_files or {})) else clip
                add(starts[k] + 0.12, 0.85 * c2 / np.abs(c2).max())
    fo = int(0.5 * SR); audio[-fo:] *= np.linspace(1, 0, fo)
    wav = f"{work}/audio.wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())

    # ---- video ----
    lo = cairo.ImageSurface(cairo.FORMAT_ARGB32, LW_, LH_); lctx = cairo.Context(lo)
    hi_bytes = bytearray(H * W * 4); hi_buf = np.frombuffer(hi_bytes, dtype=np.uint8).reshape(H, W * 4)
    hi = cairo.ImageSurface.create_for_data(hi_bytes, cairo.FORMAT_ARGB32, W, H, W * 4); hctx = cairo.Context(hi)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for fi in range(NF):
        t = fi / FPS
        i = int(np.searchsorted(starts, t, side="right") - 1)
        scene, spk, text, dur, expr, opts = SHOTS[i]; rel = t - starts[i]
        if scene == "end":
            end_card(hctx, end_head, end_body, brand)
        else:
            lctx.save(); lctx.scale(1 / PX, 1 / PX); lctx.set_source_rgb(0, 0, 0); lctx.paint(); draw_world(lctx, i, t, rel); lctx.restore()
            lo.flush()
            a = np.frombuffer(lo.get_data(), dtype=np.uint8).reshape(LH_, LW_, 4)
            hi.flush(); hi_buf[:, :] = np.repeat(np.repeat(a, PX, axis=0), PX, axis=1).reshape(H, W * 4); hi.mark_dirty()
            for k, l in enumerate(pov): outlined(hctx, l, 540, 345 + k * 96, 80)
            if text:
                for k, l in enumerate(wrap(hctx, text, 80, 830)): outlined(hctx, l, 540, 1360 + k * 96, 80, accent_words)
        hi.flush(); p.stdin.write(hi_buf.tobytes())
    p.stdin.close(); p.wait()
    print("garums", round(DUR, 2), "s; kadri sākas:", [round(float(x), 2) for x in starts])
    return DUR
