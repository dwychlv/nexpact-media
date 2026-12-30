import sys, time; sys.path.insert(0, "/home/claude/nexpact-media/skiti/3d")
import aina, math
A = aina.Aina(); A.pludmale()
k = A.lauvas_krēsls((0, 0, 0), rot_z=0.0, back_angle=48)
A.galdins((-0.75, 0.1, 0)); A.saulessargs((-1.6, 1.8, 0))
J = A.varonis("JANIS", loc=(0, 0.2, 0.47))
J["_set"]("spine", (-44, 0, 0))
J["_set"]("hip_L", (-44, 0, -3)); J["_set"]("hip_R", (-40, 0, 4))
J["_set"]("kn_L", (6, 0, 0)); J["_set"]("kn_R", (14, 0, 0))
J["_set"]("neck", (30, 0, 0)); J["_set"]("head", (12, 0, 12))
J["_set"]("sh_R", (8, 0, -8)); J["_set"]("el_R", (-25, 0, 0))          # roka gar sānu
J["_set"]("sh_L", (-30, 0, 10)); J["_set"]("el_L", (-110, 0, 0))         # telefons priekšā
A.telefons(J["hand_L"], loc=(0, -0.04, -0.12), rot=(math.radians(-20), 0, 0))
A.camera((2.3, -3.4, 1.35), (0, 0.1, 0.75), lens=30)
A.cycles(samples=12, scale=50)
t = time.time(); A.render(sys.argv[-1]); print("render", round(time.time() - t, 2))
