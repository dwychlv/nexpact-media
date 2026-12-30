"""Tīrs low-poly varonis (Jānis) Blenderim: modelēts ar bmesh no formām, plakana ēnošana, bez decimate.
Pēc Ervīna atsauces (skiti/atsauces): blonds sānu sukājums, kantains žoklis, saulesbrilles, zils havajiešu krekls
ar margrietiņām, smilškrāsas bikses, basas kājas."""
import bpy, bmesh, math
from mathutils import Vector, Euler

def _obj(name, bm, mat, parent):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    if mat: me.materials.append(mat)
    ob.parent = parent
    return ob

def lathe(name, rings, mat, parent, verts=10, loc=(0, 0, 0), uv=False, cap_top=True, cap_bot=True):
    """Rotācijas ķermenis: rings = [(z, rx, ry, dy)] no apakšas uz augšu. Plakana ēnošana -> tīras šķautnes."""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new() if uv else None
    R = []
    for (z, rx, ry, dy) in rings:
        R.append([bm.verts.new((loc[0] + rx * math.cos(2 * math.pi * i / verts), loc[1] + dy + ry * math.sin(2 * math.pi * i / verts), loc[2] + z)) for i in range(verts)])
    for a in range(len(R) - 1):
        for i in range(verts):
            j = (i + 1) % verts
            f = bm.faces.new((R[a][i], R[a][j], R[a + 1][j], R[a + 1][i]))
            if uv:
                for lp, (u, v) in zip(f.loops, ((i / verts, a / (len(R) - 1)), ((i + 1) / verts, a / (len(R) - 1)),
                                                 ((i + 1) / verts, (a + 1) / (len(R) - 1)), (i / verts, (a + 1) / (len(R) - 1)))):
                    lp[uvl].uv = (u * 2.0, v * 1.4)
    if cap_bot: bm.faces.new(list(reversed(R[0])))
    if cap_top: bm.faces.new(R[-1])
    bm.normal_update()
    return _obj(name, bm, mat, parent)

