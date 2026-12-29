# Vira a turbina com a helice para baixo e centra a saida na boca da conduta.
import sys
import bpy
from mathutils import Matrix, Vector

bpy.context.view_layer.update()
tur = bpy.data.objects["BQ Hephestos - Turbina 50x50x15"]
if "virada" in tur:
    print("PARADO: ja esta virada. Nada foi gravado.")
    sys.exit(1)
R = tur.matrix_world.to_3x3()
U = -R.col[0]
N = -R.col[1]
X = Vector((1, 0, 0))
topo = N.dot(tur.matrix_world.translation)
rot = Matrix((-U, N, -X)).transposed()
pos = X * (2.5 + 5.7) + U * (-171.5 - 47.2) + N * (topo - 15.0)
tur.matrix_world = Matrix.Translation(pos) @ rot.to_4x4()
tur["virada"] = "helice para baixo"
tur["por_resolver"] = "Toca na ventoinha do hotend, na tampa e na conduta; furo a 10,7 mm do furo do suporte"
bpy.context.view_layer.update()
v = [tur.matrix_world @ q.co for q in tur.data.vertices]
print("X %.1f a %.1f | Z min %.1f" % (min(p.x for p in v), max(p.x for p in v), min(p.z for p in v)))
bpy.ops.wm.save_mainfile()
print("GRAVADO:", bpy.data.filepath)
