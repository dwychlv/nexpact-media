# Stāsts J1 "Jānis atvaļinājumā" - 3D stila versija (Ervīna atsauce 2026-12-30).
# Vizuāli: trīs gatavi 3D kadri (skiti/kadri/2026-12-30-janis-3d/k1-k3.png). JAUNUS attēlus NEĢENERĒ;
# kustība, paziņojumi, zvans, sistēmas panelis un teksti tiek zīmēti šeit. ElevenLabs - TIKAI balsis.
# Lietošana: BALSIS=skiti/balsis/2026-12-30-janis-atvalinajuma python3 skiti/stasti/2026-12-30-janis-3d.py reels/x.mp4
import sys, os, math, subprocess, wave, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np, cairocffi as cairo
from PIL import Image, ImageFilter
from dzinejs import outlined, wrap, end_card, hx, WHITE, ORG, _load_audio, lerp_e

W, H, FPS = 1080, 1920, 30
ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
KD = os.path.join(ROOT, "skiti", "kadri", "2026-12-30-janis-3d")

def to_surface(im):
    im = im.convert("RGBA"); a = np.array(im)
    bgra = a[:, :, [2, 1, 0, 3]].copy()
    return cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, im.width, im.height, im.width * 4)

IMG = {k: to_surface(Image.open(os.path.join(KD, f"k{k}.png"))) for k in (1, 2, 3)}
BLUR = to_surface(Image.open(os.path.join(KD, "k1.png")).filter(ImageFilter.GaussianBlur(14)))

# ---------- kadri (sākums s, ilgums d) ----------
SHOTS = [
    dict(name="k1_zvans", img=1, d=2.4, voice=0, z=(1.02, 1.08), c=(0.5, 0.55)),
    dict(name="k2_zinas", img=2, d=2.5, voice=1, z=(1.04, 1.12), c=(0.5, 0.5)),
    dict(name="k3_inspektors", img=3, d=2.75, voice=2, z=(1.06, 1.16), c=(0.48, 0.42)),
    dict(name="sistema", img=None, d=3.0, voice=4),
    dict(name="k1_klusums", img=1, d=2.95, voice=5, voice_at=0.6, z=(1.05, 1.55), c=(0.33, 0.43)),
    dict(name="end", img=None, d=1.6),
]
t0 = 0.0
for sh in SHOTS: sh["s"] = t0; t0 += sh["d"]
DUR = t0

# ---------- zīmēšanas palīgi ----------
def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path(); ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()

def font(ctx, size, bold=False):
    ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); ctx.set_font_size(size)

def icon(ctx, kind, cx, cy, r):
    cols = {"chat": "2FBF71", "mail": "3B82F6", "excel": "1F8B4C", "call": "34C759", "client": "F59E0B"}
    ctx.set_source_rgb(*hx(cols[kind])); rrect(ctx, cx - r, cy - r, 2 * r, 2 * r, r * 0.32); ctx.fill()
    ctx.set_source_rgb(1, 1, 1)
    if kind in ("chat", "client"):
        rrect(ctx, cx - r * 0.55, cy - r * 0.45, r * 1.1, r * 0.75, r * 0.25); ctx.fill()
        ctx.move_to(cx - r * 0.25, cy + r * 0.25); ctx.line_to(cx - r * 0.45, cy + r * 0.55); ctx.line_to(cx + r * 0.05, cy + r * 0.28); ctx.fill()
    elif kind == "mail":
        ctx.rectangle(cx - r * 0.55, cy - r * 0.38, r * 1.1, r * 0.76); ctx.fill()
        ctx.set_source_rgb(*hx("3B82F6")); ctx.set_line_width(r * 0.1)
        ctx.move_to(cx - r * 0.55, cy - r * 0.38); ctx.line_to(cx, cy + r * 0.05); ctx.line_to(cx + r * 0.55, cy - r * 0.38); ctx.stroke()
    elif kind == "excel":
        for i in range(3):
            for j in range(3): ctx.rectangle(cx - r * 0.5 + i * r * 0.36, cy - r * 0.5 + j * r * 0.36, r * 0.3, r * 0.3)
        ctx.fill()
    elif kind == "call":
        ctx.set_line_width(r * 0.22); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.arc(cx - r * 0.05, cy + r * 0.05, r * 0.45, math.pi * 0.6, math.pi * 1.4); ctx.stroke()

