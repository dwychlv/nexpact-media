# Stāsts J2: "Jāņa parole" (sērija "Jānis", FORMĀTS v3: ~13-14 s)
# 0 s: Excel uzlec paroles logs, kļūdas skaņa -> Kolēģis zvana Jānim -> Jānis pludmalē: "Parole ir uz līmlapiņas."
# -> līmlapiņa uz monitora: "PAROLE: uz līmlapiņas" -> sistēma 3 s -> jautājums.
# Balsis: ElevenLabs (orig/), paātrinātas ar atempo 1,25 un saīsinātām pauzēm, lai skits iekļautos 15 s.
# Sistēmai tikai vispārīgais: viss vienuviet, redzams visai komandai.
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dzinejs import *
from dzinejs import _shade

# J1 ainas (pludmale, Jānis krēslā, Ervīna sistēmas kadrs, telefona roka) - tās pašas, lai Jānis un sistēma izskatās vienādi
_sp = importlib.util.spec_from_file_location("j1", os.path.join(os.path.dirname(__file__), "2026-12-30-janis-atvalinajuma.py"))
J1 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(J1)


def office_desk(ctx, t, desk_y=1300):
    """Detalizēts biroja galds: siena ar logu un gaismas kūli, plaukts, galds ar ēnu, krūze, lampa."""
    poly(ctx, [(-600, -600), (W + 600, -600), (W + 600, desk_y), (-600, desk_y)], hx("2C3036"))       # siena
    poly(ctx, [(-600, desk_y - 120), (W + 600, desk_y - 120), (W + 600, desk_y), (-600, desk_y)], hx("262A2F"))
    # logs kreisajā pusē + gaismas kūlis pāri sienai
    poly(ctx, [(-160, 300), (240, 300), (240, 1000), (-160, 1000)], hx("1C1F23"))
    poly(ctx, [(-140, 320), (220, 320), (220, 980), (-140, 980)], hx("8FB3CC"))
    poly(ctx, [(-140, 320), (60, 320), (-140, 620)], hx("B4CFE0"))
    poly(ctx, [(30, 320), (44, 320), (44, 980), (30, 980)], hx("1C1F23")); poly(ctx, [(-140, 640), (220, 640), (220, 654), (-140, 654)], hx("1C1F23"))
    ctx.set_source_rgba(1, 0.97, 0.88, 0.07)
    ctx.move_to(220, 320); ctx.line_to(760, 560); ctx.line_to(900, desk_y); ctx.line_to(220, 980); ctx.close_path(); ctx.fill()
    # plaukts ar mapēm labajā pusē
    poly(ctx, [(900, 360), (W + 600, 360), (W + 600, 380), (900, 380)], hx("5A4330"))
    for i, col in enumerate(("3E5C7A", "5A6E4A", "7A6A52", "4A4A56")):
        x = 920 + i * 46; poly(ctx, [(x, 250 + i * 6), (x + 38, 250 + i * 6), (x + 38, 360), (x, 360)], hx(col))
    # galds ar priekšējo malu un ēnu
    poly(ctx, [(-600, desk_y), (W + 600, desk_y), (W + 600, desk_y + 46), (-600, desk_y + 46)], hx("B08A62"))
    poly(ctx, [(-600, desk_y), (W + 600, desk_y), (W + 600, desk_y + 10), (-600, desk_y + 10)], hx("C9A27A"))
    poly(ctx, [(-600, desk_y + 46), (W + 600, desk_y + 46), (W + 600, H + 700), (-600, H + 700)], hx("6E5238"))
    poly(ctx, [(-600, desk_y + 46), (W + 600, desk_y + 46), (W + 600, desk_y + 80), (-600, desk_y + 80)], hx("553F2B"))


def monitor(ctx, x0, y0, x1, y1):
    """Monitora rāmis ar kāju; atgriež ekrāna iekšējo laukumu."""
    cx = (x0 + x1) / 2
    poly(ctx, [(cx - 50, y1), (cx + 50, y1), (cx + 70, 1300), (cx - 70, 1300)], hx("2E3136"))
    poly(ctx, [(cx - 170, 1290), (cx + 170, 1290), (cx + 180, 1306), (cx - 180, 1306)], hx("2E3136"))
    ctx.set_source_rgba(0, 0, 0, 0.25); ctx.save(); ctx.translate(cx, 1306); ctx.scale(1, 0.12); ctx.arc(0, 0, 260, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    poly(ctx, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], hx("1A1C1F"))
    poly(ctx, [(x0, y0), (x1, y0), (x1, y0 + 8), (x0, y0 + 8)], hx("3A3E44"))
    return (x0 + 22, y0 + 22, x1 - 22, y1 - 22)


