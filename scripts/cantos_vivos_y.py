"""Suporte do fim de curso Y: os dois cantos do lado dos parafusos (face que encosta à chapa) ficam vivos (Ricardo, 2026-12-31, 11:51). Os outros quatro cantos do contorno mantêm o filete.
Uso: python cantos_vivos_y.py <suporte_fim_de_curso_y.blend> [saida.blend], depois de tirar_filete_aresta_y.py"""
import bpy, sys, os
a = [os.path.abspath(x) for x in sys.argv if x.endswith('.blend')]; bpy.ops.wm.open_mainfile(filepath=a[0])
o = bpy.data.objects['Suporte do fim de curso Y (lado direito)']; g = o.modifiers[0].node_group
if any(n.label == 'Só longe da chapa' for n in g.nodes): sys.exit('Já está feito.')
for f in [n for n in g.nodes if n.bl_idname == 'GeometryNodeFilletCurve']:
    p = g.nodes.new('GeometryNodeInputPosition'); s = g.nodes.new('ShaderNodeSeparateXYZ'); c = g.nodes.new('ShaderNodeMath'); c.operation = 'LESS_THAN'; c.label = 'Só longe da chapa'; c.inputs[1].default_value = 126.
    m = g.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; r = f.inputs['Radius'].links[0].from_socket
    g.links.new(p.outputs[0], s.inputs[0]); g.links.new(s.outputs['X'], c.inputs[0]); g.links.new(c.outputs[0], m.inputs[0]); g.links.new(r, m.inputs[1]); g.links.new(m.outputs[0], f.inputs['Radius'])
    for l in list(f.outputs[0].links):                           # tira os pontos repetidos dos cantos com raio zero
        d = l.to_socket; t = g.nodes.new('GeometryNodeCurveToMesh'); w = g.nodes.new('GeometryNodeMergeByDistance'); w.inputs['Distance'].default_value = .001; k = g.nodes.new('GeometryNodeMeshToCurve')
        g.links.new(f.outputs[0], t.inputs['Curve']); g.links.new(t.outputs[0], w.inputs[0]); g.links.new(w.outputs[0], k.inputs[0]); g.links.new(k.outputs[0], d)
i = next(i for i in g.interface.items_tree if i.name == 'Filete dos cantos (mm)'); i.description = 'Raio nos quatro cantos do contorno longe da chapa; os dois do lado dos parafusos são vivos'
t = bpy.data.texts['Anexo']; x = t.as_string(); y = x.replace('Filetes de 3 mm nos cantos do contorno;', 'Filetes de 3 mm nos quatro cantos do contorno longe da chapa; os dois do lado dos parafusos são vivos (11:51);'); assert x != y; t.clear(); t.write(y)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=a[-1], compress=True, relative_remap=False); print('ok')