def card(ctx, x, y, w, title, text, kind, a=1.0, dy=0.0):
    """Paziņojuma kartīte (vispārīga, bez īstu aplikāciju logo). Šaura, labajā pusē - neaizsedz seju."""
    h = 108; y += dy
    ctx.save(); ctx.push_group()
    ctx.set_source_rgba(0, 0, 0, 0.18); rrect(ctx, x + 4, y + 7, w, h, 26); ctx.fill()
    ctx.set_source_rgba(0.97, 0.98, 0.99, 0.95); rrect(ctx, x, y, w, h, 26); ctx.fill()
    icon(ctx, kind, x + 52, y + h / 2, 28)
    font(ctx, 33, True); ctx.set_source_rgb(*hx("111418")); ctx.move_to(x + 96, y + 46); ctx.show_text(title)
    font(ctx, 29); ctx.set_source_rgb(*hx("3A4048")); ctx.move_to(x + 96, y + 84); ctx.show_text(text)
    font(ctx, 22); ctx.set_source_rgb(*hx("8A9098")); e = ctx.text_extents("tagad"); ctx.move_to(x + w - 20 - e[4], y + 40); ctx.show_text("tagad")
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def pop(rel, at, dur=0.22):
    k = min(1, max(0, (rel - at) / dur)); return k * k * (3 - 2 * k)

def buzz_lines(ctx, cx, cy, rel, r=70):
    if int(rel * 14) % 2: return
    ctx.set_source_rgba(1, 1, 1, 0.95); ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for sg in (-1, 1):
        for k in range(2):
            ctx.move_to(cx + sg * (r + k * 26), cy - 34); ctx.line_to(cx + sg * (r + 14 + k * 26), cy - 4); ctx.line_to(cx + sg * (r + k * 26), cy + 26); ctx.stroke()

def draw_img(ctx, key, rel, sh):
    """Kadrs ar lēnu pietuvinājumu (Ken Burns) + roku kameras šūpošanos."""
    img = IMG[key]; iw, ih = img.get_width(), img.get_height()
    p = min(1, rel / sh["d"]); p = p * p * (3 - 2 * p)
    z = sh["z"][0] + (sh["z"][1] - sh["z"][0]) * p
    cx, cy = sh["c"]
    S = max(W / iw, H / ih) * z
    px = min(max(cx * iw, W / (2 * S) + 3), iw - W / (2 * S) - 3)      # fokuss, bet kadra malas nekad neiziet ārā
    py = min(max(cy * ih, H / (2 * S) + 3), ih - H / (2 * S) - 3)
    ctx.save()
    ctx.translate(W / 2 + 3 * math.sin(rel * 1.7), H / 2 + 3 * math.sin(rel * 2.3 + 1))
    ctx.scale(S, S); ctx.translate(-px, -py)
    ctx.set_source_surface(img, 0, 0); ctx.get_source().set_filter(cairo.FILTER_BEST); ctx.paint()
    ctx.restore()

