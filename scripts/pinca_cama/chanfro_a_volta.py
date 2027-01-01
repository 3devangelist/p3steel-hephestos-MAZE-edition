"""Base da pinça do cabo da cama: o chanfro de 3 mm passa às quatro arestas da face de baixo (Ricardo, 2027-01-01, 22:30).
Correr depois de chanfro_de_baixo.py. Uso: python chanfro_a_volta.py pinca_cama_base.blend   (grava no mesmo ficheiro)"""
import bpy, sys, os, math
f = os.path.abspath(sys.argv[1]); bpy.ops.wm.open_mainfile(filepath=f); NOVO = 'Chanfro por baixo, à volta (mm)'
o = bpy.data.objects['Pinça do cabo da cama - Base']; g = o.modifiers[0].node_group; N = g.nodes; L = g.links; q = math.pi / 4
if any(i.name == NOVO for i in g.interface.items_tree): sys.exit('Já está feito.')
i = next(i for i in g.interface.items_tree if i.name == 'Chanfro por baixo, saída do cabo (mm)'); i.name = NOVO; i.description = 'A 45°, nas quatro arestas da face de baixo'
c = next(s for s in N['Group Input'].outputs if s.name == NOVO); cubo = next(n for n in N if n.label == 'Chanfro de baixo'); D = 20 / math.sqrt(2)
cubo.inputs['Size'].default_value = (90., 40., 40.); z = next(n for n in N if n.label == 'Z do corte').outputs[0]
next(n for n in N if n.label == 'Y do corte').outputs[0].links[0].to_node.inputs['X'].default_value = -47.
for nome, eixo, beira, s, rot in (('atrás', 1, 41., -1, (-q, 0, 0)), ('esquerda', 0, -62., -1, (q, 0, math.pi / 2)), ('direita', 0, -32., 1, (q, 0, -math.pi / 2))):
    m = N.new('ShaderNodeMath'); m.operation = 'MULTIPLY_ADD'; m.label = 'Chanfro, ' + nome; L.new(c, m.inputs[0]); m.inputs[1].default_value = -.5 * s; m.inputs[2].default_value = beira + s * D
    v = N.new('ShaderNodeCombineXYZ'); v.inputs['X'].default_value = -47.; v.inputs['Y'].default_value = 67.5; L.new(m.outputs[0], v.inputs[eixo]); L.new(z, v.inputs['Z'])
    t = N.new('GeometryNodeTransform'); t.inputs['Rotation'].default_value = rot; L.new(cubo.outputs['Mesh'], t.inputs['Geometry']); L.new(v.outputs[0], t.inputs['Translation']); L.new(t.outputs[0], N['Mesh Boolean'].inputs['Mesh 2'])
bpy.data.texts[0].write('\nCHANFRO À VOLTA (2027-01-01, 22:30, pedido do Ricardo): os 3 mm a 45° passam às quatro arestas da face de baixo.\n')
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f, compress=True, relative_remap=False); print('ok')