def excel_sheet(ctx, sx0, sy0, sx1, sy1):
    poly(ctx, [(sx0, sy0), (sx1, sy0), (sx1, sy1), (sx0, sy1)], hx("F2F2F0"))
    poly(ctx, [(sx0, sy0), (sx1, sy0), (sx1, sy0 + 44), (sx0, sy0 + 44)], hx("4F7A5C"))
    ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(26)
    for k, L in enumerate("ABCD"):
        x = sx0 + 70 + k * ((sx1 - sx0 - 90) / 4)
        poly(ctx, [(x, sy0 + 44), (x + 2, sy0 + 44), (x + 2, sy1), (x, sy1)], hx("D2D6D8"))
        ctx.set_source_rgb(*hx("6A7378")); ctx.move_to(x + 20, sy0 + 76); ctx.show_text(L)
    r = 0; y = sy0 + 90
    while y + 40 < sy1:
        poly(ctx, [(sx0, y + 40), (sx1, y + 40), (sx1, y + 42), (sx0, y + 42)], hx("D2D6D8"))
        for k in range(4):
            x = sx0 + 84 + k * ((sx1 - sx0 - 90) / 4); w_ = (60, 120, 90, 70)[(k + r) % 4]
            poly(ctx, [(x, y + 14), (x + w_, y + 14), (x + w_, y + 28), (x, y + 28)], hx("A9B0B4"))
        y += 46; r += 1


def pass_dialog(ctx, cx, cy, dots, err=0.0, shake=0.0):
    dx = shake
    poly(ctx, [(cx - 250 + dx + 10, cy - 150 + 14), (cx + 250 + dx + 10, cy - 150 + 14), (cx + 250 + dx + 10, cy + 150 + 14), (cx - 250 + dx + 10, cy + 150 + 14)], hx("9AA0A6"))  # ēna
    poly(ctx, [(cx - 250 + dx, cy - 150), (cx + 250 + dx, cy - 150), (cx + 250 + dx, cy + 150), (cx - 250 + dx, cy + 150)], hx("1E2A36"))
    poly(ctx, [(cx - 250 + dx, cy - 150), (cx + 250 + dx, cy - 150), (cx + 250 + dx, cy - 110), (cx - 250 + dx, cy - 110)], hx("2B3946"))
    # slēdzene
    poly(ctx, [(cx - 36 + dx, cy - 72), (cx + 36 + dx, cy - 72), (cx + 36 + dx, cy - 20), (cx - 36 + dx, cy - 20)], WHITE)
    ctx.set_source_rgb(*WHITE); ctx.set_line_width(10); ctx.arc(cx + dx, cy - 72, 22, math.pi, 0); ctx.stroke()
    red = hx("D23B2F")
    poly(ctx, [(cx - 200 + dx, cy + 20), (cx + 200 + dx, cy + 20), (cx + 200 + dx, cy + 80), (cx - 200 + dx, cy + 80)], red if err > 0 else hx("F2F2F0"))
    poly(ctx, [(cx - 194 + dx, cy + 26), (cx + 194 + dx, cy + 26), (cx + 194 + dx, cy + 74), (cx - 194 + dx, cy + 74)], hx("F2F2F0"))
    for k in range(dots): poly(ctx, oct_(cx - 160 + k * 38 + dx, cy + 50, 10), hx("1E2A36"))
    if err > 0:   # sarkans X (bez teksta)
        ctx.set_source_rgb(*red); ctx.set_line_width(12)
        ctx.move_to(cx - 18 + dx, cy + 98); ctx.line_to(cx + 18 + dx, cy + 134); ctx.stroke()
        ctx.move_to(cx + 18 + dx, cy + 98); ctx.line_to(cx - 18 + dx, cy + 134); ctx.stroke()


