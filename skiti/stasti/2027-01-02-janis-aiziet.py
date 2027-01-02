# Stāsts J4: "Jānis aiziet" (sērija "Jānis", FORMĀTS v3: ~13 s)
# 0 s: Jānis ar kasti (kastē oranža mape "TERMIŅI") soļo uz durvīm: "Nu tad… atā!"
# -> Ervīns tuvplānā: "…Jāni. Mape." -> plāns kadrs: Jānis lēnām atdod mapi
# -> Jānis tuvplānā šokā, Ervīns aizkadrā: "Un galvu?" -> sistēma (3 s): "Termiņi paliek sistēmā." -> jautājums.
# Sistēmai tikai vispārīgais (termiņi vienuviet). Pilns augums ar draw_full (galva no tās pašas definīcijas).
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dzinejs import *
from dzinejs import _shade

_here = os.path.dirname(__file__)
def _load(name, fn):
    sp = importlib.util.spec_from_file_location(name, os.path.join(_here, fn))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
J2 = _load("j2", "2026-12-31-janis-parole.py")       # sistēmas kadrs (bez oranžās laternas)
J3 = _load("j3", "2027-01-01-inspektors-durvis.py")  # birojs (office_room), FLOOR_Y

FLOOR_Y = J3.FLOOR_Y
DX0, DX1, DY0 = 90, 470, 600       # atvērtās durvis kreisajā pusē


def open_door(ctx):
    """Atvērtas durvis uz gaiteni kreisajā pusē (aploda, gaišs gaitenis, vērtne atvērta pret sienu)."""
    poly(ctx, [(DX0 - 36, DY0 - 36), (DX1 + 36, DY0 - 36), (DX1 + 36, FLOOR_Y), (DX0 - 36, FLOOR_Y)], hx("4A3324"))
    poly(ctx, [(DX0 - 36, DY0 - 36), (DX1 + 36, DY0 - 36), (DX1 + 36, DY0 - 24), (DX0 - 36, DY0 - 24)], hx("6B4A35"))
    poly(ctx, [(DX0, DY0), (DX1, DY0), (DX1, FLOOR_Y), (DX0, FLOOR_Y)], hx("9EA6AC"))
    poly(ctx, [(DX0, DY0), (DX1, DY0), (DX1, DY0 + 56), (DX0, DY0 + 56)], hx("C4CACE"))
    poly(ctx, [(DX0, 1300), (DX1, 1300), (DX1, FLOOR_Y), (DX0, FLOOR_Y)], hx("7E868C"))
    # gaiteņa gaisma uz grīdas
    ctx.set_source_rgba(1, 1, 1, 0.07)
    ctx.move_to(DX0, FLOOR_Y); ctx.line_to(DX1, FLOOR_Y); ctx.line_to(DX1 + 160, H); ctx.line_to(DX0 - 60, H); ctx.close_path(); ctx.fill()
    # vērtne atvērta pret istabu (pa kreisi, perspektīvā)
    poly(ctx, [(DX0, DY0), (DX0 - 150, DY0 - 90), (DX0 - 150, FLOOR_Y + 60), (DX0, FLOOR_Y)], hx("6A4630"))
    poly(ctx, [(DX0 - 20, DY0 + 60), (DX0 - 130, DY0 - 10), (DX0 - 130, 960), (DX0 - 20, 980)], hx("7A5238"))
    poly(ctx, oct_(DX0 - 120, 1030, 14), hx("C9A75A"))


