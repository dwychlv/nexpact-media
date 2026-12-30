"""NexPact 3D low-poly ainas (Blender bpy, Workbench renderētājs - ātrs, bez videokartes).
Varoņi būvēti no plakaniem daudzstūriem; tās pašas krāsas kā 2D reģistrā (skiti/VARONI.md).
Lietošana no cita skripta:  import aina; A = aina.Aina(); A.pludmale(); J = A.varonis("JANIS"); ...
"""
import bpy, math, os
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")

def _lin(c): return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hx(s, a=1.0):
    """sRGB hex -> lineāra krāsa (Blender materiāliem), lai krāsas renderī sakrīt ar 2D reģistru."""
    s = s.lstrip("#"); return tuple(_lin(int(s[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (a,)

# Varoņu 3D krāsas (no 2D reģistra definīcijām dzinejs.py)
VARONI = {
    "JANIS": dict(skin="F0C6A0", hair="D9B45A", hair_d="B08E3E", shirt_tex="krekls.png", shirt="2E70CE", pants="D8C7A0",
                  glasses=True, hair_style="swept", jaw=1.15, shoes=None),
    "ERVINS": dict(skin="E9B89A", hair="6B4529", hair_d="45291A", shirt_tex=None, shirt="1B1B1D", pants="2B3442",
                   glasses=False, hair_style="up", jaw=1.0, shoes="1A1A1C", eyes="6F93AE"),
}

class Aina:
    def __init__(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.sc = bpy.context.scene
        self.mats = {}
        sc = self.sc
        sc.render.engine = "BLENDER_WORKBENCH"
        sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
        sc.render.resolution_percentage = 100
        sc.display.render_aa = "8"
        sh = sc.display.shading
        sh.light = "STUDIO"; sh.color_type = "TEXTURE"
        sh.show_shadows = True; sh.shadow_intensity = 0.45
        sh.show_cavity = True; sh.cavity_type = "WORLD"; sh.cavity_ridge_factor = 0.6; sh.cavity_valley_factor = 0.8
        sh.show_specular_highlight = True
        sc.display.light_direction = (0.45, -0.35, 0.82)
        sc.display.shadow_shift = 0.05
        if sc.world is None: sc.world = bpy.data.worlds.new("W")
        sc.world.color = hx("7EC4EE")[:3]
        sc.render.image_settings.file_format = "PNG"
        sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0.35

    def cycles(self, samples=12, scale=50):
        """Cycles ar sauli un debesu gaismu (slīpētas šķautnes + pareizas krāsas). scale = izšķirtspējas %."""
        sc = self.sc; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
        sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2
        sc.render.resolution_percentage = scale
        w = sc.world; w.use_nodes = True
        bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = hx("4FA8F0"); bg.inputs["Strength"].default_value = 1.0
        sun = bpy.data.lights.new("saule", "SUN"); sun.energy = 4.2; sun.angle = math.radians(4); sun.color = (1.0, 0.96, 0.88)
        so = bpy.data.objects.new("saule", sun); bpy.context.collection.objects.link(so)
        so.rotation_euler = (math.radians(42), math.radians(-18), math.radians(-35))
        sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = -0.2

    # ---------- palīgi ----------
    def mat(self, name, col, tex=None):
        key = (name, col, tex)
        if key in self.mats: return self.mats[key]
        m = bpy.data.materials.new(name); m.diffuse_color = hx(col) if isinstance(col, str) else col
        m.use_nodes = True
        bsdf = m.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = m.diffuse_color; bsdf.inputs["Roughness"].default_value = 0.85
        if tex:
            nt = m.node_tree; img = bpy.data.images.load(os.path.join(TEX, tex), check_existing=True)
            tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = img; tn.interpolation = "Closest"
            nt.links.new(tn.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
            nt.nodes.active = tn
        self.mats[key] = m; return m

    def _fin(self, ob, mat, parent=None, bevel=0.0, organic=0.0):
        if mat: ob.data.materials.append(mat)
        if organic:   # slīpēts low-poly: noapaļo (subsurf) un sadala slīpos trīsstūros (decimate)
            md = ob.modifiers.new("s", "SUBSURF"); md.levels = md.render_levels = 2
            md = ob.modifiers.new("d", "DECIMATE"); md.ratio = organic; md.use_collapse_triangulate = True
            bevel = 0.0
        if bevel:
            md = ob.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 1; md.limit_method = "NONE"
        if parent: ob.parent = parent
        return ob

    def box(self, loc, size, mat, parent=None, rot=(0, 0, 0), bevel=0.0, organic=0.0):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); ob = bpy.context.object
        ob.scale = size; return self._fin(ob, mat, parent, bevel, organic)

    def cyl(self, loc, r, h, mat, parent=None, rot=(0, 0, 0), verts=7, r2=None, organic=0.0):
        if r2 is None:
            bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
        else:
            bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h, location=loc, rotation=rot)
        return self._fin(bpy.context.object, mat, parent, organic=organic)

    def ico(self, loc, r, mat, parent=None, scale=(1, 1, 1), sub=1):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc); ob = bpy.context.object
        ob.scale = scale; return self._fin(ob, mat, parent)

    def empty(self, name, loc, parent=None):
        ob = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(ob)
        ob.location = loc; ob.parent = parent; return ob

    def camera(self, loc, target, lens=32):
        cam = self.sc.camera
        if cam is None:
            cd = bpy.data.cameras.new("C"); cam = bpy.data.objects.new("C", cd); bpy.context.collection.objects.link(cam); self.sc.camera = cam
            cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24
        cam.location = loc; cam.data.lens = lens
        d = Vector(target) - Vector(loc); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

    def render(self, path):
        self.sc.render.filepath = path; bpy.ops.render.render(write_still=True)

    # ---------- pludmale ----------
    def pludmale(self):
        sand = self.mat("smiltis", "EAD7B0"); sea = self.mat("jura", "1FB6C9"); sea_d = self.mat("jura_d", "1590B5")
        self.box((0, -22, -0.05), (80, 60, 0.1), sand)                                   # smiltis līdz y=8
        self.box((0, 33, -0.03), (160, 50, 0.04), sea)                                   # jūra no y=8
        self.box((0, 60, -0.01), (160, 10, 0.04), sea_d)
        foam = self.mat("putas", "F4F8F6")
        for k in range(7): self.box((-21 + k * 7, 8.1 + (k % 2) * 0.25, -0.005), (6.0, 0.35, 0.02), foam, rot=(0, 0, 0.03 * k))
        # tālā sala/kalni
        rock = self.mat("kalns", "4E8F5A"); rock_d = self.mat("kalns_d", "3C7048"); stone = self.mat("akmens", "8E8A84")
        self.cyl((14, 48, 3), 9, 6, rock, verts=6, r2=1.5); self.cyl((22, 52, 4.5), 7, 9, rock_d, verts=5, r2=0.4)
        for (x, y, r) in [(5, 14, 0.9), (7, 15, 0.6), (3.5, 15.5, 0.5)]: self.ico((x, y, 0.2), r, stone, scale=(1.3, 1, 0.7))
        # mākoņi
        cl = self.mat("makonis", "FFFFFF")
        for (x, z) in [(-12, 16), (10, 19), (24, 15)]:
            for k in range(3): self.ico((x + k * 1.6, 70, z + (k % 2) * 0.6), 1.4, cl, scale=(1.4, 0.6, 0.7))
        # palmas
        trunk = self.mat("stumbrs", "8A6844"); leaf = self.mat("lapa", "3E9B4C"); leaf_d = self.mat("lapa_d", "2F7D3C")
        for (x, y, h, tilt) in [(-4.5, 6.0, 5.2, 0.16), (-7.0, 7.5, 6.0, -0.1), (7.5, 7.0, 5.5, -0.2)]:
            top = Vector((x + h * math.sin(tilt), y, h))
            for k in range(6):
                f = k / 6; self.cyl((x + h * math.sin(tilt) * (f + 1 / 12), y, h * (f + 1 / 12)), 0.16 - 0.015 * k, h / 6 + 0.05, trunk, rot=(0, tilt, 0), verts=6)
            for k in range(7):
                a = k * 2 * math.pi / 7
                self.box((top.x + 1.1 * math.cos(a), top.y + 1.1 * math.sin(a), top.z - 0.35), (1.9, 0.45, 0.04),
                         leaf if k % 2 else leaf_d, rot=(0, 0.45, a))

    def lauvas_krēsls(self, loc=(0, 0, 0), rot_z=0.0, back_angle=50):
        """Svītrots sauļošanās krēsls: koka rāmis, svītrots matracis, atzveltne (back_angle grādi no horizontāles)."""
        g = self.empty("kresls", loc); g.rotation_euler = (0, 0, rot_z)
        wood = self.mat("koks", "A0703F", "koks.png"); cush = self.mat("audums", "FFFFFF", "svitras.png")
        for x in (-0.33, 0.33):
            self.box((x, -0.1, 0.22), (0.06, 2.0, 0.06), wood, g)
            for y in (-1.0, 0.75): self.box((x, y, 0.1), (0.06, 0.06, 0.22), wood, g)
        self.box((0, -0.45, 0.31), (0.66, 1.2, 0.1), cush, g, bevel=0.02)                          # sēdeklis + kājas
        a = math.radians(back_angle)
        bk = self.box((0, 0.15 + 0.4 * math.cos(a), 0.31 + 0.4 * math.sin(a)), (0.66, 0.85, 0.1), cush, g, rot=(a, 0, 0), bevel=0.02)
        return g

    def galdins(self, loc):
        wood = self.mat("koks", "A0703F", "koks.png"); glass = self.mat("glaze", "DDEFF2"); juice = self.mat("sula", "F5A623")
        self.box((loc[0], loc[1], loc[2] + 0.45), (0.45, 0.45, 0.05), wood)
        for dx in (-0.18, 0.18):
            for dy in (-0.18, 0.18): self.box((loc[0] + dx, loc[1] + dy, loc[2] + 0.22), (0.04, 0.04, 0.44), wood)
        self.cyl((loc[0] + 0.05, loc[1], loc[2] + 0.56), 0.05, 0.17, glass, verts=8)
        self.cyl((loc[0] + 0.05, loc[1], loc[2] + 0.54), 0.044, 0.12, juice, verts=8)
        self.cyl((loc[0] + 0.1, loc[1], loc[2] + 0.66), 0.006, 0.2, self.mat("salmins", "FFFFFF"), rot=(0, 0.3, 0), verts=5)

    def saulessargs(self, loc):
        straw = self.mat("salmi", "C9A56A"); straw_d = self.mat("salmi_d", "A8844E"); pole = self.mat("koks2", "8A6844")
        self.cyl((loc[0], loc[1], 1.25), 0.04, 2.5, pole, verts=6)
        self.cyl((loc[0], loc[1], 2.5), 1.45, 0.55, straw, verts=12, r2=0.05)
        self.cyl((loc[0], loc[1], 2.24), 1.5, 0.08, straw_d, verts=12)

    # ---------- varonis ----------
    def varonis(self, name, loc=(0, 0, 0), rot_z=0.0):
        """Varonis ar locītavām (empties). Atgriež dict ar locītavām: root, spine, neck, head, sh_L/R, el_L/R, hip_L/R, kn_L/R,
        un sejas daļām (brows, mouth). Skatās uz -Y; L = +X puse."""
        V = VARONI[name]
        skin = self.mat(name + "_ada", V["skin"]); skin_d = self.mat(name + "_ada_d", self._dark(V["skin"], 0.85))
        hair = self.mat(name + "_mati", V["hair"]); hair_d = self.mat(name + "_mati_d", V["hair_d"])
        shirt = self.mat(name + "_krekls", V["shirt"], V["shirt_tex"]); pants = self.mat(name + "_bikses", V["pants"])
        black = self.mat("melns", "141516"); white = self.mat("balts", "F4F4F2"); mouthm = self.mat("mute", "5A2A24")
        J = {}
        root = self.empty(name + "_root", loc); root.rotation_euler = (0, 0, rot_z); J["root"] = root
        spine = self.empty("spine", (0, 0, 0), root); J["spine"] = spine
        # rumpis (krekls), plecu līnija
        self.box((0, 0, 0.3), (0.44, 0.26, 0.62), shirt, spine, organic=0.25)
        self.box((0, -0.005, 0.5), (0.54, 0.27, 0.2), shirt, spine, organic=0.25)
        if V["shirt_tex"]:   # atvērta apkakle (V)
            self.box((0, -0.125, 0.55), (0.12, 0.02, 0.12), skin, spine, rot=(0, math.radians(45), 0))
        neck = self.empty("neck", (0, 0, 0.6), spine); J["neck"] = neck
        self.cyl((0, 0, 0.05), 0.06, 0.12, skin_d, neck, verts=7)
        head = self.empty("head", (0, 0, 0.1), neck); J["head"] = head; head.scale = (1.15, 1.15, 1.15)
        jw = V["jaw"]
        self.box((0, 0, 0.14), (0.21, 0.23, 0.27), skin, head, organic=0.22)                                  # galvaskauss
        self.box((0, -0.02, 0.045), (0.18 * jw, 0.2, 0.11), skin, head, organic=0.22)                          # žoklis
        self.box((0, -0.125, 0.12), (0.035, 0.05, 0.07), skin_d, head, rot=(math.radians(-15), 0, 0))      # deguns
        for sx in (-1, 1): self.box((sx * 0.105, 0.01, 0.14), (0.03, 0.05, 0.07), skin_d, head)             # ausis
        # mati
        if V["hair_style"] == "swept":
            self.box((0, 0.01, 0.275), (0.23, 0.25, 0.09), hair, head, organic=0.2)
            self.box((0.02, -0.085, 0.295), (0.21, 0.11, 0.1), hair, head, rot=(math.radians(-20), math.radians(-12), 0), organic=0.2)
            self.box((-0.1, 0.0, 0.21), (0.03, 0.2, 0.12), hair_d, head); self.box((0.1, 0.0, 0.21), (0.03, 0.2, 0.12), hair, head)
            self.box((0, 0.11, 0.2), (0.2, 0.03, 0.16), hair_d, head)
        else:
            self.box((0, 0.015, 0.275), (0.215, 0.23, 0.06), hair, head, bevel=0.025)
            self.box((0, -0.07, 0.31), (0.17, 0.09, 0.07), hair, head, rot=(math.radians(-30), 0, 0), bevel=0.02)
            self.box((-0.1, 0.0, 0.22), (0.025, 0.2, 0.1), hair_d, head); self.box((0.1, 0.0, 0.22), (0.025, 0.2, 0.1), hair, head)
            self.box((0, 0.11, 0.2), (0.2, 0.03, 0.14), hair_d, head)
        # acis / brilles
        if V["glasses"]:
            for sx in (-1, 1): self.box((sx * 0.048, -0.112, 0.16), (0.075, 0.012, 0.042), black, head)
            self.box((0, -0.113, 0.168), (0.03, 0.01, 0.01), black, head)
        else:
            iris = self.mat(name + "_acs", V.get("eyes", "4A6A8A"))
            for sx in (-1, 1):
                self.box((sx * 0.048, -0.11, 0.16), (0.05, 0.01, 0.026), white, head)
                self.box((sx * 0.048, -0.116, 0.16), (0.022, 0.01, 0.022), iris, head)
        J["brows"] = []
        for sx in (-1, 1):
            b = self.empty("brow", (sx * 0.048, -0.114, 0.2), head)
            self.box((0, 0, 0), (0.06, 0.012, 0.012), hair_d, b); J["brows"].append(b)
        mpiv = self.empty("mouth", (0, -0.112, 0.07), head); J["mouth"] = mpiv
        self.box((0, 0, 0), (0.06, 0.012, 0.012), mouthm, mpiv)
        # rokas
        for side, sx in (("L", 1), ("R", -1)):
            sh = self.empty("sh_" + side, (sx * 0.27, 0, 0.5), spine); J["sh_" + side] = sh
            self.cyl((0, 0, -0.08), 0.075, 0.2, shirt, sh, verts=8)                                          # īsa piedurkne
            self.cyl((0, 0, -0.15), 0.052, 0.12, skin, sh, verts=7)
            el = self.empty("el_" + side, (0, 0, -0.27), sh); J["el_" + side] = el
            self.cyl((0, 0, -0.13), 0.05, 0.27, skin, el, verts=8, r2=0.04)
            hand = self.empty("hand_" + side, (0, 0, -0.27), el); J["hand_" + side] = hand
            self.box((0, 0, -0.05), (0.065, 0.035, 0.1), skin, hand, bevel=0.01)
            self.box((sx * -0.04, -0.01, -0.03), (0.022, 0.025, 0.06), skin, hand)                            # īkšķis
        # kājas
        for side, sx in (("L", 1), ("R", -1)):
            hp = self.empty("hip_" + side, (sx * 0.11, 0, 0.0), spine); J["hip_" + side] = hp
            self.cyl((0, 0, -0.22), 0.09, 0.46, pants, hp, verts=8)
            kn = self.empty("kn_" + side, (0, 0, -0.44), hp); J["kn_" + side] = kn
            self.cyl((0, 0, -0.2), 0.075, 0.42, pants, kn, verts=8, r2=0.064)
            if V["shoes"]:
                self.box((0, -0.06, -0.45), (0.1, 0.24, 0.07), self.mat(name + "_kurpes", V["shoes"]), kn, bevel=0.02)
            else:
                self.cyl((0, 0, -0.43), 0.045, 0.06, skin, kn, verts=7)
                self.box((0, -0.07, -0.47), (0.09, 0.22, 0.06), skin, kn, bevel=0.02)                       # basas pēdas
        # pozas palīgs
        J["_set"] = lambda key, deg: setattr(J[key], "rotation_euler", Euler(tuple(math.radians(d) for d in deg)))
        return J

    @staticmethod
    def _dark(h, k):
        r, g, b, _ = hx(h); return (r * k, g * k, b * k, 1)

    def telefons(self, parent, loc=(0, -0.03, -0.1), rot=(0, 0, 0), screen="2A3440"):
        t = self.empty("telefons", loc, parent); t.rotation_euler = rot
        self.box((0, 0, 0), (0.075, 0.012, 0.15), self.mat("tel", "121314"), t, bevel=0.006)
        scr = self.box((0, -0.007, 0), (0.066, 0.002, 0.136), self.mat("ekr_" + screen, screen), t)
        return t