def sticky(ctx, x, y, ang, s=1.0, lift=0.0):
    """Oranža līmlapiņa ar uzrakstu "PAROLE: uz līmlapiņas" (vienīgais oranžais akcents kadrā)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    ctx.set_source_rgba(0, 0, 0, 0.3); ctx.rectangle(-150 + 10, -130 + 12, 300, 260); ctx.fill()
    poly(ctx, [(-150, -130), (150, -130), (150 - 10 * lift, 130), (-150, 130)], ORG)
    poly(ctx, [(-150, -130), (150, -130), (150, -100), (-150, -100)], _shade(ORG, 0.88))   # līmes josla
    poly(ctx, [(150 - 10 * lift, 130), (100, 130), (150, 95)], _shade(ORG, 0.75))          # atliekts stūris
    ctx.select_font_face("Archivo Black"); ctx.set_font_size(56); ctx.set_source_rgb(*hx("1A1410"))
    e = ctx.text_extents("PAROLE:"); ctx.move_to(-e[4] / 2 - e[0], -20); ctx.show_text("PAROLE:")
    ctx.select_font_face("Inter", cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(42)
    for k, l in enumerate(("uz", "līmlapiņas")):
        e = ctx.text_extents(l); ctx.move_to(-e[4] / 2 - e[0], 40 + k * 50); ctx.show_text(l)
    ctx.restore()


def kol_hands(ctx, t, typing=True):
    """Kolēģa rokas pie klaviatūras zem subtitriem (krāsas no definīcijas): piedurknes slīpi no apakšējiem stūriem."""
    ky = 1540
    poly(ctx, [(250, ky), (830, ky), (870, ky + 90), (210, ky + 90)], hx("3A3E44"))                      # klaviatūra perspektīvā
    poly(ctx, [(262, ky + 8), (818, ky + 8), (850, ky + 78), (230, ky + 78)], hx("2A2D33"))
    for r in range(3):
        for c_ in range(12):
            x = 270 + c_ * 46 + r * 6; y = ky + 14 + r * 22
            poly(ctx, [(x, y), (x + 36, y), (x + 37, y + 16), (x + 1, y + 16)], hx("4A4F57"))
    ctx.set_source_rgba(0, 0, 0, 0.3); ctx.save(); ctx.translate(540, ky + 100); ctx.scale(1, 0.08); ctx.arc(0, 0, 360, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    for sg in (-1, 1):
        dy = 10 * max(0, math.sin(t * 22 + sg * 1.7)) if typing else 0
        hx0 = 540 + sg * 150; bx = 540 + sg * 520                                                       # plauksta / piedurknes sākums
        poly(ctx, [(bx - 110, H + 60), (bx + 110, H + 60), (hx0 + 55 * sg, ky + 40 - dy), (hx0 - 55 * sg, ky + 60 - dy)], KOL["top"])
        poly(ctx, [(bx + 110 * sg, H + 60), (bx + 40 * sg, H + 60), (hx0 - 10 * sg, ky + 55 - dy), (hx0 + 55 * sg, ky + 40 - dy)], KOL["top_d"])
        poly(ctx, [(hx0 - 60, ky + 10 - dy), (hx0 + 60, ky + 10 - dy), (hx0 + 66, ky + 70 - dy), (hx0 - 66, ky + 70 - dy)], KOL["skin"])   # plauksta
        poly(ctx, [(hx0 - 60, ky + 10 - dy), (hx0 + 60, ky + 10 - dy), (hx0 + 62, ky + 26 - dy), (hx0 - 62, ky + 26 - dy)], KOL["skin_l"])
        for f in range(4): poly(ctx, [(hx0 - 52 + f * 28, ky + 64 - dy), (hx0 - 32 + f * 28, ky + 64 - dy), (hx0 - 34 + f * 28, ky + 84 - dy), (hx0 - 50 + f * 28, ky + 84 - dy)], KOL["skin_d"])


def scene_parole(ctx, t, rel, info):
    """0 s: Excel uzlec paroles logs; punktiņi -> nepareizi (sarkans, logs sakratās)."""
    office_desk(ctx, t)
    sx0, sy0, sx1, sy1 = monitor(ctx, 110, 500, 970, 1130)
    excel_sheet(ctx, sx0, sy0, sx1, sy1)
    pop = lerp_e(0.6, 1.0, rel / 0.12)
    ctx.save(); ctx.translate(540, 820); ctx.scale(pop, pop); ctx.translate(-540, -820)
    err = 1.0 if rel > 0.45 else 0.0
    shake = 22 * math.sin(rel * 70) * max(0, 1 - (rel - 0.45) / 0.4) if err else 0
    pass_dialog(ctx, 540, 820, min(7, int(rel * 18)), err, shake)
    ctx.restore()
    sticky(ctx, 880, 560, 0.12, 0.42)       # līmlapiņa monitora stūrī (vēl neviens to nepamana)
    # galda virsma: koka šķiedras, krūze ar kafiju, papīru kaudze, pele
    for k in range(6):
        y = 1480 + k * 80; poly(ctx, [(-600, y), (W + 600, y + 6), (W + 600, y + 9), (-600, y + 3)], hx("644A32"))
    ctx.set_source_rgba(0, 0, 0, 0.3); ctx.save(); ctx.translate(140, 1770); ctx.scale(1, 0.25); ctx.arc(0, 0, 90, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    poly(ctx, [(80, 1610), (200, 1610), (194, 1765), (86, 1765)], WHITE); poly(ctx, [(140, 1610), (200, 1610), (194, 1765), (140, 1765)], hx("D4D8DA"))
    poly(ctx, oct_(140, 1610, 60, 0.22), hx("C9CED2")); poly(ctx, oct_(140, 1612, 50, 0.18), hx("4A2E1E"))
    ctx.set_source_rgb(*hx("D4D8DA")); ctx.set_line_width(14); ctx.arc(205, 1680, 34, -1.3, 1.3); ctx.stroke()
    for k in range(3):
        poly(ctx, [(880 - k * 4, 1690 - k * 14), (1060 - k * 4, 1680 - k * 14), (1080 - k * 4, 1800 - k * 14), (900 - k * 4, 1812 - k * 14)], hx("E8E6DF") if k % 2 else hx("F4F2EC"))
    poly(ctx, oct_(930, 1560, 34, 1.4), hx("2E3136")); poly(ctx, [(926, 1515), (934, 1515), (934, 1545), (926, 1545)], hx("4A4F57"))
    kol_hands(ctx, t, typing=rel < 0.45)


def scene_zvans(ctx, t, rel, info):
    """Kolēģis tuvplānā zvana Jānim caur savām austiņām ar mikrofonu (no definīcijas; telefons rokā nav vajadzīgs)."""
    bg_office(ctx)
    draw_char(ctx, KOL, 540, 975, 1.18, info["mouth"], info["expr"] or "angry", is_blink(t, 0.6), look=-0.2, tilt=info["idle"], turn=-0.2, bob=info["bob"])
    if rel < 0.6:   # izsaukuma viļņi pie austiņas
        for k in range(2):
            r = 30 + ((rel * 160 + k * 40) % 80); a = max(0, 1 - (r - 30) / 80)
            ctx.set_source_rgba(*WHITE, 0.8 * a); ctx.set_line_width(8); ctx.arc(820, 760, r, -0.9, 0.9); ctx.stroke()


def scene_lapina(ctx, t, rel, info):
    """Tuvplāns: līmlapiņa uz monitora malas, kamera lēnām pietuvojas."""
    z = lerp_e(1.0, 1.12, rel / info["dur"])
    ctx.translate(540, 860); ctx.scale(z, z); ctx.translate(-540, -860)
    office_desk(ctx, t, desk_y=1500)
    poly(ctx, [(-200, 420), (1000, 420), (1000, 1340), (-200, 1340)], hx("1A1C1F"))          # monitora mala tuvplānā
    poly(ctx, [(-200, 442), (978, 442), (978, 1318), (-200, 1318)], hx("F2F2F0"))
    poly(ctx, [(-200, 442), (978, 442), (978, 500), (-200, 500)], hx("4F7A5C"))
    for r in range(15):
        y = 540 + r * 52; poly(ctx, [(-200, y), (978, y), (978, y + 2), (-200, y + 2)], hx("D2D6D8"))
    pass_dialog(ctx, 300, 900, 7, 1.0)
    ctx.set_source_rgba(0, 0, 0, 0.35); ctx.rectangle(-200, 442, 1178, 876); ctx.fill()       # ekrāns aptumšots aiz lapiņas
    sticky(ctx, 700, 830, 0.08, 1.25, lift=0.5 + 0.5 * math.sin(t * 3))


def wood_no_lantern(ctx):
    """Ervīna koka līstes bez oranžās laternas (sistēmas kadrā vienīgais oranžais akcents ir tuvākā termiņa čips)."""
    poly(ctx, [(-600, -600), (W + 600, -600), (W + 600, H + 600), (-600, H + 600)], hx("3B2B1F"))
    for x in range(-20 - 76 * 8, W + 600, 76):
        poly(ctx, [(x, -600), (x + 46, -600), (x + 46, H + 600), (x, H + 600)], hx("7C5B3F"))
        poly(ctx, [(x + 34, -600), (x + 46, -600), (x + 46, H + 600), (x + 34, H + 600)], hx("94704E"))
    ctx.set_source_rgba(1, 0.95, 0.85, 0.06); ctx.rectangle(-600, -600, W + 1200, 900); ctx.fill()   # griestu gaisma augšā


def scene_sistema(ctx, t, rel, info):
    J1.bg_wood = wood_no_lantern
    J1.scene_sistema(ctx, t, rel, info)


SHOTS = [
    ("parole", "KOLEGIS", "Atkal nepareizi!", 1.5, ""),
    ("zvans", "KOLEGIS", "Jāni, kāda parole?", 1.6, "angry"),
    ("janis", "JANIS", "Parole ir uz līmlapiņas.", 2.0, "", {"phone": True, "talk": True, "mood": "smug", "zoom_from": 1.0, "zoom": 1.0}),
    ("lapina", "KOLEGIS", "Parole… uz līmlapiņas.", 2.0, ""),
    ("sistema", "ERVINS", "Sistēmā to redz visa komanda.", 3.0, ""),
    ("end", None, "", 2.3, ""),
]


def sfx_error(add, s, dur, rng):
    for kt in (0.0, 0.45):   # "dun" kļūdas skaņa (0 s - logs uzlec; 0,45 s - nepareizi)
        x = np.arange(int(0.22 * 44100)) / 44100
        add(s + kt, 0.35 * (np.sin(2 * np.pi * 330 * x) + 0.6 * np.sin(2 * np.pi * 247 * x)) * np.exp(-x * 9))
    for k in range(7):        # taustiņi rakstot
        x = np.arange(int(0.03 * 44100)) / 44100
        add(s + 0.05 + k * 0.055, 0.12 * rng.standard_normal(len(x)) * np.exp(-x * 120))


def sfx_dial(add, s, dur, rng):
    x = np.arange(int(0.9 * 44100)) / 44100
    add(s + 0.1, 0.1 * (np.sin(2 * np.pi * 425 * x)) * (x < 0.6))   # izsaukuma signāls


def sfx_paper(add, s, dur, rng):
    L = int(0.35 * 44100); x = np.arange(L) / 44100
    add(s + 0.05, 0.18 * np.convolve(rng.standard_normal(L), np.ones(6) / 6, mode="same") * np.sin(np.pi * x / x[-1]))


if __name__ == "__main__":
    vf = {}
    vdir = os.environ.get("BALSIS")
    if vdir:
        for k in range(len(SHOTS)):
            for ext in ("mp3", "wav"):
                p = os.path.join(vdir, f"vo_{k}.{ext}")
                if os.path.exists(p): vf[k] = p
    render(SHOTS, pov=["POV: Excel ir", "Jāņa datorā"], out=sys.argv[1],
           scenes={"parole": scene_parole, "zvans": scene_zvans, "janis": J1.scene_janis,
                   "lapina": scene_lapina, "sistema": scene_sistema},
           sfx={"parole": sfx_error, "zvans": sfx_dial, "janis": J1.sfx_waves, "lapina": sfx_paper, "sistema": J1.sfx_whoosh},
           accent_words=("Jāni,",), voice_files=vf,
           end_head=[("KUR PIE JUMS", WHITE), ("GLABĀJAS", WHITE), ("JĀŅA PAROLE?", ORG)], end_body=[])
