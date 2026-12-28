"""Varoņu pārbaudes lapa: katrs varonis 5 galvas pagriezienos un izteiksmēs, pikseļots kā video.
Lietošana: python3 skiti/varonu_lapa.py <izvade.png>
Pārbaudi: matu līnija uz galvas (nav spraugu, nekas neizlec ārā), ausis, austiņas uz kapsulām,
uzacis nav zem ķiveres, sejas daļas galvas robežās."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dzinejs as D, cairocffi as cairo
out = sys.argv[1]
chars = [("ERV", D.ERV, D.bg_wood), ("KOL", D.KOL, D.bg_office), ("INS", D.INS, D.bg_door), ("JAN", D.JAN, D.bg_wood)]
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