def scene(ctx, i, rel):
    sh = SHOTS[i]; n = sh["name"]
    shake = 0
    if n in ("k1_zvans", "k2_zinas", "k3_inspektors"):
        shake = 7 * math.sin(rel * 75) * max(0, 1 - rel / 0.35)        # dūciens kadra sākumā (0. sekundē jau notiek)
    ctx.save(); ctx.translate(shake, 0)
    if sh["img"]: draw_img(ctx, sh["img"], rel, sh)
    ctx.restore()
    if n == "k1_zvans":
        buzz_lines(ctx, 575, 905, rel, 60)
        card(ctx, 515, 500, 520, "Kolēģis", "Jāni, kad termiņš?", "chat", pop(rel, 0.05), 30 * (1 - pop(rel, 0.05)))
        card(ctx, 515, 622, 520, "Kolēģis", "Kur ir Excel fails?", "chat", pop(rel, 1.1), 30 * (1 - pop(rel, 1.1)))
    elif n == "k2_zinas":
        items = [("Kolēģis", "Jāni, kāda parole?", "chat"), ("Klients", "Kad atbrauksiet?", "client"),
                 ("E-pasts", "Re: Re: termiņš", "mail"), ("Excel", "Fails ir bloķēts", "excel")]
        for k, (ti, tx, kd) in enumerate(items):
            at = 0.05 + k * 0.38
            card(ctx, 560, 490 + k * 122, 480, ti, tx, kd, pop(rel, at), 30 * (1 - pop(rel, at)))
        q = pop(rel, 1.6, 0.3)
        if q > 0:   # skaitītājs
            n47 = int(5 + 42 * min(1, (rel - 1.6) / 0.7)) if rel > 1.6 else 5
            ctx.set_source_rgb(*hx("E5342A")); ctx.arc(1010, 492, 46 * q, 0, 2 * math.pi); ctx.fill()
            font(ctx, 46, True); ctx.set_source_rgb(1, 1, 1); s = f"+{n47}"; e = ctx.text_extents(s)
            ctx.move_to(1010 - e[4] / 2 - e[0], 492 + e[3] / 2); ctx.show_text(s)
        buzz_lines(ctx, 630, 1060, rel, 85)
    elif n == "k3_inspektors":
        a = pop(rel, 0.05)
        ctx.save(); ctx.push_group()
        ctx.set_source_rgba(0.08, 0.09, 0.1, 0.88); rrect(ctx, 70, 500 + 30 * (1 - a), 940, 210, 40); ctx.fill()
        icon(ctx, "call", 160, 605 + 30 * (1 - a), 52)
        font(ctx, 30); ctx.set_source_rgb(*hx("B8C0C8")); ctx.move_to(240, 572 + 30 * (1 - a)); ctx.show_text("ienākošs zvans")
        font(ctx, 54, True); ctx.set_source_rgb(1, 1, 1); ctx.move_to(240, 640 + 30 * (1 - a)); ctx.show_text("Inspektors")
        for k, col in enumerate(("E5342A", "34C759")):
            ctx.set_source_rgb(*hx(col)); ctx.arc(830 + k * 110, 605 + 30 * (1 - a), 40, 0, 2 * math.pi); ctx.fill()
        ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()
        for k in range(3):   # zvana viļņi pie telefona
            r = 40 + ((rel * 220 + k * 60) % 180); al = max(0, 1 - (r - 40) / 180)
            ctx.set_source_rgba(1, 1, 1, 0.8 * al); ctx.set_line_width(8); ctx.arc(845, 880, r, -1.0, 1.0); ctx.stroke()
        # sviedru lāse
        dy = (rel * 60) % 50
        ctx.set_source_rgba(*hx("BFE6FF")[:3], 0.9); ctx.move_to(470, 790 + dy); ctx.curve_to(490, 830 + dy, 480, 850 + dy, 470, 850 + dy)
        ctx.curve_to(460, 850 + dy, 450, 830 + dy, 470, 790 + dy); ctx.fill()
    elif n == "sistema":
        ctx.set_source_surface(BLUR, 0, 0)
        ctx.save(); sc = max(W / BLUR.get_width(), H / BLUR.get_height()); ctx.scale(sc, sc); ctx.set_source_surface(BLUR, 0, 0); ctx.paint(); ctx.restore()
        ctx.set_source_rgba(0, 0, 0, 0.35); ctx.paint()
        a = pop(rel, 0.0, 0.3); y0 = 520 + 60 * (1 - a)
        ctx.save(); ctx.push_group()
        ctx.set_source_rgba(0, 0, 0, 0.3); rrect(ctx, 86, y0 + 14, 908, 760, 36); ctx.fill()
        ctx.set_source_rgb(*hx("F2F3F4")); rrect(ctx, 80, y0, 920, 760, 36); ctx.fill()
        ctx.set_source_rgb(*hx("1E2A36")); rrect(ctx, 80, y0, 920, 120, 36); ctx.fill(); ctx.rectangle(80, y0 + 80, 920, 40); ctx.fill()
        ctx.select_font_face("Archivo Black"); ctx.set_font_size(58); ctx.set_source_rgb(*WHITE); e = ctx.text_extents("TERMIŅI")
        ctx.move_to(540 - e[4] / 2 - e[0], y0 + 82); ctx.show_text("TERMIŅI")
        rows = int(min(5, 1 + max(0, rel - 0.25) * 8))
        for k in range(rows):
            yy = y0 + 160 + k * 112
            ctx.set_source_rgb(1, 1, 1); rrect(ctx, 120, yy, 840, 90, 18); ctx.fill()
            ctx.set_source_rgb(*hx("9AA2A6")); rrect(ctx, 150, yy + 30, 380 - (k % 3) * 60, 26, 8); ctx.fill()
            col = ORG if k == 0 else (hx("4ADE80") if k % 2 else hx("C8CCCE"))   # vienīgais oranžais akcents kadrā
            ctx.set_source_rgb(*col); rrect(ctx, 760, yy + 24, 170, 42, 21); ctx.fill()
        ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()
    elif n == "k1_klusums":
        pass   # klusums: tas pats kadrs, telefons vairs nedūc, kamera lēnām pietuvojas sejai

