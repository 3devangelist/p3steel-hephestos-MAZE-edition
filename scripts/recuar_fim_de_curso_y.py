"""Fim de curso do Y 3 mm mais atrás: o suporte do LM8UU que toca na alavanca passou de 18 para 24 mm (3 mm para cada lado). Disparo na mesma a +108,0.
Uso: python recuar_fim_de_curso_y.py PASTA_BLENDER   (grava a peça, o cabo e a submontagem fins_de_curso.blend)"""
import bpy, sys, os
R = os.path.abspath(sys.argv[1]); D = 3.
def grava(f): bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f, compress=True, relative_remap=False); print('ok', f)
f = R + '/pecas/fins_de_curso/suporte_fim_de_curso_y.blend'; bpy.ops.wm.open_mainfile(filepath=f)
o = bpy.data.objects['Suporte do fim de curso Y (lado direito)']; m = o.modifiers[0]
i = next(i for i in m.node_group.interface.items_tree if i.name.startswith('Recuo da placa')); v = getattr(m.properties.inputs, i.identifier)
if v.value > 105: sys.exit('Já está feito.')
i.max_value = 110.; i.default_value = 106.5; v.value = 106.5; i.description = '106,5 dispara com a mesa a +108,0 (suporte LM8UU de 24 mm); cada mm muda o disparo 1 mm'
m2 = o.modifiers['Filetes Bossard']
for i in m2.node_group.interface.items_tree:                      # as bocas dos dois furos da placa acompanham
    if i.name in ('Furo 1', 'Furo 2'):
        q = getattr(m2.properties.inputs, i.identifier); w = list(q.value); w[0] += D; q.value = w
NOTA = '\n\nFIM DE CURSO Y 3 mm MAIS ATRÁS (1 de janeiro de 2027)\n  O suporte do LM8UU direito, que toca na alavanca, passou a 24 mm de comprimento. Recuo da placa de 103,5 para 106,5; dispara na mesma com a mesa a +108,0.\n'
bpy.data.texts['Anexo'].write(NOTA); grava(f)
f = R + '/pecas/fins_de_curso/cabo_fim_de_curso_y.blend'; bpy.ops.wm.open_mainfile(filepath=f)
o = bpy.data.objects['Cabo do fim de curso Y (lado direito)']
for s in o.data.splines:
    P = s.bezier_points if s.type == 'BEZIER' else s.points
    for p in P:
        if (o.matrix_world @ p.co.to_3d()).x > 60:
            p.co.y += D
            if s.type == 'BEZIER': p.handle_left.y += D; p.handle_right.y += D
grava(f)
f = R + '/fins_de_curso.blend'; bpy.ops.wm.open_mainfile(filepath=f)
bpy.data.objects['Placa de fim de curso RepRap | Y'].location.y += D
for v in bpy.data.objects['Fim de curso Y - Bossard 3x8'].data.vertices: v.co.y += D
bpy.data.texts['Anexo'].write(NOTA); grava(f)
