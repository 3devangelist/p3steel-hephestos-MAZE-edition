"""Suporte do LM8UU do Y: chanfro simples em vez de filete nas quatro arestas e comprimento igual ao do rolamento (24 mm). Ricardo, 2027-01-01, 16:06.
Uso: python suporte_lm8uu_chanfro_24.py suporte_lm8uu_y_plastico.blend   (grava no mesmo ficheiro)"""
import bpy, sys, os
f = os.path.abspath(sys.argv[1]); bpy.ops.wm.open_mainfile(filepath=f)
o = bpy.data.objects['Suporte plástico LM8UU Y']; g = o.modifiers[0].node_group; N = g.nodes; I = g.interface
if any(i.name == 'Comprimento (mm)' for i in I.items_tree): sys.exit('Já está feito.')
c = next(i for i in I.items_tree if i.name == 'Filete das arestas (mm)'); c.name = 'Chanfro das arestas (mm)'; c.description = 'Chanfro a 45° nas quatro arestas verticais'
k = I.new_socket('Comprimento (mm)', in_out='INPUT', socket_type='NodeSocketFloat'); k.default_value = 24.; k.min_value = 18.; k.max_value = 30.; k.description = 'Ao longo do varão. 24 = LM8UU'
gi = N['Group Input']; co = gi.outputs['Comprimento (mm)']; ch = gi.outputs['Chanfro das arestas (mm)']
def M(op, a, b):
    m = N.new('ShaderNodeMath'); m.operation = op
    for s, v in zip(m.inputs, (a, b)):
        if isinstance(v, bpy.types.NodeSocket): g.links.new(v, s)
        else: s.default_value = v
    return m.outputs[0]
g.links.new(M('SUBTRACT', 8.5, M('MULTIPLY', co, .5)), N['Combine XYZ'].inputs['Y'])      # começa 0,5 mm fora do topo
g.links.new(M('ADD', co, 1.), N['Combine XYZ.001'].inputs['Y'])
g.links.new(co, N['Quadrilateral'].inputs['Height'])
fl = N['Fillet Curve']; fl.label = 'Chanfro'; fl.inputs['Count'].default_value = 1
g.links.new(fl.outputs[0], N['Fill Curve'].inputs['Curve'])                              # sem o remendo dos 45° junto à mesa
fora = ['Set Position.001', 'Combine XYZ.002'] + ['Math.%03d' % i for i in range(18, 33)]
for n in fora: N.remove(N[n])
I.remove(next(i for i in I.items_tree if i.name.startswith('Filetes da mesa a 45')))
m = o.modifiers[0]
for i in I.items_tree:
    if i.in_out == 'INPUT' and i.name == 'Comprimento (mm)': getattr(m.properties.inputs, i.identifier).value = 24.
bpy.data.texts['Anexo'].write('\n\nChanfro e comprimento (1 de janeiro de 2027, pedido do Ricardo): chanfro de 5 mm a 45° nas quatro arestas, em vez do filete; comprimento 24 mm, igual ao do LM8UU. As duas medidas são entradas do modificador.\n')
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f, compress=True, relative_remap=False); print('ok')