SUBS = {0: "Jāni, kad termiņš?", 1: "Jāni, kāda parole?", 2: "Jāni, esmu pie durvīm!", 3: "Viss ir sistēmā, Jāni.", 4: "…Kāpēc neviens nezvana?"}
ACCENT = ("nezvana",)
POV = ["POV: termiņus zina", "tikai Jānis"]

def _spectral(noise, SR, shape):
    """Gluds spektra filtrs (FFT) - bez metāliskās skaņas, ko dod slīdošais vidējais."""
    F = np.fft.rfft(noise); f = np.fft.rfftfreq(len(noise), 1 / SR); f[0] = 1.0
    return np.fft.irfft(F * shape(f), n=len(noise))

def vilni(N, SR, rng):
    """Viļņu skaņa: rozā troksnis ar mīkstu zemfrekvenču filtru + neregulāri viļņi (dažāds stiprums un garums) + putu šņāciens."""
    t = np.arange(N) / SR
    body = _spectral(rng.standard_normal(N), SR, lambda f: (1 / np.sqrt(f)) * np.exp(-(f / 900.0) ** 2) * (1 - np.exp(-(f / 70.0) ** 2)))
    foam = _spectral(rng.standard_normal(N), SR, lambda f: np.exp(-((f - 4200.0) / 2600.0) ** 2))
    env = np.full(N, 0.32); fenv = np.zeros(N)
    tt = rng.uniform(-1.0, 0.5)
    while tt < t[-1]:
        rise, fall, amp = rng.uniform(1.1, 2.0), rng.uniform(1.8, 3.2), rng.uniform(0.55, 1.0)
        x = t - tt
        sw = np.where(x < 0, 0, np.where(x < rise, (x / rise) ** 2, np.exp(-(x - rise) / fall * 2.2)))
        env += amp * sw
        xc = x - rise * 0.9                       # putas viļņa galotnē
        fenv += amp * np.where(xc < 0, 0, np.exp(-xc * 1.6)) * (xc < 2.5)
        tt += rng.uniform(2.6, 4.6)
    body /= np.abs(body).max(); foam /= np.abs(foam).max()
    out = body * env * 0.55 + foam * fenv * 0.22
    return 0.11 * out / np.abs(out).max()