def shaped_sphere(name, mat, parent, seg, rings, fn, loc=(0, 0, 0), keep=None):
    """UV sfēra, kuras virsotnes pārveido fn(x,y,z)->(x,y,z). keep(x,y,z)->bool atstāj tikai daļu (piem. matiem)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    for v in bm.verts:
        x, y, z = fn(*v.co); v.co = Vector((x + loc[0], y + loc[1], z + loc[2]))
    if keep:
        dele = [v for v in bm.verts if not keep(*(v.co - Vector(loc)))]
        bmesh.ops.delete(bm, geom=dele, context="VERTS")
    bm.normal_update()
    return _obj(name, bm, mat, parent)

def boxmesh(name, mat, parent, size, loc=(0, 0, 0), rot=(0, 0, 0), taper=1.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        x, y, z = v.co
        k = 1.0 + (taper - 1.0) * (z + 0.5)        # sašaurina uz augšu (taper<1)
        v.co = Vector((x * size[0] * k, y * size[1] * k, z * size[2]))
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Euler(rot).to_matrix())
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(loc))
    bm.normal_update()
    return _obj(name, bm, mat, parent)

def empty(name, loc, parent=None):
    ob = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(ob)
    ob.location = loc; ob.parent = parent; return ob

# ---------------- galva ----------------
def _head_shape(x, y, z):
    x *= 0.108; y *= 0.118; z *= 0.132
    if z < 0.02:   # kantains, plats žoklis ar plakanu, platu zodu
        t = min(1.0, (0.02 - z) / 0.15)
        x *= 1.0 + 0.22 * t
        if abs(x) > 0.015: x = math.copysign(min(abs(x) * (1 + 0.1 * t), 0.1), x)
        z = max(z, -0.112)
        if z < -0.095: y = y * 0.78 - 0.014
        if y < -0.05 and z < -0.05: y -= 0.008 * t     # zods uz priekšu
    if -0.02 < z < 0.04 and y < -0.04: x *= 1.05       # vaigu kauli
    if y < -0.06: y = -0.06 + (y + 0.06) * 0.5          # plakanāka seja
    if y > 0.05 and z > 0.02: y *= 1.05                 # pakausis
    return (x, y, z)

def _hair_shape(x, y, z):
    x, y, z = _head_shape(x, y, z)
    x *= 1.09; y *= 1.1; z = z * 1.08 + 0.012
    if z > 0.05 and y < 0.02: z += 0.028 + 0.03 * max(0, -y) / 0.07    # sukājums uz augšu priekšā
    if z > 0.05 and x < 0: z += 0.012                                    # sānu celiņš (asimetrija)
    return (x, y, z)

def head(J, M, head_piv, glasses=True, iris=None):
    shaped_sphere("galva", M["skin"], head_piv, 14, 10, _head_shape, loc=(0, 0, 0.13))
    # mati: tikai augšdaļa (frizūras līnija priekšā augstāk, aizmugurē zemāk)
    shaped_sphere("mati", M["hair"], head_piv, 14, 10, _hair_shape, loc=(0, 0, 0.13),
                  keep=lambda x, y, z: z > (0.06 if y < -0.04 else (0.0 if y < 0.04 else -0.07)) or (abs(x) > 0.1 and z > 0.0 and y > -0.02))
    # sukājuma šķipsnas (tīri ķīļi)
    for i, (dx, rz) in enumerate([(-0.05, 0.25), (0.0, 0.1), (0.05, -0.05)]):
        boxmesh("skipsna", M["hair_l"] if i % 2 else M["hair"], head_piv, (0.06, 0.07, 0.03),
                loc=(dx, -0.07, 0.272 - 0.004 * i), rot=(math.radians(-28), math.radians(14), rz), taper=0.4)
    # deguns, ausis
    boxmesh("deguns", M["skin_d"], head_piv, (0.03, 0.032, 0.046), loc=(0, -0.114, 0.115), rot=(math.radians(-14), 0, 0), taper=0.55)
    for sx in (-1, 1):
        boxmesh("auss", M["skin_d"], head_piv, (0.022, 0.045, 0.06), loc=(sx * 0.108, 0.012, 0.14))
    if glasses:
        G = M["glasses"]
        for sx in (-1, 1):
            boxmesh("stikls", G, head_piv, (0.072, 0.014, 0.04), loc=(sx * 0.044, -0.112, 0.162), rot=(0, 0, sx * 0.04), taper=0.85)
            boxmesh("kajina", G, head_piv, (0.008, 0.1, 0.01), loc=(sx * 0.1, -0.06, 0.172))
        boxmesh("tilts", G, head_piv, (0.03, 0.01, 0.008), loc=(0, -0.114, 0.172))
    else:
        for sx in (-1, 1):
            boxmesh("acs", M["white"], head_piv, (0.042, 0.01, 0.022), loc=(sx * 0.044, -0.107, 0.158))
            boxmesh("zilite", M["iris"], head_piv, (0.018, 0.01, 0.018), loc=(sx * 0.044, -0.112, 0.158))
    J["brows"] = []
    for sx in (-1, 1):
        b = empty("brow", (sx * 0.046, -0.112, 0.198), head_piv)
        boxmesh("uzacs", M["hair_d"], b, (0.05, 0.01, 0.008)); J["brows"].append(b)
    m = empty("mouth", (0, -0.104, 0.062), head_piv); J["mouth"] = m
    boxmesh("mute", M["mouth"], m, (0.05, 0.012, 0.012))

# ---------------- ķermenis ----------------
def body(J, M, spine, shirt_tex=True):
    # rumpis: gurni -> viduklis -> krūtis -> pleci -> apkakle (cilindriska UV kreklam)
    lathe("rumpis", [(0.0, 0.19, 0.125, 0), (0.16, 0.19, 0.125, 0), (0.32, 0.22, 0.14, -0.006), (0.45, 0.25, 0.14, 0),
                     (0.53, 0.235, 0.125, 0), (0.58, 0.1, 0.08, 0)], M["shirt"], spine, verts=12, uv=True)
    # atvērta apkakle (ādas V un atloki)
    boxmesh("v", M["skin"], spine, (0.07, 0.02, 0.07), loc=(0, -0.127, 0.535), rot=(math.radians(14), math.radians(45), 0))
    lathe("apkakle", [(0.55, 0.11, 0.085, 0), (0.6, 0.1, 0.08, 0)], M["shirt_d"], spine, verts=12, cap_top=False, cap_bot=False)
    # bikses: gurnu daļa
    lathe("gurni", [(-0.08, 0.195, 0.13, 0), (0.02, 0.192, 0.128, 0)], M["pants"], spine, verts=12)
    neck = empty("neck", (0, 0, 0.6), spine); J["neck"] = neck
    lathe("kakls", [(-0.03, 0.068, 0.062, 0), (0.07, 0.064, 0.058, 0)], M["skin_d"], neck, verts=8)
    hp = empty("head", (0, 0, 0.035), neck); J["head"] = hp; hp.scale = (1.12, 1.12, 1.12)
    for side, sx in (("L", 1), ("R", -1)):
        sh = empty("sh_" + side, (sx * 0.255, 0, 0.49), spine); J["sh_" + side] = sh
        lathe("piedurkne", [(-0.2, 0.085, 0.085, 0), (0.03, 0.1, 0.095, 0)], M["shirt"], sh, verts=9, uv=True)
        lathe("augsdelms", [(-0.28, 0.058, 0.058, 0), (-0.18, 0.068, 0.068, 0)], M["skin"], sh, verts=9)
        el = empty("el_" + side, (0, 0, -0.28), sh); J["el_" + side] = el
        lathe("apaksdelms", [(-0.25, 0.04, 0.036, 0), (-0.1, 0.054, 0.05, 0), (0.0, 0.057, 0.057, 0)], M["skin"], el, verts=9)
        hd = empty("hand_" + side, (0, 0, -0.26), el); J["hand_" + side] = hd
        boxmesh("plauksta", M["skin"], hd, (0.085, 0.04, 0.1), loc=(0, 0, -0.05), taper=1.1)
        boxmesh("ikskis", M["skin"], hd, (0.024, 0.028, 0.055), loc=(sx * -0.042, -0.012, -0.03), rot=(0, sx * -0.4, 0))
    for side, sx in (("L", 1), ("R", -1)):
        hip = empty("hip_" + side, (sx * 0.105, 0, 0.0), spine); J["hip_" + side] = hip
        lathe("augsstilbs", [(-0.42, 0.078, 0.08, 0), (-0.21, 0.095, 0.098, 0), (0.02, 0.105, 0.108, 0)], M["pants"], hip, verts=9)
        kn = empty("kn_" + side, (0, 0, -0.42), hip); J["kn_" + side] = kn
        lathe("apaksstilbs", [(-0.38, 0.06, 0.06, 0), (-0.19, 0.074, 0.076, 0), (0.02, 0.08, 0.082, 0)], M["pants"], kn, verts=9)
        lathe("potite", [(-0.42, 0.048, 0.048, 0), (-0.36, 0.052, 0.052, 0)], M["skin"], kn, verts=8)
        boxmesh("peda", M["skin"], kn, (0.09, 0.21, 0.065), loc=(0, -0.06, -0.45), taper=0.8)
        boxmesh("pirksti", M["skin_d"], kn, (0.085, 0.045, 0.042), loc=(0, -0.16, -0.46))

def janis(A, loc=(0, 0, 0), rot_z=0.0):
    """Jānis (A = aina.Aina). Atgriež locītavas J (root, spine, neck, head, sh/el/hand_L/R, hip/kn_L/R, brows, mouth, _set)."""
    M = dict(skin=A.mat("J_ada", "F0C6A0"), skin_d=A.mat("J_ada_d", "D9AA84"), hair=A.mat("J_mati", "E0B957"),
             hair_l=A.mat("J_mati_l", "F0CF74"), hair_d=A.mat("J_mati_d", "A8853A"), shirt=A.mat("J_krekls", "2E70CE", "krekls.png"),
             shirt_d=A.mat("J_krekls_d", "2459A8"), pants=A.mat("J_bikses", "D9C9A3"), glasses=A.mat("J_brilles", "0E0F10"),
             mouth=A.mat("J_mute", "7A3B32"), white=A.mat("balts", "F4F4F2"), iris=A.mat("J_acs", "4A6A8A"))
    J = {}
    root = empty("J_root", loc); root.rotation_euler = (0, 0, rot_z); J["root"] = root
    spine = empty("spine", (0, 0, 0), root); J["spine"] = spine
    body(J, M, spine)
    head(J, M, J["head"], glasses=True)
    J["_set"] = lambda key, deg: setattr(J[key], "rotation_euler", Euler(tuple(math.radians(d) for d in deg)))
    for o in bpy.data.objects:
        if o.type == "MESH":
            for p in o.data.polygons: p.use_smooth = False
    return J
