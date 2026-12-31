"""Ferragens que faltavam na biblioteca.blend, com a designação no nome do objeto e da malha. Não tira as antigas. Uso: python biblioteca_ferragens.py <pasta blender>"""
import bpy, sys, os
from mathutils import Matrix
P = sys.argv[-1].rstrip('/') + '/'; D = bpy.data
def grava(f): bpy.context.preferences.filepaths.save_version = 0; os.makedirs(os.path.dirname(P + f), exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=P + f, compress=True)
def poe(x, nome, v): i = next(s.identifier for s in x.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT' and s.name == nome); getattr(x.properties.inputs, i).value = v
def tamanho(o):
    dg = bpy.context.evaluated_depsgraph_get(); m = o.evaluated_get(dg).to_mesh(); V = [v.co for v in m.vertices]; return [round(max(v[k] for v in V) - min(v[k] for v in V), 2) for k in range(3)], [round(min(v[k] for v in V), 2) for k in range(3)], len(m.vertices)
bpy.ops.wm.open_mainfile(filepath=P + 'biblioteca.blend'); base = D.objects['Parafuso para plástico 3x12 embeber']; col = D.collections['Biblioteca - Fixação M3']; col['peca_tipo'] = 'Ferragem'; k = 0
def sitio(o):
    global k
    o.location = (12 * (k % 8), 80 + 15 * (k // 8), 0); k += 1
for l in (5, 8, 12, 15):
    n = 'Parafuso Bossard 3x%d' % l; o = D.objects.get(n)
    if not o: o = base.copy(); o.data = base.data.copy(); o.name = o.data.name = n; col.objects.link(o)
    sitio(o); poe(o.modifiers[0], 'Comprimento (mm)', float(l))
def metrico(n, **v):
    o = D.objects.get(n)
    if not o: b = D.objects['Parafuso M3x40']; o = b.copy(); o.data = b.data.copy(); o.name = o.data.name = n; col.objects.link(o)
    for q, w in v.items(): poe(o.modifiers[0], {'T': 'Tamanho', 'L': 'Comprimento (mm)', 'C': 'Tipo de cabeça'}[q], w)
    sitio(o)
AB = 'Abaulada (ISO 7380)'
metrico('Parafuso M3x35', L=35.); metrico('Parafuso M3x8 abaulado', L=8., C=AB); metrico('Parafuso M4x8 abaulado', T='M4', L=8., C=AB); x = D.objects['Parafuso M4x6 abaulado']; x.data = x.data.copy(); x.data.name = x.name
if 'Anilha M4' not in D.objects: b = D.objects['Anilha M3']; o = b.copy(); o.data = b.data.copy(); o.name = o.data.name = 'Anilha M4'; col.objects.link(o); poe(o.modifiers[0], 'Tamanho', 'M4')
sitio(D.objects['Anilha M4'])
B = [('eixo_x_extrusor.blend', 'Inserto M3 comprido - Esticador X baixo', 'Inserto M3x5,7'), ('eixo_x_extrusor.blend', 'Inserto M3 Voron - Eixo do esticador X', 'Inserto M3x4 Voron'), ('eixo_x_extrusor.blend', 'Porca quadrada M3', 'Porca quadrada M3'), ('eixo_x_extrusor.blend', 'Parafuso de embeber M3x16 - Eixo do esticador X', 'Parafuso M3x16 embeber DIN 7991'),
     ('klicky_sonda.blend', 'Parafuso M2x10', 'Parafuso M2x10'), ('doca_klicky.blend', 'Doca - Parafuso M2x12', 'Parafuso M2x12')]
def local(x):
    """troca o que veio ligado a biblioteca.blend pelo que já cá está"""
    for K in (D.materials, D.node_groups):
        for i in list(K):
            r = K.get(i.name, None) if not i.library else next((q for q in K if q.name == i.name and not q.library), None)
            if i.library and r: i.user_remap(r)
for f, a, n in B:
    if D.objects.get(n): sitio(D.objects[n]); continue
    with D.libraries.load(P + f, link=False) as (x, y): y.objects = [a]
    o = y.objects[0]; o.parent = None; o.animation_data_clear(); s = o.matrix_basis.to_scale(); o.matrix_basis = Matrix.Diagonal((*s, 1)); o.name = n; o.data.name = n; col.objects.link(o); sitio(o); o.hide_viewport = o.hide_render = False
local(None)
for m in [m for m in D.materials if m.name.startswith('AÇO - Klicky')]: m.user_remap(D.materials['CRHOME']); D.materials.remove(m)
g = D.node_groups.get('Inserto M3 CNC Kitchen.001')
if g: g.user_remap(D.node_groups['Inserto M3 CNC Kitchen']); D.node_groups.remove(g)
o = D.objects['Parafuso M2x10']                                   # haste para -Z, como as outras
if max(v.co.x for v in o.data.vertices) > 5: o.data.transform(Matrix.Rotation(1.5707963267948966, 4, 'Y'))
for l in list(D.libraries): D.libraries.remove(l)
for l in list(D.libraries): print('#lib', l.filepath)
bpy.context.view_layer.update()
for o in col.objects: print('#', o.name, '|', o.data.name, tamanho(o), [m.name for m in D.materials if m in list(o.data.materials)])
print('# mats', [m.name for m in D.materials], [g.name for g in D.node_groups], len(D.images))
D.orphans_purge(do_recursive=True); print('# mats', [m.name for m in D.materials], [g.name for g in D.node_groups])
grava('biblioteca.blend')