def folder(ctx, x, y, rot=0.0, sc=1.0):
    """Oranžā mape "TERMIŅI" (vienīgais oranžais akcents kadrā)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(sc, sc)
    ctx.set_source_rgba(0, 0, 0, 0.3); ctx.rectangle(-92 + 8, -120 + 10, 184, 240); ctx.fill()
    poly(ctx, [(-92, -120), (92, -120), (92, 120), (-92, 120)], ORG)
    poly(ctx, [(-92, -120), (-40, -120), (-34, -134), (-86, -134)], _shade(ORG, 0.85))     # mapes ausiņa
    poly(ctx, [(-92, -120), (-78, -120), (-78, 120), (-92, 120)], _shade(ORG, 0.78))        # mugura
    poly(ctx, [(-60, -60), (80, -60), (80, -6), (-60, -6)], hx("F2E6D8"))                    # etiķete
    ctx.select_font_face("Archivo Black"); ctx.set_font_size(21); ctx.set_source_rgb(*hx("1A1410"))
    e = ctx.text_extents("TERMIŅI"); ctx.move_to(10 - e[4] / 2 - e[0], -24); ctx.show_text("TERMIŅI")
    ctx.restore()


def box(ctx, cx, top, w=290, h=200, with_folder=True, skin=None):
    """Kartona kaste rokās (priekšā rumpim), mape izslejas no tās; plaukstas uz kastes sāniem."""
    if with_folder:
        folder(ctx, cx + 40, top - 40, rot=0.12, sc=0.72)
    poly(ctx, [(cx - w / 2, top), (cx + w / 2, top), (cx + w / 2 - 8, top + h), (cx - w / 2 + 8, top + h)], hx("B08A5A"))
    poly(ctx, [(cx - w / 2, top), (cx + w / 2, top), (cx + w / 2, top + 26), (cx - w / 2, top + 26)], hx("C9A06C"))   # augšmala
    poly(ctx, [(cx + w / 2 - 70, top), (cx + w / 2, top), (cx + w / 2 - 8, top + h), (cx + w / 2 - 64, top + h)], hx("9A7650"))
    poly(ctx, [(cx - 20, top + 26), (cx + 20, top + 26), (cx + 20, top + h), (cx - 20, top + h)], hx("C8B27A"))      # līmlente
    poly(ctx, [(cx - 110, top + 80), (cx - 50, top + 80), (cx - 50, top + 104), (cx - 110, top + 104)], hx("7A5A3A"))   # rokturis
    if skin:
        for sg in (-1, 1):
            poly(ctx, oct_(cx + sg * (w / 2 + 6), top + 110, 26, 1.3), skin if sg > 0 else _shade(skin, 0.86))
    # kaktuss kastē (Jāņa galda lieta)
    poly(ctx, [(cx - 100, top - 52), (cx - 76, top - 52), (cx - 76, top + 4), (cx - 100, top + 4)], hx("4E7A4A"))
    poly(ctx, [(cx - 112, top - 4), (cx - 64, top - 4), (cx - 68, top + 18), (cx - 108, top + 18)], hx("9A5A3A"))


def scene_iziet(ctx, t, rel, info):
    """0 s: Jānis ar kasti soļo uz atvērtajām durvīm; pagriež galvu pret kameru: "Nu tad… atā!"."""
    J3.office_room(ctx, t)
    open_door(ctx)
    x = lerp_e(760, 560, rel / info["dur"])
    st = math.sin(rel * 9)
    turn = lerp_e(-0.45, -0.1, (rel - 0.2) / 0.5)
    s = 0.4; feet = 1840 - 6 * abs(st)
    draw_full(ctx, JAN, x, feet, s, info["mouth"], "smug", is_blink(t, .5), turn=turn, tilt=info["idle"] * 0.5,
              bob=info["bob"], arms="down", step=0.6 * st)
    oy = feet - 2700 * s
    box(ctx, x, oy + 0.4 * 780, skin=JAN["skin"])


def scene_atdod(ctx, t, rel, info):
    """Plāns kadrs: Jānis (pie durvīm) lēnām pasniedz mapi Ervīnam."""
    z = lerp_e(1.0, 1.08, rel / info["dur"])
    ctx.translate(540, 1150); ctx.scale(z, z); ctx.translate(-540, -1150)
    J3.office_room(ctx, t)
    open_door(ctx)
    jx, ex = 330, 800; s = 0.4; oy = 1840 - 2700 * s
    draw_full(ctx, JAN, jx, 1840, s, 0, "worried", is_blink(t, .5), turn=0.35, tilt=info["idle"] * 0.5, arms="down")
    draw_full(ctx, ERV, ex, 1840, s, 0, "smug", is_blink(t, .2), turn=-0.35, tilt=info["idle"] * 0.5, arms="down")
    top = oy + 0.4 * 780
    box(ctx, jx, top, with_folder=False, skin=JAN["skin"])
    k = lerp_e(0.0, 1.0, (rel - 0.15) / 0.9)       # mape lēnām pāriet no kastes uz Ervīna roku
    fx = jx + 40 + (ex - 150 - jx - 40) * k
    fy = top - 40 + (oy + 0.4 * 1200 - (top - 40)) * k - 60 * math.sin(k * math.pi)
    folder(ctx, fx, fy, rot=0.12 * (1 - k), sc=0.72)
    if k < 0.98:   # Jāņa roka turas pie mapes līdz pēdējam brīdim
        poly(ctx, oct_(fx - 66, fy + 20, 24, 1.2), JAN["skin"])
    else:
        poly(ctx, oct_(fx + 40, fy + 70, 24, 1.2), ERV["skin"])


def scene_galvu(ctx, t, rel, info):
    """Jānis tuvplānā sastingst (Ervīns aizkadrā: "Un galvu?"); kamera lēnām pietuvojas."""
    z = 1 + 0.12 * min(1, rel / info["dur"])
    ctx.translate(540, 760); ctx.scale(z, z); ctx.translate(-540, -760)
    J3.office_room(ctx, t)
    open_door(ctx)
    turn = lerp_e(0.35, 0.0, (rel - 0.15) / 0.5)
    draw_char(ctx, JAN, 540, 975, 1.18, 0, "shock", is_blink(t, .5), look=turn, tilt=info["idle"], turn=turn, bob=0)


def scene_sistema(ctx, t, rel, info):
    J2.scene_sistema(ctx, t, rel, info)


def sfx_box(add, s, dur, rng):
    L = int(0.3 * 44100); x = np.arange(L) / 44100        # kartona kastes švīkstiens 0. sekundē
    add(s, 0.22 * np.convolve(rng.standard_normal(L), np.ones(8) / 8, mode="same") * np.exp(-x * 9))
    for k in range(4):                                     # soļi
        x = np.arange(int(0.12 * 44100)) / 44100
        add(s + 0.02 + k * 0.38, 0.5 * np.sin(2 * np.pi * 70 * x) * np.exp(-x * 40) + 0.06 * rng.standard_normal(len(x)) * np.exp(-x * 80))


def sfx_paper(add, s, dur, rng):
    L = int(0.5 * 44100); x = np.arange(L) / 44100        # mape izslīd no kastes
    add(s + 0.2, 0.16 * np.convolve(rng.standard_normal(L), np.ones(5) / 5, mode="same") * np.sin(np.pi * x / x[-1]))


def sfx_freeze(add, s, dur, rng):
    L = int(0.35 * 44100); x = np.arange(L) / 44100        # kaste nodreb rokās (kartona krakšķis)
    add(s + 0.05, 0.14 * np.convolve(rng.standard_normal(L), np.ones(3) / 3, mode="same") * np.exp(-x * 14))


SHOTS = [
    ("iziet", "JANIS", "Nu tad… atā!", 1.9, ""),
    ("ERVINS", "ERVINS", "…Jāni. Mape.", 1.6, "smug"),
    ("atdod", None, "", 2.0, ""),
    ("galvu", "ERVINS", "Un galvu?", 1.8, ""),
    ("sistema", "ERVINS", "Termiņi paliek sistēmā.", 3.0, ""),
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
    render(SHOTS, pov=["POV: Jāņa pēdējā", "darba diena"], out=sys.argv[1],
           scenes={"iziet": scene_iziet, "atdod": scene_atdod, "galvu": scene_galvu, "sistema": scene_sistema},
           sfx={"iziet": sfx_box, "atdod": sfx_paper, "galvu": sfx_freeze, "sistema": J2.J1.sfx_whoosh},
           accent_words=(), voice_files=vf,
           end_head=[("KAS AIZIET", WHITE), ("KOPĀ AR", WHITE), ("JĀNI?", ORG)], end_body=[])
