"""Ranhuras das correias com 0,15 mm por lado (regra de Ricardo de 0,15 a 0,2, 2027-01-01, 22:33).
Uso: python folgas_correias.py PASTA_BLENDER   (grava bear_carro_x.blend e tensor_correia_y.blend)
A largura dos vales dos dentes não muda: são eles que seguram a correia."""
import bpy, sys, os
R = os.path.abspath(sys.argv[1]) + '/pecas/'
def soq(m, nome, v, desc):
    g = m.node_group
    if any(i.name == nome for i in g.interface.items_tree): sys.exit('Já está feito: ' + nome)
    s = g.interface.new_socket(nome, in_out='INPUT', socket_type='NodeSocketFloat'); s.default_value = v; s.min_value = 0.; s.max_value = 1.; s.description = desc
    getattr(m.properties.inputs, s.identifier).value = v; return g.nodes['Group Input'].outputs[nome]
def poe(m, nome, v): getattr(m.properties.inputs, next(i for i in m.node_group.interface.items_tree if i.name == nome).identifier).value = v
def conta(g, op, a, b):
    n = g.nodes.new('ShaderNodeMath'); n.operation = op
    for s, v in zip(n.inputs, (a, b)):
        if isinstance(v, bpy.types.NodeSocket): g.links.new(v, s)
        else: s.default_value = v
    return n.outputs[0]
def grava(f, nota):
    (bpy.data.texts.get('Anexo') or bpy.data.texts.new('Anexo')).write('\n\nRanhura da correia (2027-01-01): ' + nota + '\n')
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=R + f + '.blend', compress=True, relative_remap=False); print('ok', f)

f = 'extrusor/bear_carro_x'; bpy.ops.wm.open_mainfile(filepath=R + f + '.blend'); m = bpy.data.objects['Bear - Carro X'].modifiers['Carro X Bear - Prisão da correia']; g = m.node_group
s = soq(m, 'Folga por baixo, entre dentes (mm)', .15, 'Entre a correia e as cristas da ranhura'); k = g.nodes['Math.003'].inputs[1]; assert abs(k.default_value - .27) < 1e-4
g.links.new(conta(g, 'ADD', s, .25), k); poe(m, 'Folga no dorso (mm)', .15); poe(m, 'Altura da ranhura dupla (mm)', 2.34)
grava(f, '0,15 mm no dorso (era 0,10), entre dentes (era 0,02) e na ranhura dupla (2,34 de altura, era 2,24). Vales dos dentes iguais, 1,2 mm.')

f = 'eixo_y/tensor_correia_y'; bpy.ops.wm.open_mainfile(filepath=R + f + '.blend'); m = bpy.data.objects['Tensor da correia Y'].modifiers['Tensor Y - Prisão da correia']; g = m.node_group; N = g.nodes
s = soq(m, 'Baixar o fundo da ranhura (mm)', .05, 'Abre a ranhura também para baixo, para a correia ficar ao meio'); poe(m, 'Altura da ranhura (mm)', 2.34)
ms = [n for n in N if n.type == 'MATH' and not n.inputs[0].is_linked and abs(n.inputs[0].default_value - 32.985) < 2e-3]; assert len(ms) == 2, len(ms)
b = conta(g, 'SUBTRACT', 32.985, s)
for n in ms: g.links.new(b, n.inputs[0])
g.links.new(conta(g, 'ADD', s, 3.), N['Math.007'].inputs[0])                       # a face de cima desce 3 - altura + o que baixa o fundo
c = N.new('ShaderNodeMath'); c.operation = 'COMPARE'; g.links.new(N['Math.001'].outputs[0], c.inputs[0]); c.inputs[1].default_value = 32.985; c.inputs[2].default_value = .03
baixo = conta(g, 'MULTIPLY', conta(g, 'MULTIPLY', c.outputs[0], N['Math.005'].outputs[0]), s)
g.links.new(conta(g, 'ADD', N['Math.008'].outputs[0], baixo), N['Combine XYZ'].inputs['Z'])
grava(f, '0,15 mm por lado (2,34 de altura, era 2,24), aberta 0,05 para cima e 0,05 para baixo.')
