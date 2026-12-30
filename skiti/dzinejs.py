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
# Katram varonim VIENA definīcija: krāsas + "face" (sejas forma un pazīmes) + matu stils + apģērbs.
# Visās ainās varonis tiek zīmēts tikai no šīs definīcijas, tāpēc viņš izskatās vienādi katrā skitā.
# Jaunu varoni pievieno šeit (CHARACTERS) un ieraksta skiti/VARONI.md.

def _pal(skin, skin_l, skin_d, skin_dd, hair, hair_l, hair_d, iris, top, top_l, top_d, lip):
    return dict(skin=hx(skin), skin_l=hx(skin_l), skin_d=hx(skin_d), skin_dd=hx(skin_dd), hair=hx(hair), hair_l=hx(hair_l),
                hair_d=hx(hair_d), iris=hx(iris), top=hx(top), top_l=hx(top_l), top_d=hx(top_d), lip=hx(lip))

FACE_DEFAULT = dict(
    hw=1.0,        # galvas platums (x mērogs galvaskausam un matiem)
    jaw=1.0,       # žokļa platums
    chin=1.0,      # zoda platums
    chin_y=0,      # zoda zemākais punkts (+ = garāka seja)
    sw=1.0,        # plecu platums
    nk=1.0,        # kakla platums
    eye_dx=82, eye_w=30, eye_h=1.0, eye_y=0, lid=False,
    brow_th=1.0, brow_y=0, brow_arch=0,
    nose_len=0, nose_w=1.0,
    mouth_w=1.0, mouth_y=0, lip_full=0,
    ear=1.0,
    beard=None,     # None / "chin" (gar žokli) / "full"
    moustache=None, # None / "thin" / "thick"
    glasses=None,   # None / "round" / "square"
    freckles=False, wrinkles=False, cleft=False,
)

ERV = dict(style="erv", **_pal("E9B89A", "F5CDB2", "CC957C", "A8735E", "6B4529", "8E6440", "45291A", "6F93AE",
                               "1B1B1D", "303034", "0E0E10", "B5706A"),
           face=dict())   # apstiprinātais Ervīns (pēc foto) - noklusētā seja, nemainīt
KOL = dict(style="kol", **_pal("8C5A3C", "A26C4C", "704530", "553321", "221C19", "3E342E", "120F0D", "3A2A20",
                               "2F8F83", "41A99B", "226860", "6E3A2E"),
           face=dict(hw=1.05, jaw=1.12, chin=1.28, chin_y=-8, sw=1.06, nk=1.12, eye_dx=80, eye_w=31, eye_h=1.18,
                     brow_th=1.3, brow_y=2, nose_len=-8, nose_w=1.35, mouth_w=1.12, lip_full=7, ear=0.95, beard="chin"))
INS = dict(style="ins", **_pal("D9A47F", "E8B994", "B98563", "98694C", "8A8A8A", "A0A0A0", "5E5E5E", "5A6E4A",
                               "6B7075", "80868B", "50555A", "A86A5C"),
           face=dict(hw=0.97, jaw=0.96, chin=0.88, chin_y=20, eye_dx=80, eye_w=26, eye_h=0.85, lid=True,
                     brow_th=1.35, brow_y=4, nose_len=12, nose_w=1.1, mouth_w=0.92, mouth_y=6, ear=1.12,
                     moustache="thick", wrinkles=True))
JAN = dict(style="jan", **_pal("F0C6A0", "F8D6B6", "D6A882", "B88A66", "D9B45A", "EBCB78", "B08E3E", "4A6A8A",
                               "3FA7D6", "62BCE3", "2C86B0", "C07A6A"),
           face=dict(hw=1.03, jaw=1.16, chin=1.42, chin_y=-4, sw=1.08, nk=1.15, brow_th=0.85, brow_arch=6,
                     nose_len=-6, nose_w=0.9, mouth_w=1.15, ear=0.95, cleft=True))
# --- jaunie varoņi (katram skitam drīkst būt savs; ieraksti VARONI.md) ---
KLIENTS = dict(style="klients", hair_style="slick", top_style="suit",
               **_pal("E2AE8E", "EEC2A4", "C69273", "A3725A", "9A9590", "B5B0AA", "6E6A66", "5C6E80",
                      "2B3A55", "3A4C6C", "1E2A3E", "B06E66"),
               face=dict(hw=1.12, jaw=1.14, chin=1.18, chin_y=6, sw=1.04, nk=1.2, eye_dx=78, eye_w=26, eye_h=0.95,
                         brow_th=1.1, nose_len=4, nose_w=1.25, mouth_w=0.95, ear=1.05, glasses="square"))
GRAMATVEDE = dict(style="gramatvede", hair_style="bob", top_style="cardigan",
                  **_pal("EFC2A6", "F8D4BE", "D3A487", "B4856B", "5A2E24", "7A4236", "3A1C16", "6A5A3C",
                         "B89A3E", "CDB050", "957C2E", "B8545C"),
                  face=dict(hw=0.95, jaw=0.9, chin=0.82, chin_y=-6, sw=0.88, nk=0.85, eye_dx=80, eye_w=29, eye_h=1.12,
                            brow_th=0.7, brow_arch=8, nose_len=-10, nose_w=0.8, mouth_w=0.9, lip_full=6, ear=0.9,
                            glasses="round"))
JAUNAIS = dict(style="jaunais", hair_style="messy", top_style="sweater",
               **_pal("F2C9AE", "FAD9C4", "D9AA8E", "BA8A70", "8C6A3E", "A8845A", "5E4626", "5C8A5A",
                      "5B4A8C", "6E5DA3", "463870", "C47E74"),
               face=dict(hw=0.94, jaw=0.92, chin=0.9, chin_y=4, sw=0.9, nk=0.88, eye_dx=80, eye_w=31, eye_h=1.25,
                         brow_th=0.8, brow_arch=10, brow_y=-4, nose_len=-12, nose_w=0.85, mouth_w=0.95, ear=1.15,
                         freckles=True))
KAPTEINIS = dict(style="kapteinis", hair_style="captain", top_style="captain",
                 **_pal("DDA684", "EAB998", "BF8866", "9C6A4E", "E6E6E2", "F4F4F0", "B8B8B4", "4F6A80",
                        "1F2C46", "2C3C5C", "141D30", "A8645A"),
                 face=dict(hw=1.04, jaw=1.08, chin=1.1, chin_y=10, sw=1.1, nk=1.1, eye_dx=82, eye_w=26, eye_h=0.9,
                           lid=True, brow_th=1.4, nose_len=8, nose_w=1.2, ear=1.05, beard="full", moustache="thick",
                           wrinkles=True))
MEISTARS = dict(style="meistars", hair_style="bald", top_style="overalls",
                **_pal("E0A988", "ECBD9E", "C38C6C", "A06E52", "BDB8B0", "D2CEC6", "8E8A84", "5A6470",
                       "7A7F86", "8E949A", "5E6369", "A86A60"),
                face=dict(hw=1.08, jaw=1.04, chin=1.0, chin_y=12, sw=1.02, eye_dx=80, eye_w=25, eye_h=0.85, lid=True,
                          brow_th=1.5, brow_y=2, nose_len=14, nose_w=1.3, mouth_w=0.9, mouth_y=6, ear=1.2,
                          moustache="thick", glasses="round", wrinkles=True))

