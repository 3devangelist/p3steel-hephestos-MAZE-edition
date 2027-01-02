"""Topo do extrusor (Ricardo, 2027-01-02, 10:05, imagem com setas).
- bear_carro_x: sai o rasgo de cima da passagem dos cabos (volta com a entrada "Passagem dos cabos: rasgo por cima"). Os cabos saem pelo lado esquerdo.
- dissed_corpo: chanfro dos dois cantos de cima com 4 mm, igual ao do carro (eram 1,5); face de dentro da orelha direita 2 mm para dentro; a da orelha esquerda recua 0,55 mm até à face de baixo; a aba da direita recua 15,6 mm até à face onde assenta a cabeça do parafuso.
Uso: python topo_extrusor.py PASTA_BLENDER"""
import bpy, sys, os, math
R = os.path.abspath(sys.argv[1]) + '/pecas/extrusor/'
def abre(f): bpy.ops.wm.open_mainfile(filepath=R + f + '.blend')
def grava(f, nota): bpy.data.texts[0].write('\n\nTOPO DO EXTRUSOR (2027-01-02, pedido do Ricardo): ' + nota + '\n'); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=R + f + '.blend', compress=True, relative_remap=False); print('#ok', f)
# ---- carro
abre('bear_carro_x'); m = bpy.data.objects['Bear - Carro X'].modifiers['Carro X Bear - Encaixe DissEd']; g = m.node_group; N, L = g.nodes, g.links; NOME = 'Passagem dos cabos: rasgo por cima'
if any(i.name == NOME for i in g.interface.items_tree): sys.exit('Já está feito.')
s = g.interface.new_socket(NOME, in_out='INPUT', socket_type='NodeSocketBool'); s.default_value = False; s.description = 'Ligado, os cabos sobem por trás do corpo e saem pelo topo do carro'; getattr(m.properties.inputs, s.identifier).value = False
for n in ('Group.014', 'Group.016'):
    l = N[n].outputs[0].links[0]; alvo = l.to_socket; L.remove(l); w = N.new('GeometryNodeSwitch'); w.input_type = 'GEOMETRY'; w.label = 'Rasgo por cima'
    L.new(N['Group Input'].outputs[NOME], w.inputs['Switch']); L.new(N[n].outputs[0], w.inputs['True']); L.new(w.outputs[0], alvo)
grava('bear_carro_x', 'sem o rasgo de cima. Os cabos do hotend saem pelo lado esquerdo, à altura Z 225 a 230.')
# ---- corpo
abre('dissed_corpo'); o = bpy.data.objects['DissEd - Corpo do extrusor']; NM = 'Topo: faces e chanfros'; g = bpy.data.node_groups.new(NM, 'GeometryNodeTree'); g.is_modifier = True; N, L = g.nodes, g.links; S = g.interface.new_socket
S('Peça', in_out='OUTPUT', socket_type='NodeSocketGeometry'); S('Peça', in_out='INPUT', socket_type='NodeSocketGeometry')
for n, v, a, b, d in (('Chanfro dos cantos (mm)', 4., .1, 5., 'A 45°, igual ao do carro'), ('Orelha direita: crescer para dentro (mm)', 2., .01, 5., 'Face virada para o outro parafuso'), ('Aba da direita: face da frente, Y (mm)', -43.65, -60., -43.65, 'À face da orelha do parafuso')):
    i = S(n, in_out='INPUT', socket_type='NodeSocketFloat'); i.default_value, i.min_value, i.max_value, i.description = v, a, b, d
gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput'); G = {x.name: x for x in gi.outputs}; r2 = math.sqrt(2)
def ma(op, *v):
    n = N.new('ShaderNodeMath'); n.operation = op
    for s, x in zip(n.inputs, v):
        if isinstance(x, (int, float)): s.default_value = x
        else: L.new(x, s)
    return n.outputs[0]
def xyz(*v):
    n = N.new('ShaderNodeCombineXYZ')
    for s, x in zip(n.inputs, v):
        if isinstance(x, (int, float)): s.default_value = x
        else: L.new(x, s)
    return n.outputs[0]
def caixa(nome, tam, pos, rot=0.):
    c = N.new('GeometryNodeMeshCube'); c.label = nome; L.new(tam, c.inputs['Size']); t = N.new('GeometryNodeTransform'); t.inputs['Rotation'].default_value = (0, rot, 0); L.new(c.outputs['Mesh'], t.inputs[0]); L.new(pos, t.inputs['Translation'])
    p = N.new('GeometryNodeTransform'); p.label = 'Eixos da máquina para a peça'; p.inputs['Rotation'].default_value = (-math.pi / 2, 0, 0); p.inputs['Translation'].default_value = [-o.matrix_world.translation.x, -o.matrix_world.translation.z, o.matrix_world.translation.y]; L.new(t.outputs[0], p.inputs[0]); return p.outputs[0]
def boo(op, a, bs, nome):
    b = N.new('GeometryNodeMeshBoolean'); b.operation = op; b.solver = 'MANIFOLD'; b.label = nome; alvo = b.inputs['Mesh 1'] if op == 'DIFFERENCE' else b.inputs['Mesh 2']
    L.new(a, alvo)
    for x in bs: L.new(x, b.inputs['Mesh 2'])
    return b.outputs['Mesh']
E_, DI, F, T, Y0, Y1 = -22.447, 27.795, 275.0, 287.165, -43.652, -28.747; k = G['Orelha direita: crescer para dentro (mm)']
u = boo('UNION', G['Peça'], [caixa('Orelha direita, mais larga', xyz(ma('ADD', k, 1.), Y1 - Y0, T - F), xyz(ma('MULTIPLY_ADD', k, -.5, 21.05), (Y0 + Y1) / 2, (T + F) / 2))], 'Crescer')
c = G['Chanfro dos cantos (mm)']; h = 20.; C = []
for nome, x, s in (('esquerdo', E_, -1), ('direito', DI, 1)):
    d = ma('MULTIPLY_ADD', c, -.5, h / 2 / r2); C.append(caixa('Chanfro ' + nome, xyz(h * 2, 40., h), xyz(ma('MULTIPLY_ADD', d, float(s), x), -36., ma('ADD', d, T)), s * math.pi / 4))
fy = G['Aba da direita: face da frente, Y (mm)']
C.append(caixa('Aba da direita', xyz(30., 30., 30.), xyz(23., ma('SUBTRACT', fy, 15.), 275.))); C.append(caixa('Orelha esquerda, à face de baixo', xyz(2., 10., 20.), xyz(-10., -32., 285.37)))
m2 = boo('DIFFERENCE', u, C, 'Cortar'); L.new(m2, go.inputs[0])
for i, n in enumerate(N): n.location = (i % 5 * 220, -(i // 5) * 240)
md = o.modifiers.new(NM, 'NODES'); md.node_group = g; nomes = [x.name for x in o.modifiers]; o.modifiers.move(len(nomes) - 1, nomes.index('Material de impressão'))
grava('dissed_corpo', 'chanfros de cima com 4 mm, orelha direita 2 mm mais larga, orelha esquerda à face da parte de baixo e aba da direita recuada até à face do parafuso. Medidas no modificador "' + NM + '".')