def main(out):
    vdir = os.environ.get("BALSIS")
    if not vdir: raise SystemExit("Vajag BALSIS=... (ElevenLabs balsis); robotbalsis netiek lietotas.")
    SR = 44100; n = int(DUR * SR) + SR; audio = np.zeros(n); rng = np.random.default_rng(3)
    def add(sec, sig):
        k = int(sec * SR); m = min(len(sig), n - k)
        if m > 0: audio[k:k + m] += sig[:m]
    voice_t = {}
    for i, sh in enumerate(SHOTS):
        if "voice" in sh:
            clip = _load_audio(os.path.join(vdir, f"vo_{sh['voice']}.mp3"))
            at = sh["s"] + sh.get("voice_at", 0.25); add(at, 0.85 * clip / np.abs(clip).max()); voice_t[i] = (at, at + len(clip) / SR)
    surf_bg = vilni(int(DUR * SR) + SR, SR, rng)   # dabisks viļņu fons (bez periodiskuma un ķemmes filtra)
    for sh in SHOTS:
        if sh["img"]:
            a, b = int(sh["s"] * SR), int((sh["s"] + sh["d"]) * SR)
            fade = np.ones(b - a); f = int(0.08 * SR); fade[:f] = np.linspace(0, 1, f); fade[-f:] = np.linspace(1, 0, f)
            audio[a:b] += surf_bg[a:b] * fade
    def ping(t):
        xx = np.arange(int(0.16 * SR)) / SR; add(t, 0.22 * np.sin(2 * np.pi * 1568 * xx) * np.exp(-xx * 22) + 0.12 * np.sin(2 * np.pi * 2093 * xx) * np.exp(-xx * 30))
    def buzz(t, d=0.35):
        xx = np.arange(int(d * SR)) / SR; add(t, 0.2 * np.sign(np.sin(2 * np.pi * 165 * xx)) * (np.sin(2 * np.pi * 22 * xx) > 0) * np.exp(-xx * 3))
    s0, s1, s2, s3, s4, s5 = [sh["s"] for sh in SHOTS]
    buzz(s0); ping(s0 + 0.05); ping(s0 + 1.1)
    buzz(s1)
    for k in range(4): ping(s1 + 0.05 + k * 0.38)
    for k in range(6): ping(s1 + 1.6 + k * 0.1)
    for k in range(3):   # zvana signāls
        xx = np.arange(int(0.45 * SR)) / SR; add(s2 + k * 0.85, 0.14 * (np.sin(2 * np.pi * 1318 * xx) + np.sin(2 * np.pi * 1568 * xx)) * (np.sin(2 * np.pi * 14 * xx) > 0))
    L = int(0.45 * SR); xx = np.arange(L) / SR; add(s3, 0.3 * np.convolve(rng.standard_normal(L), np.ones(20) / 20, mode="same") * np.sin(np.pi * xx / xx[-1]))
    xx = np.arange(int(0.6 * SR)) / SR; add(s5, 0.35 * np.sin(2 * np.pi * 988 * xx) * np.exp(-xx * 7))
    audio = audio[:int(DUR * SR)]; fo = int(0.4 * SR); audio[-fo:] *= np.linspace(1, 0, fo)
    audio = audio / max(1.0, np.abs(audio).max() / 0.95)
    tmp = tempfile.mkdtemp(); wavp = os.path.join(tmp, "a.wav")
    with wave.open(wavp, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((audio * 32767).astype(np.int16).tobytes())
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wavp, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
                          "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    sub_i = 0
    for fi in range(int(round(DUR * FPS))):
        t = fi / FPS
        i = max(k for k, sh in enumerate(SHOTS) if sh["s"] <= t + 1e-9); sh = SHOTS[i]; rel = t - sh["s"]
        ctx.set_source_rgb(0, 0, 0); ctx.paint()
        if sh["name"] == "end":
            end_card(ctx, [("KURŠ JŪSU", WHITE), ("UZŅĒMUMĀ", WHITE), ("IR JĀNIS?", ORG)], [])
        else:
            scene(ctx, i, rel)
            for k, l in enumerate(POV): outlined(ctx, l, 540, 345 + k * 96, 80)
            si = [k for k, s in enumerate(SHOTS) if "voice" in s].index(i) if "voice" in sh else None
            if si is not None and i in voice_t and t >= voice_t[i][0] - 0.1:
                for k, l in enumerate(wrap(ctx, SUBS[si], 80, 860)): outlined(ctx, l, 540, 1500 + k * 96, 80, ACCENT)
        surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait()
    print("garums", round(DUR, 2), "s; kadri sākas:", [round(sh["s"], 2) for sh in SHOTS])

if __name__ == "__main__":
    main(sys.argv[1])