def poly(ctx, pts, col, ox=0, oy=0):
    ctx.move_to(ox + pts[0][0], oy + pts[0][1])
    for x, y in pts[1:]: ctx.line_to(ox + x, oy + y)
    ctx.close_path(); ctx.set_source_rgb(*col); ctx.fill()

def mirror(pts): return [(-x, y) for x, y in pts]

def oct_(cx, cy, r, sy=1.0): return [(cx + r * math.cos(a), cy + r * sy * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]

def _torso(P, c, f):
    st = c.get("top_style", c["style"])
    torso = [(-430, 1150), (-390, 380), (-265, 318), (-98, 296), (-60, 322), (0, 332), (60, 322), (98, 296), (265, 318), (390, 380), (430, 1150)]
    P(torso, c["top"])
    P([(98, 296), (265, 318), (390, 380), (430, 1150), (210, 1150), (150, 390)], c["top_l"])
    P([(-390, 380), (-265, 318), (-200, 330), (-300, 1150), (-430, 1150)], c["top_d"])
    if st == "erv":   # crew-neck band
        P([(-100, 292), (-60, 318), (0, 328), (60, 318), (100, 292), (106, 306), (62, 334), (0, 346), (-62, 334), (-106, 306)], c["top_l"])
    elif st == "kol":  # hoodie strings + hood
        P([(-150, 300), (-98, 296), (-60, 322), (0, 332), (60, 322), (98, 296), (150, 300), (120, 360), (0, 380), (-120, 360)], c["top_d"])
        P([(-40, 360), (-30, 360), (-30, 470), (-40, 470)], WHITE); P([(30, 360), (40, 360), (40, 470), (30, 470)], WHITE)
    elif st == "ins":  # hi-vis vest
        V = hx("D9E021"); Vd = hx("B5BB18"); R = hx("C9CED2")
        P([(-330, 360), (-150, 315), (-70, 330), (-150, 1150), (-380, 1150)], V)
        P([(330, 360), (150, 315), (70, 330), (150, 1150), (380, 1150)], Vd)
        P([(-370, 470), (-110, 470), (-100, 500), (-375, 500)], R); P([(370, 470), (110, 470), (100, 500), (375, 500)], R)
    elif st == "jan":  # Hawaiian shirt: open collar + flowers
        P([(-100, 296), (0, 420), (100, 296), (60, 296), (0, 380), (-60, 296)], c["skin_d"])
        P([(-110, 296), (-20, 430), (-60, 470), (-170, 320)], c["top_l"]); P([(110, 296), (20, 430), (60, 470), (170, 320)], c["top_d"])
        for (dx, dy) in [(-250, 420), (-150, 540), (-300, 580), (180, 440), (280, 540), (120, 600), (-60, 640), (40, 560)]:
            P(oct_(dx, dy, 20), WHITE); P(oct_(dx, dy, 7), hx("F2D04A"))
    elif st == "suit":  # jacket, white shirt, dark-red tie
        P([(-98, 296), (0, 520), (98, 296), (60, 300), (0, 360), (-60, 300)], hx("F0F0EE"))
        P([(-14, 330), (14, 330), (24, 360), (0, 520), (-24, 360)], hx("7A1F2B"))
        P([(-98, 296), (-150, 330), (-40, 640), (0, 520)], c["top_d"]); P([(98, 296), (150, 330), (40, 640), (0, 520)], c["top_l"])
    elif st == "cardigan":  # blouse + open cardigan
        P([(-110, 296), (-40, 1150), (40, 1150), (110, 296), (60, 300), (0, 340), (-60, 300)], hx("EEEAE2"))
        for by in (480, 620, 760): P(oct_(-58, by, 9), c["top_d"])
    elif st == "captain":  # navy jacket, white collar, gold buttons
        P([(-98, 296), (0, 400), (98, 296), (60, 300), (0, 350), (-60, 300)], hx("F0F0EE"))
        for by in (500, 640, 780):
            P(oct_(-70, by, 14), hx("D4AF37")); P(oct_(70, by, 14), hx("D4AF37"))
        P([(-390, 380), (-300, 360), (-290, 390), (-385, 410)], hx("D4AF37")); P([(390, 380), (300, 360), (290, 390), (385, 410)], hx("D4AF37"))
    elif st == "overalls":  # grey shirt + blue overall bib with straps
        B = hx("2F5D8A"); Bd = hx("244A6E")
        P([(-170, 330), (-120, 330), (-140, 640), (-190, 640)], B); P([(170, 330), (120, 330), (140, 640), (190, 640)], Bd)
        P([(-220, 640), (220, 640), (240, 1150), (-240, 1150)], B)
        P(oct_(-165, 640, 12), hx("C9CED2")); P(oct_(165, 640, 12), hx("C9CED2"))
        P([(-70, 720), (70, 720), (70, 820), (-70, 820)], Bd)
    elif st == "sweater":  # sweater with shirt collar
        P([(-100, 292), (-30, 360), (0, 330), (30, 360), (100, 292), (60, 296), (0, 322), (-60, 296)], WHITE)

def _hair_back(P, c):
    if c.get("hair_style", c["style"]) == "bob":
        P([(-232, -200), (-262, 120), (-250, 300), (-150, 330), (150, 330), (250, 300), (262, 120), (232, -200)], c["hair_d"])

def _hair(ctx, P, c):
    st = c.get("hair_style", c["style"])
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
        P([(-206, -40), (-210, -126), (-186, -126), (-188, -50)], c["hair"]); P([(206, -40), (210, -126), (186, -126), (188, -50)], c["hair"])
        P([(-238, -126), (-222, -240), (-140, -322), (0, -346), (140, -322), (222, -240), (238, -126)], Hm)
        P([(-238, -126), (-222, -240), (-140, -322), (0, -346), (0, -126)], Hd)
        P([(-268, -138), (268, -138), (262, -110), (-262, -110)], hx("B0B6BA"))
        P([(-20, -344), (20, -344), (24, -136), (-24, -136)], hx("DADDE0"))
    elif st == "jan":
        P([(-205, -48), (-204, -190), (-130, -290), (0, -320), (130, -295), (206, -200), (205, -48), (150, -170), (60, -150), (-40, -175), (-140, -150)], c["hair"])
        P([(-60, -300), (60, -318), (20, -250)], c["hair_l"])
    elif st == "slick":   # grey, combed back, side part
        P([(-205, -60), (-210, -170), (-160, -262), (-60, -300), (60, -300), (160, -262), (210, -170), (205, -60),
           (190, -140), (140, -205), (40, -222), (-70, -226), (-150, -200), (-190, -140)], c["hair"])
        P([(-70, -226), (-60, -300), (-40, -298), (-50, -226)], c["hair_d"])
        P([(-30, -290), (120, -270), (150, -230), (20, -250)], c["hair_l"])
    elif st == "bob":     # fringe + sides (back part in _hair_back)
        P([(-218, 40), (-226, -170), (-160, -270), (-40, -310), (90, -304), (180, -258), (226, -170), (218, 40),
           (196, -60), (176, -150), (60, -160), (-40, -140), (-150, -120), (-196, -60)], c["hair"])
        P([(-40, -300), (90, -296), (150, -250), (20, -270)], c["hair_l"])
    elif st == "messy":   # messy young tufts
        P([(-205, -60), (-212, -170), (-170, -262), (-80, -304), (20, -316), (120, -300), (186, -250), (212, -160), (205, -60),
           (180, -120), (150, -170), (110, -150), (60, -180), (0, -150), (-60, -180), (-110, -150), (-160, -170), (-185, -120)], c["hair"])
        for pts in ([(-150, -270), (-120, -350), (-80, -296)], [(-40, -305), (0, -372), (30, -312)], [(60, -310), (130, -360), (120, -296)],
                    [(140, -290), (220, -300), (186, -250)]):
            P(pts, c["hair"])
        P([(-40, -305), (0, -372), (10, -300)], c["hair_l"]); P([(60, -310), (130, -360), (100, -300)], c["hair_l"])
    elif st == "captain":  # white hair at sides + captain cap
        P([(-206, -30), (-212, -130), (-180, -130), (-186, -30)], c["hair"]); P([(206, -30), (212, -130), (180, -130), (186, -30)], c["hair"])
        N = hx("1F2C46")
        P([(-246, -150), (-236, -250), (-120, -330), (0, -346), (120, -330), (236, -250), (246, -150)], WHITE)
        P([(-246, -150), (246, -150), (240, -110), (-240, -110)], N)
        P([(-200, -116), (200, -116), (170, -76), (-170, -76)], hx("101826"))
        P([(-60, -200), (60, -200), (50, -160), (-50, -160)], hx("D4AF37"))
    elif st == "bald":    # bald top, grey ring above the ears
        P([(-208, -20), (-212, -150), (-180, -200), (-170, -130), (-186, -20)], c["hair"])
        P([(208, -20), (212, -150), (180, -200), (170, -130), (186, -20)], c["hair"])
        P([(-60, -226), (40, -232), (20, -214), (-50, -210)], c["skin_l"])

def draw_char(ctx, c, ox, oy, s=1.0, mouth=0.0, expr="neutral", blink=False, look=0.0, tilt=0.0, turn=0.0, bob=0.0, body=True):
    f = {**FACE_DEFAULT, **c.get("face", {})}
    ctx.save(); ctx.translate(ox, oy); ctx.scale(s, s)
    P = lambda pts, col: poly(ctx, pts, col)
    turn = max(-1.0, min(1.0, turn)); hs = turn * 6; hw = f["hw"]
    # long hair behind the neck and shoulders (same transform as the head)
    ctx.save(); ctx.translate(0, bob); ctx.translate(0, 230); ctx.rotate(tilt); ctx.translate(0, -230)
    ctx.translate(hs, 0); ctx.scale(hw, 1); _hair_back(P, c); ctx.restore()
    # neck + torso
    nk = f["nk"]
    if body:
        P([(-80 * nk, 180), (80 * nk, 180), (88 * nk, 340), (-88 * nk, 340)], c["skin_d"])
        P([(-75 * nk, 240), (75 * nk, 240), (82 * nk, 292), (-82 * nk, 292)], c["skin_dd"])
        ctx.save(); ctx.scale(f["sw"], 1); _torso(P, c, f); ctx.restore()
    # head (tilts around the neck)
    ctx.save(); ctx.translate(0, bob); ctx.translate(0, 230); ctx.rotate(tilt); ctx.translate(0, -230)
    # hs: skull + hair shift together, so the hairline always sits on the head
    fs = turn * 34     # eyes, nose and mouth move further (3/4 view)
    jw = 175 * f["jaw"]; cw = 75 * f["chin"]; cy = 245 + f["chin_y"]
    ctx.save(); ctx.translate(hs, 0); ctx.scale(hw, 1)
    # ears: the ear on the side the face turns towards narrows and tucks behind the head
    e = f["ear"]; wl = (1 - max(0.0, -turn) * 0.85) * e; wr = (1 - max(0.0, turn) * 0.85) * e
    P([(-202, -40 * e), (-202 - 44 * wl, -62 * e), (-202 - 50 * wl, 38 * e), (-200, 70 * e)], c["skin_d"])
    P([(202, -40 * e), (202 + 44 * wr, -62 * e), (202 + 50 * wr, 38 * e), (200, 70 * e)], c["skin"])
    P([(-204, -24 * e), (-204 - 26 * wl, -36 * e), (-204 - 30 * wl, 24 * e), (-203, 40 * e)], c["skin_dd"])
    P([(204, -24 * e), (204 + 26 * wr, -36 * e), (204 + 30 * wr, 24 * e), (203, 40 * e)], c["skin_d"])
    # head: the light/shadow ridge follows the nose
    head = [(-150, -235), (150, -235), (200, -120), (208, 10), (jw, 150), (cw, cy), (-cw, cy), (-jw, 150), (-208, 10), (-200, -120)]
    P(head, c["skin"])
    r = (fs - hs) / hw
    P([(r, -235), (150, -235), (200, -120), (208, 10), (jw, 150), (cw, cy), (r * 0.5, cy)], c["skin_l"])
    P([(-208, 10), (-jw, 150), (-cw, cy), (-cw * 0.53 + r * 0.5, cy), (-110 + r, 140), (-150 + r * 0.7, 30)], c["skin_d"])
    P([(208, 10), (jw, 150), (cw, cy), (110 + r, 150), (160 + r * 0.5, 40)], c["skin"])
    if f["cleft"]: P([(-4 + r * 0.5, cy - 30), (4 + r * 0.5, cy - 30), (5 + r * 0.5, cy - 6), (-5 + r * 0.5, cy - 6)], c["skin_d"])
    if f["beard"] == "chin":
        P([(-206, 30), (-jw, 150), (-cw, cy), (cw, cy), (jw, 150), (206, 30), (190, 40), (jw - 24, 150), (cw - 14, cy - 26),
           (-cw + 14, cy - 26), (-jw + 24, 150), (-190, 40)], c["hair"])
    elif f["beard"] == "full":
        P([(-206, 10), (-jw, 150), (-cw, cy + 34), (cw, cy + 34), (jw, 150), (206, 10), (160, 60), (90, 118), (-90, 118), (-160, 60)], c["hair"])
        P([(-60, cy - 10), (60, cy - 10), (cw - 10, cy + 30), (-cw + 10, cy + 30)], c["hair_l"])
    ctx.restore(); ctx.save(); ctx.translate(fs, 0)
    # eye sockets
    dx, ew, eh, ey = f["eye_dx"], f["eye_w"], f["eye_h"], -31 + f["eye_y"]
    P([(-dx - 48, ey - 19), (-dx + 52, ey - 24), (-dx + 47, ey + 36), (-dx - 43, ey + 36)], c["skin_d"])
    P([(dx - 52, ey - 24), (dx + 48, ey - 19), (dx + 43, ey + 36), (dx - 47, ey + 36)], c["skin"])
    # nose
    nl = 72 + f["nose_len"]; nw = f["nose_w"]
    P([(-12 * nw, -30), (12 * nw, -30), (22 * nw, nl), (-22 * nw, nl)], c["skin_l"])
    P([(-12 * nw, -30), (-22 * nw, nl), (-46 * nw, nl + 14), (-30 * nw, nl - 32)], c["skin_d"])
    P([(-42 * nw, nl + 14), (42 * nw, nl + 14), (26 * nw, nl + 30), (-26 * nw, nl + 30)], c["skin_dd"])
    # eyes
    look = max(-1.0, min(1.0, look))
    ir = 11.5 * min(1.15, eh ** 0.5)
    for sgn in (-1, 1):
        ex = sgn * dx
        if blink:
            P([(ex - ew - 2, ey + 1), (ex + ew + 2, ey + 1), (ex + ew, ey + 7), (ex - ew, ey + 7)], c["hair_d"])
        else:
            P([(ex - ew, ey + 1), (ex - ew * 0.53, ey - 12 * eh), (ex + ew * 0.53, ey - 12 * eh), (ex + ew, ey + 1),
               (ex + ew * 0.53, ey + 12 * eh), (ex - ew * 0.53, ey + 12 * eh)], hx("F2F2F0"))
            P(oct_(ex + look * 12 * ew / 30, ey, ir), c["iris"])
            P(oct_(ex + look * 12 * ew / 30, ey, ir * 0.44), hx("111111"))
            if f["lid"]:
                P([(ex - ew - 2, ey), (ex - ew * 0.55, ey - 13 * eh - 2), (ex + ew * 0.55, ey - 13 * eh - 2), (ex + ew + 2, ey),
                   (ex + ew * 0.55, ey - 5 * eh), (ex - ew * 0.55, ey - 5 * eh)], c["skin_d"])
            P([(ex - ew - 3, ey), (ex - ew * 0.57, ey - 16 * eh), (ex + ew * 0.57, ey - 16 * eh), (ex + ew + 3, ey),
               (ex + ew * 0.57, ey - 11 * eh), (ex - ew * 0.57, ey - 11 * eh)], hx("2A1A12"))
        if f["wrinkles"]:
            for k in (-1, 1):
                P([(ex + sgn * (ew + 6), ey + k * 3), (ex + sgn * (ew + 26), ey + k * 12), (ex + sgn * (ew + 26), ey + k * 12 + 4),
                   (ex + sgn * (ew + 6), ey + k * 3 + 4)], c["skin_dd"])
    # brows
    btilt = {"neutral": 0, "angry": 14, "worried": -12, "smug": -4}.get(expr, 0)
    th = 16 * f["brow_th"]; by = f["brow_y"]; ar = f["brow_arch"]
    for sgn in (-1, 1):
        inner = sgn * (dx - 44); outer = sgn * (dx + 48); mid = sgn * (dx + 2)
        y_in = -82 + by + btilt; y_out = -70 + by; y_mid = (y_in + y_out) / 2 - ar
        P([(outer, y_out), (mid, y_mid), (inner, y_in), (inner, y_in + th), (mid, y_mid + th), (outer, y_out + th * 0.85)], c["hair_d"])
    if f["freckles"]:
        for (fx, fy) in [(-120, 40), (-96, 56), (-140, 62), (-78, 34), (120, 40), (96, 56), (140, 62), (78, 34), (-30, 20), (30, 22)]:
            P(oct_(fx, fy, 5), c["skin_dd"])
    if f["wrinkles"]:
        P([(-48 * nw, nl + 10), (-44 * nw, nl + 14), (-62 * f["mouth_w"], 150 + f["mouth_y"]), (-68 * f["mouth_w"], 148 + f["mouth_y"])], c["skin_dd"])
        P([(48 * nw, nl + 10), (44 * nw, nl + 14), (62 * f["mouth_w"], 150 + f["mouth_y"]), (68 * f["mouth_w"], 148 + f["mouth_y"])], c["skin_dd"])
    # moustache (under the nose, over the lip)
    my = f["mouth_y"]; mw = f["mouth_w"]
    if f["moustache"] == "thick":
        P([(-66 * mw, 136 + my), (-50, nl + 34), (0, nl + 30), (50, nl + 34), (66 * mw, 136 + my), (30, 130 + my), (0, 134 + my), (-30, 130 + my)], c["hair"])
    elif f["moustache"] == "thin":
        P([(-52 * mw, 132 + my), (0, nl + 34), (52 * mw, 132 + my), (0, 126 + my)], c["hair"])
    # mouth
    lf = f["lip_full"]
    if mouth > 0.08:
        h = 10 + 36 * mouth
        P([(-48 * mw, 140 + my), (48 * mw, 140 + my), (38 * mw, 140 + my + h), (-38 * mw, 140 + my + h)], hx("3A1515"))
        P([(-42 * mw, 141 + my), (42 * mw, 141 + my), (40 * mw, 152 + my), (-40 * mw, 152 + my)], hx("F0F0EE"))
    elif expr == "shock":
        P(oct_(0, 165 + my, 24, 1.2), hx("3A1515"))
    elif expr == "smug":
        P([(-55 * mw, 152 + my), (0, 156 + my + lf), (60 * mw, 138 + my), (64 * mw, 130 + my), (0, 146 + my), (-58 * mw, 145 + my)], c["lip"])
    else:
        P([(-55 * mw, 150 + my), (0, 157 + my + lf), (55 * mw, 146 + my), (60 * mw, 140 + my), (0, 149 + my), (-58 * mw, 144 + my)], c["lip"])
        P([(-18 * mw, 166 + my + lf), (18 * mw, 166 + my + lf), (12 * mw, 171 + my + lf), (-12 * mw, 171 + my + lf)], c["skin_d"])
    # glasses / sunglasses
    if c["style"] == "jan":
        for sgn in (-1, 1):
            P([(sgn * 30, -55), (sgn * 135, -55), (sgn * 125, 0), (sgn * 40, 0)], hx("101010"))
        P([(-30, -45), (30, -45), (30, -35), (-30, -35)], hx("101010"))
    elif f["glasses"]:
        ctx.set_source_rgb(*hx("2A2A2E")); ctx.set_line_width(7)
        for sgn in (-1, 1):
            ex = sgn * dx
            if f["glasses"] == "round":
                ctx.save(); ctx.translate(ex, ey + 2); ctx.scale(1, 0.82); ctx.arc(0, 0, ew + 14, 0, 2 * math.pi); ctx.restore(); ctx.stroke()
            else:
                ctx.rectangle(ex - ew - 14, ey - 20, 2 * ew + 28, 42); ctx.stroke()
        ctx.move_to(-dx + ew + 14, ey - 4); ctx.line_to(dx - ew - 14, ey - 4); ctx.stroke()
    ctx.restore(); ctx.save(); ctx.translate(hs, 0); ctx.scale(hw, 1)
    _hair(ctx, P, c)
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

def bg_shelves(ctx):      # arhīvs / grāmatvedība: plaukti ar mapēm
    poly(ctx, [(0, 0), (W, 0), (W, H), (0, H)], hx("2E2A26"))
    for k in range(4):
        y = 300 + k * 300
        poly(ctx, [(40, y + 230), (1040, y + 230), (1040, y + 250), (40, y + 250)], hx("6E5238"))
        for i in range(14):
            x = 60 + i * 70; col = (hx("3E5C7A"), hx("5A6E4A"), hx("7A6A52"), hx("4A4A56"))[(i + k) % 4]
            poly(ctx, [(x, y + 60 + (i * 7 + k * 13) % 40), (x + 56, y + 60 + (i * 7 + k * 13) % 40), (x + 56, y + 230), (x, y + 230)], col)

def bg_deck(ctx):        # kuģa klājs: debesis, jūra, margas
    poly(ctx, [(0, 0), (W, 0), (W, 900), (0, 900)], hx("7FA8C4"))
    poly(ctx, [(0, 900), (W, 900), (W, 1250), (0, 1250)], hx("2E5E80"))
    poly(ctx, [(0, 900), (W, 900), (W, 930), (0, 930)], hx("4A7EA0"))
    poly(ctx, [(0, 1250), (W, 1250), (W, H), (0, H)], hx("8A6E50"))
    poly(ctx, [(0, 1000), (W, 1000), (W, 1024), (0, 1024)], WHITE)
    for x in range(30, W, 150): poly(ctx, [(x, 1000), (x + 16, 1000), (x + 16, 1250), (x, 1250)], WHITE)

def bg_workshop(ctx):    # darbnīca: perforēts dēlis ar instrumentiem
    poly(ctx, [(0, 0), (W, 0), (W, H), (0, H)], hx("3A3A36"))
    poly(ctx, [(40, 260), (1040, 260), (1040, 1100), (40, 1100)], hx("A8895E"))
    for y in range(300, 1080, 60):
        for x in range(80, 1020, 60): poly(ctx, [(x, y), (x + 8, y), (x + 8, y + 8), (x, y + 8)], hx("7E6440"))
    poly(ctx, [(120, 380), (150, 380), (150, 640), (120, 640)], hx("6B7075")); poly(ctx, [(95, 360), (175, 360), (175, 400), (95, 400)], hx("50555A"))
    poly(ctx, oct_(900, 520, 70), hx("6B7075")); poly(ctx, oct_(900, 520, 40), hx("A8895E"))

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
    body = ["Raksti TERMIŅI –", "parādīsim sistēmu."] if body is None else body   # [] = bez aicinājuma rindas (formāts v3: tikai jautājums)
    ctx.set_source_rgb(0, 0, 0); ctx.paint()
    ctx.select_font_face("Archivo Black"); ctx.set_font_size(112)
    total = len(head) * 132 + (40 + len(body) * 100 if body else 0)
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
# Varoņu reģistrs: kadra aina = varoņa vārds (piem. ("KLIENTS", "KLIENTS", "Tas arī viss?", 1.6, "worried")).
# (definīcija, fons, pagrieziena sākuma leņķis). Katrs varonis VIENMĒR ar savu fonu un definīciju.
CHARACTERS = {
    "ERVINS": (ERV, bg_wood, 0.35), "KOLEGIS": (KOL, bg_office, -0.35), "INSPEKTORS": (INS, bg_door, 0.0),
    "JANIS": (JAN, bg_wood, 0.2), "KLIENTS": (KLIENTS, bg_office, 0.3), "GRAMATVEDE": (GRAMATVEDE, bg_shelves, -0.3),
    "JAUNAIS": (JAUNAIS, bg_office, 0.3), "KAPTEINIS": (KAPTEINIS, bg_deck, -0.25), "MEISTARS": (MEISTARS, bg_workshop, 0.25),
}

# ---------------- pilna auguma varonis ----------------
# Pilnam augumam ir SAVS ķermenis (ne tuvplāna rumpis): pleci, krūtis, josta, gurni, kājas, rokas ar elkoņiem.
# Galva (seja, mati, ausis) nāk no draw_char ar to pašu definīciju kā tuvplānā, tāpēc varonis izskatās vienādi.
# Proporcijas varoņa koordinātās: galvas centrs (0,0), zods ~265, pleci 330, josta 1060, gurni 1250, pēdas 2700.
PANTS = {"erv": hx("2B3442"), "kol": hx("2A2D33"), "ins": hx("3D4A3A"), "jan": hx("C9B48A"), "klients": hx("2B3A55"),
         "gramatvede": hx("3A2E2A"), "jaunais": hx("6B6250"), "kapteinis": hx("1F2C46"), "meistars": hx("2F5D8A")}
SHOES = {"erv": hx("1A1A1C"), "kol": hx("E8E8E4"), "ins": hx("5A3A22"), "jan": hx("8A6A44"), "klients": hx("201812"),
         "gramatvede": hx("4A2A22"), "jaunais": hx("E8E8E4"), "kapteinis": hx("141414"), "meistars": hx("3A2A1E")}
FULL_H = 3050   # galvas augša (-350) līdz pēdām (2700)

def _shade(col, k): return tuple(min(1, max(0, v * k)) for v in col)

def _full_torso(P, c):
    st = c.get("top_style", c["style"]); T, Tl, Td = c["top"], c["top_l"], c["top_d"]
    body = [(-305, 340), (-120, 318), (0, 330), (120, 318), (305, 340), (300, 470), (225, 1060), (240, 1250), (-240, 1250), (-225, 1060), (-300, 470)]
    P(body, T)
    P([(120, 318), (305, 340), (300, 470), (225, 1060), (240, 1250), (130, 1250), (150, 600)], Tl)   # gaismas puse
    P([(-305, 340), (-200, 330), (-215, 560), (-175, 1250), (-240, 1250), (-225, 1060), (-300, 470)], Td)  # ēnas puse
    if st == "erv":
        P([(-100, 316), (-60, 336), (0, 344), (60, 336), (100, 316), (106, 330), (62, 352), (0, 362), (-62, 352), (-106, 330)], Tl)
        P([(-228, 1060), (228, 1060), (238, 1110), (-238, 1110)], _shade(T, 0.7))
    elif st == "kol":   # hūdija: kapuce ap kaklu, auklas, kabata, apakšmala
        P([(-170, 322), (-100, 314), (0, 352), (100, 314), (170, 322), (130, 400), (0, 420), (-130, 400)], Td)
        P([(-38, 400), (-28, 400), (-28, 560), (-38, 560)], WHITE); P([(28, 400), (38, 400), (38, 560), (28, 560)], WHITE)
        P([(-160, 820), (160, 820), (180, 1000), (-180, 1000)], Td)
        P([(-230, 1180), (230, 1180), (240, 1250), (-240, 1250)], Td)
    elif st == "ins":   # pelēks krekls + atstarojošā veste
        V, Vd, R = hx("D9E021"), hx("B5BB18"), hx("C9CED2")
        P([(-260, 360), (-120, 322), (-60, 345), (-110, 1250), (-240, 1250), (-225, 1060), (-285, 470)], V)
        P([(260, 360), (120, 322), (60, 345), (110, 1250), (240, 1250), (225, 1060), (285, 470)], Vd)
        for y in (760, 960):
            P([(-262, y), (-90, y), (-92, y + 34), (-258, y + 34)], R); P([(262, y), (90, y), (92, y + 34), (258, y + 34)], R)
    elif st == "jan":
        P([(-100, 318), (0, 470), (100, 318), (60, 318), (0, 420), (-60, 318)], c["skin_d"])
        P([(-110, 318), (-20, 480), (-60, 520), (-170, 340)], Tl); P([(110, 318), (20, 480), (60, 520), (170, 340)], Td)
        for (dx, dy) in [(-200, 500), (-120, 700), (-220, 900), (180, 520), (200, 760), (110, 960), (-60, 1100), (60, 820)]:
            P(oct_(dx, dy, 22), WHITE); P(oct_(dx, dy, 8), hx("F2D04A"))
    elif st == "suit":
        P([(-100, 318), (0, 640), (100, 318), (60, 322), (0, 380), (-60, 322)], hx("F0F0EE"))
        P([(-14, 352), (14, 352), (24, 380), (0, 640), (-24, 380)], hx("7A1F2B"))
        P([(-100, 318), (-170, 350), (-50, 760), (0, 640)], Td); P([(100, 318), (170, 350), (50, 760), (0, 640)], Tl)
        P([(0, 640), (8, 1250), (-8, 1250)], Td)
        for by in (840, 980): P(oct_(-22, by, 11), _shade(T, 0.6))
    elif st == "cardigan":
        P([(-100, 318), (-40, 1250), (40, 1250), (100, 318), (60, 322), (0, 360), (-60, 322)], hx("EEEAE2"))
        for by in (560, 760, 960): P(oct_(-58, by, 10), Td)
    elif st == "captain":
        P([(-100, 318), (0, 430), (100, 318), (60, 322), (0, 380), (-60, 322)], hx("F0F0EE"))
        for by in (560, 760, 960):
            P(oct_(-70, by, 15), hx("D4AF37")); P(oct_(70, by, 15), hx("D4AF37"))
        P([(-305, 340), (-215, 330), (-212, 372), (-302, 384)], hx("D4AF37")); P([(305, 340), (215, 330), (212, 372), (302, 384)], hx("D4AF37"))
        P([(-228, 1060), (228, 1060), (238, 1110), (-238, 1110)], hx("101826"))
    elif st == "overalls":
        B, Bd = hx("2F5D8A"), hx("244A6E")
        P([(-170, 340), (-120, 340), (-130, 700), (-180, 700)], B); P([(170, 340), (120, 340), (130, 700), (180, 700)], Bd)
        P([(-200, 700), (200, 700), (240, 1250), (-240, 1250)], B)
        P(oct_(-155, 700, 13), hx("C9CED2")); P(oct_(155, 700, 13), hx("C9CED2"))
        P([(-80, 780), (80, 780), (80, 900), (-80, 900)], Bd)
    elif st == "sweater":
        P([(-100, 314), (-30, 380), (0, 350), (30, 380), (100, 314), (60, 318), (0, 344), (-60, 318)], WHITE)
        P([(-232, 1170), (232, 1170), (240, 1250), (-240, 1250)], Td)
        for x in range(-210, 220, 40): P([(x, 1176), (x + 8, 1176), (x + 8, 1244), (x, 1244)], _shade(Td, 0.85))

def _arm(P, c, sg, pose):
    """sg=-1 kreisā (ēnas) puse, +1 labā (gaismas) puse. Plecs (±300,360)."""
    sleeve = c["top_l"] if sg > 0 else c["top_d"]; cuff = _shade(sleeve, 0.85); sk = c["skin"]
    if c.get("top_style", c["style"]) == "jan": cuff = sleeve
    sh = (sg * 300, 360)
    if pose == "phone" and sg > 0:   # tikai augšdelms; apakšdelms ar telefonu tiek zīmēts priekšā galvai (draw_full)
        el = (370, 720)
        P([(sh[0] - 60, sh[1]), (sh[0] + 55, sh[1] + 20), (el[0] + 52, el[1]), (el[0] - 52, el[1] + 20)], sleeve)
        return
    if pose == "cross":
        el = (sg * 330, 780)
        P([(sh[0] - sg * 60, sh[1]), (sh[0] + sg * 55, sh[1] + 20), (el[0] + sg * 50, el[1]), (el[0] - sg * 55, el[1])], sleeve)
        return   # apakšdelmi tiek zīmēti pāri krūtīm draw_full beigās
    el = (sg * 325, 820); wr = (sg * 320, 1220)
    P([(sh[0] - sg * 60, sh[1]), (sh[0] + sg * 55, sh[1] + 20), (el[0] + sg * 52, el[1]), (el[0] - sg * 50, el[1])], sleeve)
    P([(el[0] - sg * 50, el[1]), (el[0] + sg * 52, el[1]), (wr[0] + sg * 44, wr[1]), (wr[0] - sg * 44, wr[1])], sleeve)
    P([(wr[0] - sg * 46, wr[1] - 30), (wr[0] + sg * 46, wr[1] - 30), (wr[0] + sg * 46, wr[1]), (wr[0] - sg * 46, wr[1])], cuff)
    P([(wr[0] - sg * 38, wr[1]), (wr[0] + sg * 40, wr[1]), (wr[0] + sg * 34, wr[1] + 95), (wr[0] - sg * 30, wr[1] + 100)], sk)

def draw_full(ctx, c, ox, feet_y, s=0.39, mouth=0.0, expr="neutral", blink=False, turn=0.0, tilt=0.0, bob=0.0,
              arms="down", step=0.0, shadow=True):
    """Varonis pilnā augumā (pēdas uz feet_y). arms: "down" | "phone" | "cross"."""
    f = {**FACE_DEFAULT, **c.get("face", {})}
    oy = feet_y - 2700 * s
    pants = PANTS.get(c["style"], hx("2A2D33")); shoe = SHOES.get(c["style"], hx("17181A"))
    ctx.save(); ctx.translate(ox, oy); ctx.scale(s, s)
    P = lambda pts, col: poly(ctx, pts, col)
    if shadow:
        ctx.save(); ctx.translate(0, 2700); ctx.scale(1, 0.18); ctx.set_source_rgba(0, 0, 0, 0.28)
        ctx.arc(0, 0, 330, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    ctx.save(); ctx.scale(f["sw"], 1)
    # kājas
    for sg in (-1, 1):
        st = step * 50 * sg; col = pants if sg > 0 else _shade(pants, 0.82)
        P([(sg * 12, 1240), (sg * 236, 1240), (sg * 205 + st, 1960), (sg * 190 + st, 2640), (sg * 40 + st, 2640), (sg * 32 + st, 1960)], col)
        P([(sg * 120 + st, 1900), (sg * 205 + st, 1960), (sg * 200 + st, 2000), (sg * 118 + st, 1950)], _shade(col, 0.85))   # celis
        P([(sg * 28 + st, 2630), (sg * 200 + st, 2630), (sg * 230 + st, 2680), (sg * 232 + st, 2705), (sg * 22 + st, 2705)], shoe)
    # kakls
    nk = f["nk"]
    P([(-70 * nk, 180), (70 * nk, 180), (78 * nk, 340), (-78 * nk, 340)], c["skin_d"])
    P([(-66 * nk, 250), (66 * nk, 250), (72 * nk, 300), (-72 * nk, 300)], c["skin_dd"])
    _arm(P, c, -1, arms)            # aizmugurējā roka zem rumpja malas
    _full_torso(P, c)
    _arm(P, c, 1, arms)
    if arms == "cross":
        sk = c["skin"]
        lum = 0.3 * c["top_l"][0] + 0.59 * c["top_l"][1] + 0.11 * c["top_l"][2]
        lo, hi = (_shade(c["top_l"], 1.25), _shade(c["top_l"], 1.7)) if lum < 0.25 else (c["top_l"], _shade(c["top_l"], 1.1))   # gaišam apģērbam bez neona
        P([(-300, 860), (300, 800), (300, 840), (-300, 900)], _shade(c["top_d"], 0.6))      # ēna zem rokām
        P([(-340, 760), (250, 700), (262, 800), (-330, 860)], c["top_d"])                    # aizmugurējais apakšdelms
        P([(-250, 700), (340, 760), (330, 860), (-262, 800)], lo)                            # priekšējais apakšdelms
        P([(-250, 700), (340, 760), (338, 778), (-252, 718)], hi)                            # gaismas mala
        P([(-262, 800), (330, 860), (328, 872), (-262, 812)], _shade(c["top_d"], 0.7))       # krokas līnija
        P(oct_(300, 770, 48), sk); P(oct_(-300, 760, 48), c["skin_d"])
    ctx.restore(); ctx.restore()
    # galva no tās pašas definīcijas (bez tuvplāna rumpja)
    draw_char(ctx, c, ox, oy, s, mouth, expr, blink, look=turn, tilt=tilt, turn=turn, bob=bob, body=False)
    if arms == "phone":   # roka ar telefonu ir PRIEKŠĀ galvai (pie auss)
        ctx.save(); ctx.translate(ox, oy); ctx.scale(s, s); ctx.scale(f["sw"], 1)
        P = lambda pts, col: poly(ctx, pts, col)
        sl = c["top_l"]
        P([(422, 720), (318, 740), (200, 200), (300, 170)], sl)                         # apakšdelms
        P(oct_(370, 728, 54), sl)                                                        # elkonis
        P([(205, 205), (300, 175), (306, 205), (212, 235)], _shade(sl, 0.85))            # aproce
        P([(190, -120), (262, -120), (262, 120), (190, 120)], hx("111214"))              # telefons pie auss
        P([(198, -108), (254, -108), (254, 108), (198, 108)], hx("2A2E34"))
        P([(205, 60), (290, 40), (305, 175), (215, 205)], c["skin"])                     # plauksta
        P([(196, 20), (226, 14), (232, 70), (202, 76)], c["skin_d"])                     # īkšķis
        ctx.restore()

def draw_recline(ctx, c, hip_x, hip_y, s=0.34, mouth=0.0, expr="neutral", blink=False, turn=0.0, bob=0.0,
                 phone=False, lean=-58, head_lean=-14, lounger=True):
    """Varonis guļus/atlaidies sauļošanās krēslā (sāna skats): kājas pa labi, rumpis atgāzts pa kreisi augšup.
    Ķermenis = draw_full ķermenis (tās pašas krāsas/apģērbs), galva = draw_char(body=False) ar to pašu definīciju.
    lean = rumpja leņķis grādos (negatīvs = atgāzts), head_lean = galvas leņķis (mazāks, lai seja ir gandrīz taisni)."""
    f = {**FACE_DEFAULT, **c.get("face", {})}
    th, tt = math.radians(lean), math.radians(head_lean)
    def rot(x, y, a): return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))
    def T_torso(x, y):
        dx, dy = rot(x * s, (y - 1250) * s, th); return (hip_x + dx, hip_y + dy)
    nx, ny = T_torso(0, 330)
    hdx, hdy = rot(0, -330 * s, tt); hcx, hcy = nx + hdx, ny + hdy + bob * s
    def T_head(x, y):
        dx, dy = rot(x * s, y * s, tt); return (hcx + dx, hcy + dy)
    pants = PANTS.get(c["style"], hx("2A2D33")); shoe = SHOES.get(c["style"], hx("17181A"))
    P = lambda pts, col: poly(ctx, pts, col)
    if lounger:   # sauļošanās krēsls: atzveltne rumpja rāmī (aiz muguras), sēdeklis kāju rāmī (zem kājām), rāmja kājas
        B, Wt, F = hx("2C86B0"), WHITE, hx("C9CED2")
        ctx.save(); ctx.translate(hip_x, hip_y); ctx.rotate(-math.pi / 2 + 0.06); ctx.scale(s, s); ctx.translate(0, -1250)
        P([(-300, 1150), (300, 1150), (300, 2780), (-300, 2780)], F)
        for k in range(8):
            y0 = 1170 + k * 200; P([(-280, y0), (280, y0), (280, y0 + 100), (-280, y0 + 100)], B)
            P([(-280, y0 + 100), (280, y0 + 100), (280, y0 + 200), (-280, y0 + 200)], Wt)
        ctx.restore()
        ctx.save(); ctx.translate(hip_x, hip_y); ctx.rotate(th); ctx.scale(s, s); ctx.translate(0, -1250)
        P([(-330, 120), (330, 120), (330, 1300), (-330, 1300)], F)
        for k in range(6):
            y0 = 140 + k * 190; P([(-310, y0), (310, y0), (310, y0 + 95), (-310, y0 + 95)], B)
            P([(-310, y0 + 95), (310, y0 + 95), (310, y0 + 190), (-310, y0 + 190)], Wt)
        ctx.restore()
        for lx, ly in ((hip_x - 40 * s, hip_y + 300 * s), (hip_x + 1500 * s, hip_y + 250 * s)):   # rāmja kājas līdz smiltīm
            P([(lx - 14 * s, ly), (lx + 14 * s, ly), (lx + 30 * s, ly + 330 * s), (lx - 2 * s, ly + 330 * s)], hx("9AA0A6"))
        ctx.save(); ctx.translate(hip_x + 700 * s, hip_y + 640 * s); ctx.scale(1, 0.12); ctx.set_source_rgba(0, 0, 0, 0.22)
        ctx.arc(0, 0, 1000 * s, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    # kājas pa labi (kāju rāmis = stāvošās kājas pagrieztas par -90°)
    ctx.save(); ctx.translate(hip_x, hip_y); ctx.rotate(-math.pi / 2 + 0.06); ctx.scale(s, s); ctx.translate(0, -1250)
    ctx.scale(f["sw"], 1)
    for sg in (-1, 1):
        col = pants if sg > 0 else _shade(pants, 0.82)
        P([(sg * 12, 1240), (sg * 236, 1240), (sg * 205, 1960), (sg * 190, 2640), (sg * 40, 2640), (sg * 32, 1960)], col)
        P([(sg * 28, 2630), (sg * 200, 2630), (sg * 230, 2680), (sg * 232, 2705), (sg * 22, 2705)], shoe)
    ctx.restore()
    # rumpis + rokas rumpja rāmī
    ctx.save(); ctx.translate(hip_x, hip_y); ctx.rotate(th); ctx.scale(s, s); ctx.translate(0, -1250); ctx.scale(f["sw"], 1)
    _arm(P, c, -1, "down"); _full_torso(P, c); _arm(P, c, 1, "phone" if phone else "down")
    ctx.restore()
    # kakls + galva galvas rāmī
    ctx.save(); ctx.translate(hcx, hcy); ctx.rotate(tt); ctx.scale(s, s)
    nk = f["nk"]
    P([(-70 * nk, 180), (70 * nk, 180), (78 * nk, 380), (-78 * nk, 380)], c["skin_d"])
    ctx.restore()
    ctx.save(); ctx.translate(hcx, hcy); ctx.rotate(tt)
    draw_char(ctx, c, 0, 0, s, mouth, expr, blink, look=turn, turn=turn, body=False)
    ctx.restore()
    if phone:   # apakšdelms no elkoņa (rumpja rāmis) līdz ausij (galvas rāmis)
        e1, e2 = T_torso(422 * f["sw"], 720), T_torso(318 * f["sw"], 740)
        h1, h2 = T_head(200, 200), T_head(300, 170)
        sl = c["top_l"]
        P([e1, e2, h1, h2], sl); P(oct_(*T_torso(370 * f["sw"], 728), 54 * s), sl)
        ctx.save(); ctx.translate(hcx, hcy); ctx.rotate(tt); ctx.scale(s, s)
        P([(205, 205), (300, 175), (306, 205), (212, 235)], _shade(sl, 0.85))
        P([(190, -120), (262, -120), (262, 120), (190, 120)], hx("111214"))
        P([(198, -108), (254, -108), (254, 108), (198, 108)], hx("2A2E34"))
        P([(205, 60), (290, 40), (305, 175), (215, 205)], c["skin"])
        P([(196, 20), (226, 14), (232, 70), (202, 76)], c["skin_d"])
        ctx.restore()
    return (hcx, hcy)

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
           voices=False, brand="NEXPACT", voice_files=None, retro_voice=True, require_all_voices=None,
           music=False, text_tick=False, px=1):
    """px=1: HD - pasaule zīmēta pilnā 1080x1920 ar gludām malām (Ervīna rīkojums 2026-12-30 "kvalitatīvi 2D video").
    px=4: vecais rupjo pikseļu (PS2) režīms."""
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

    # mutes kustība pēc ĪSTĀS balss skaļuma (lūpu sinhronizācija), nevis pēc vienmērīga ritma
    ENV = {}
    for k, clip in SPEECH.items():
        if np.abs(clip).max() > 0:
            hop = 44100 // FPS
            fr = np.array([np.sqrt((clip[j:j + hop] ** 2).mean()) for j in range(0, len(clip), hop)])
            pk = np.percentile(fr, 90) or 1.0
            ENV[k] = np.clip(fr / pk, 0, 1) ** 0.8

    def mouth_amt(i, rel):
        if i not in SPEECH: return 0
        sp = len(SPEECH[i]) / 44100
        if rel < 0.12 or rel > 0.12 + sp: return 0
        if i in ENV:
            j = int((rel - 0.12) * FPS); e = ENV[i]
            return float(e[min(j, len(e) - 1)])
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
        elif scene in CHARACTERS:
            ch, bgf, t0 = CHARACTERS[scene]; turn = t0
            if "turn" in opts: a, b_, sec = opts["turn"]; turn = lerp_e(a, b_, rel / sec)
            if opts.get("look_cam"): turn = lerp_e(t0, 0.0, rel / 0.5)
            bgf(ctx)
            draw_char(ctx, ch, 540, 975, 1.18, m, expr or "neutral", is_blink(t, (sum(map(ord, scene)) % 100) / 100), look=turn, tilt=idle, turn=turn, bob=bob)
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
    b = 0.0 if music else float("inf")   # fona ritms IZSLĒGTS pēc noklusējuma (Ervīns 2026-12-30: "annoying music")
    while b < starts[-1]:
        x = env_x(int(0.25 * SR)); add(b, 0.06 * np.sin(2 * np.pi * (110 * np.exp(-x * 18) + 40) * x) * np.exp(-x * 12))
        x = env_x(int(0.05 * SR)); add(b + 0.25, 0.025 * rng.standard_normal(len(x)) * np.exp(-x * 80))
        b += 0.5
    for (scene, spk, text, dur, expr, opts), s in zip(SHOTS, starts):
        if text_tick and text and scene != "door":   # klikšķis pie subtitru maiņas IZSLĒGTS pēc noklusējuma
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
            pass   # agrāk tikšķi (klikšķi) - noņemti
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
    lw, lh = W // px, H // px
    lo = cairo.ImageSurface(cairo.FORMAT_ARGB32, lw, lh); lctx = cairo.Context(lo)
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
            if px == 1:   # HD: tieši pilnā izšķirtspējā, gludas malas
                hctx.save(); hctx.set_source_rgb(0, 0, 0); hctx.paint(); hctx.set_antialias(cairo.ANTIALIAS_BEST)
                draw_world(hctx, i, t, rel); hctx.restore()
            else:
                lctx.save(); lctx.scale(1 / px, 1 / px); lctx.set_source_rgb(0, 0, 0); lctx.paint(); draw_world(lctx, i, t, rel); lctx.restore()
                lo.flush()
                a = np.frombuffer(lo.get_data(), dtype=np.uint8).reshape(lh, lw, 4)
                hi.flush(); hi_buf[:, :] = np.repeat(np.repeat(a, px, axis=0), px, axis=1).reshape(H, W * 4); hi.mark_dirty()
            for k, l in enumerate(pov): outlined(hctx, l, 540, 345 + k * 96, 80)
            if text:
                for k, l in enumerate(wrap(hctx, text, 80, 830)): outlined(hctx, l, 540, 1360 + k * 96, 80, accent_words)
        hi.flush(); p.stdin.write(hi_buf.tobytes())
    p.stdin.close(); p.wait()
    print("garums", round(DUR, 2), "s; kadri sākas:", [round(float(x), 2) for x in starts])
    return DUR
