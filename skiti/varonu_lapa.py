"""Varoņu pārbaudes lapa: katrs varonis 5 galvas pagriezienos un izteiksmēs, pikseļots kā video.
Lietošana: python3 skiti/varonu_lapa.py <izvade.png>  (izveido arī <izvade>_pilns.png - pilns augums 3 pozās)
Pārbaudi: matu līnija uz galvas (nav spraugu, nekas neizlec ārā), ausis, austiņas uz kapsulām,
uzacis nav zem ķiveres, sejas daļas galvas robežās."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dzinejs as D, cairocffi as cairo
out = sys.argv[1]
chars = [(n, ch, bg) for n, (ch, bg, _) in D.CHARACTERS.items()]   # visi reģistrētie varoņi
turns = [-0.7, -0.35, 0.0, 0.35, 0.7]; exprs = ["neutral", "angry", "worried", "smug", "shock"]
CW, CH = 540, 620
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW * 5, CH * len(chars)); c = cairo.Context(surf)
for r, (n, ch, bg) in enumerate(chars):
    for k, tu in enumerate(turns):
        cell = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1080, 1240); cc = cairo.Context(cell)
        cc.translate(0, -360); bg(cc)
        D.draw_char(cc, ch, 540, 975, 1.18, mouth=0.6 if k == 1 else 0, expr=exprs[k], look=tu, turn=tu,
                    blink=(k == 4 and r % 2 == 0), tilt=0.03 if k == 3 else 0)
        small = cairo.ImageSurface(cairo.FORMAT_ARGB32, 270, 310); sc = cairo.Context(small); sc.scale(.25, .25); sc.set_source_surface(cell); sc.paint()
        c.save(); c.translate(k * CW, r * CH); c.scale(2, 2); c.set_source_surface(small); c.get_source().set_filter(cairo.FILTER_NEAREST); c.paint(); c.restore()
        c.set_source_rgb(1, 1, 0); c.select_font_face("Inter"); c.set_font_size(22); c.move_to(k * CW + 8, r * CH + 26); c.show_text(f"{n} turn={tu} {exprs[k]}")
surf.write_to_png(out)
print("ok", out)

# --- pilna auguma pārbaude (2026-12-30): visi varoņi 3 pozās, pikseļoti kā video -> <izvade>_pilns.png ---
poses = ["down", "phone", "cross"]
out2 = out[:-4] + "_pilns.png" if out.endswith(".png") else out + "_pilns.png"
FW, FH = 540, 960
surf2 = cairo.ImageSurface(cairo.FORMAT_ARGB32, FW * len(chars), FH * len(poses)); c2 = cairo.Context(surf2)
for i, (n, ch, bg) in enumerate(chars):
    for r, pose in enumerate(poses):
        cell = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1080, 1920); cc = cairo.Context(cell); bg(cc)
        D.draw_full(cc, ch, 540, 1840, 0.5, expr=exprs[(i + r) % 5], turn=[0, 0.3, -0.3][(i + r) % 3], arms=pose)
        small = cairo.ImageSurface(cairo.FORMAT_ARGB32, 270, 480); sc = cairo.Context(small); sc.scale(.25, .25); sc.set_source_surface(cell); sc.paint()
        c2.save(); c2.translate(i * FW, r * FH); c2.scale(2, 2); c2.set_source_surface(small); c2.get_source().set_filter(cairo.FILTER_NEAREST); c2.paint(); c2.restore()
        c2.set_source_rgb(1, 1, 0); c2.select_font_face("Inter"); c2.set_font_size(22); c2.move_to(i * FW + 8, r * FH + 26); c2.show_text(f"{n} {pose}")
surf2.write_to_png(out2)
print("ok", out2)
