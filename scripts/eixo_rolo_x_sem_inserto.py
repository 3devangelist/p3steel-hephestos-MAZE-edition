"""Eixo do rolo do esticador do X sem inserto (Ricardo, 2027-01-01, 18:35): furo de 4,5 mm do lado da cabeça e de 4 mm do outro lado, a parede de fora fica igual.
O "Inserto M4x4" do esticador fica escondido em eixo_x_extrusor.blend, sem se apagar.
Uso: python eixo_rolo_x_sem_inserto.py PASTA_BLENDER   (grava a peça e a submontagem)"""
import bpy, sys, os
R = os.path.abspath(sys.argv[1])
def grava(f): bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f, compress=True, relative_remap=False); print('ok', f)
f = R + '/pecas/eixo_x/x_end_idler_tensioner.blend'; bpy.ops.wm.open_mainfile(filepath=f); D = bpy.data
o = D.objects['x_end_idler_tensioner']; m = o.modifiers['Insertos M3']; g = m.node_group; I = g.interface; N = g.nodes
S = lambda n: next(i for i in I.items_tree if i.name == n)
if any(i.name == 'Furo do eixo, lado oposto' for i in I.items_tree): sys.exit('Já está feito.')
def muda(velho, novo, v, desc):
    i = S(velho); i.name = novo; i.min_value = min(i.min_value, v); i.max_value = max(i.max_value, v); i.default_value = v; i.description = desc; getattr(m.properties.inputs, i.identifier).value = v
muda('Furo do inserto do eixo', 'Furo do eixo, lado oposto', 4., 'Do lado contrário à cabeça: o M4 rosca no plástico, sem inserto')
muda('Passagem do parafuso do eixo', 'Furo do eixo, lado da cabeça', 4.5, 'Passagem do M4 do lado da cabeça')
muda('Comprimento do inserto do eixo', 'Parede do lado oposto', 5.25, 'Espessura da parede do lado contrário à cabeça')
L = g.links; c = N['Math.003']                                      # parede de fora = 4,75 (meia caixa do rolo) + espessura
for s in c.inputs:
    for l in list(s.links): L.remove(l)
L.new(next(s for s in N['Group Input'].outputs if s.name == 'Parede do lado oposto'), c.inputs[0]); c.inputs[1].default_value = 4.75
N['Cylinder'].inputs['Depth'].default_value = 8.5; N['Combine XYZ.002'].inputs['X'].default_value = 4.25    # lado da cabeça: do meio da caixa para fora
x = N['Combine XYZ.003'].inputs['X']; L.remove(x.links[0]); x.default_value = -6.; N['Cylinder.001'].inputs['Depth'].default_value = 12.   # lado oposto
for n in ('Math.001', 'Math.002', 'Math.011', 'Math.012'): N.remove(N[n])
for n in ('Batente do eixo', 'Folga no fundo do eixo'): I.remove(S(n))
NOTA = '\nEIXO DO ROLO SEM INSERTO (2027-01-01, 18:35, pedido do Ricardo): furo de 4,5 mm do lado da cabeça e de 4 mm do outro lado. O parafuso M4x16 de embeber serve só de eixo.\n'
D.texts[0].write(NOTA); grava(f)
f = R + '/eixo_x_extrusor.blend'; bpy.ops.wm.open_mainfile(filepath=f); D = bpy.data
i = D.objects['Esticador X - Inserto M4x4']; i.hide_viewport = i.hide_render = True
next(t for t in D.texts if t.name.startswith('Anexo')).write(NOTA); grava(f)
