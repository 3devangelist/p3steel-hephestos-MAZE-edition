# Junta a turbina da BQ Hephestos ao extrusor, encostada ao suporte DissEd.
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

STL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "turbina.stl")
NOME = "BQ Hephestos - Turbina 50x50x15"
COL = "Extrusor - BQ Hephestos"

if NOME in bpy.data.objects:
    print("PARADO: a turbina ja existe. Nada foi gravado.")
    sys.exit(1)

sup = bpy.data.objects["DissEd - Suporte da ventoinha"]
bpy.context.view_layer.update()
M = sup.matrix_world
R = M.to_3x3()

# Face inclinada do suporte onde a turbina encosta (normal para baixo e para a frente).
face = max((p for p in sup.data.polygons
            if (R @ p.normal).normalized().dot(Vector((0, -0.67, -0.74)).normalized()) > 0.999),
           key=lambda p: p.area)
N = -(R @ face.normal).normalized()          # eixo da turbina
U = Vector((1, 0, 0)).cross(N).normalized()  # direcao da saida
if U.z > 0:
    U = -U
plano = N.dot(M @ face.center)

# Furo do suporte (medido) e furo de fixacao da turbina nos eixos originais.
furo = Vector((-2.45, -95.68, 216.09))
alvo = Vector((furo.x, 0, 0)) + U * U.dot(furo) + N * plano
origem = Vector((36.1281, -51.8136, 156.1297))

# Original: saida para -X, largura em Z, espessura em Y.
rot = Matrix((-U, -N, Vector((1, 0, 0)))).transposed()
if abs(rot.determinant() - 1) > 1e-4:
    print("PARADO: rotacao invalida", rot.determinant())
    sys.exit(1)
T = Matrix.Translation(alvo) @ rot.to_4x4() @ Matrix.Translation(-origem)

bpy.ops.wm.stl_import(filepath=STL)
tur = bpy.context.selected_objects[0]
tur.name = NOME
tur.data.name = NOME
bm = bmesh.new()
bm.from_mesh(tur.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
bm.to_mesh(tur.data)
bm.free()
# Origem do objeto no furo de fixacao.
tur.data.transform(Matrix.Translation(-origem))
tur.matrix_world = Matrix.Translation(alvo) @ rot.to_4x4()
tur.data.materials.clear()
tur.data.materials.append(bpy.data.materials["GRAY10"])
tur["nome_original"] = "Extruder-Blower-50x50"
tur["origem"] = "confirmada"
tur["fonte"] = "https://github.com/bq/prusa-i3-hephestos"
tur["autor"] = "BQ"
tur["licenca"] = "CC BY-SA 4.0"

pai = bpy.data.collections["EXTRUSOR"]
col = bpy.data.collections.new(COL)
pai.children.link(col)
for c in list(tur.users_collection):
    c.objects.unlink(tur)
col.objects.link(tur)
bpy.context.view_layer.update()

cantos = [tur.matrix_world @ Vector(c) for c in tur.bound_box]
for k, e in enumerate("XYZ"):
    print(f"{e}: {min(c[k] for c in cantos):.1f} a {max(c[k] for c in cantos):.1f} mm")
print("saida, distancia ao furo:", round(max((rot @ v.co).dot(U) for v in tur.data.vertices), 1), "mm")

# Colisoes: volume comum com cada peca do extrusor.
dg = bpy.context.evaluated_depsgraph_get()
cena = bpy.context.scene.collection
vizinhos = [o for o in pai.all_objects if o.type == "MESH" and o is not tur
            and o.name.startswith(("DissEd", "Prusa", "BMG", "Hotend", "NEMA", "Ventoinha"))]
for o in vizinhos:
    malha = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    outro = bpy.data.objects.new("tmp", malha)
    outro.matrix_world = o.matrix_world
    corpo = bpy.data.objects.new("tmp2", tur.data.copy())
    corpo.matrix_world = tur.matrix_world
    cena.objects.link(outro)
    cena.objects.link(corpo)
    m = corpo.modifiers.new("b", "BOOLEAN")
    m.operation = "INTERSECT"
    m.solver = "EXACT"
    m.object = outro
    bpy.context.view_layer.update()
    dg2 = bpy.context.evaluated_depsgraph_get()
    b = bmesh.new()
    b.from_mesh(corpo.evaluated_get(dg2).data)
    vol = abs(b.calc_volume()) if b.faces else 0.0
    vs = [corpo.matrix_world @ v.co for v in b.verts]
    cx = "" if not vs else " | x %.1f a %.1f" % (min(v.x for v in vs), max(v.x for v in vs))
    b.free()
    print(f"comum com {o.name}: {vol:.1f} mm3{cx}")
    for t in (corpo, outro):
        d = t.data
        bpy.data.objects.remove(t)
        bpy.data.meshes.remove(d)

bpy.ops.wm.save_mainfile()
print("GRAVADO:", bpy.data.filepath)
