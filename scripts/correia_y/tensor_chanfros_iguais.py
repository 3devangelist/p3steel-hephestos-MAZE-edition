"""Tensor da correia do Y: todos os chanfros com a mesma medida, a do braço (3 mm). Ricardo, 2027-01-01, 22:32.
Corta as arestas da face de baixo da chapa e os quatro cantos (tinham 1,25 mm). Sem cortadores soltos: os cubos nascem nos nós.
Uso: python tensor_chanfros_iguais.py tensor_correia_y.blend   (grava no mesmo ficheiro)"""
import bpy, sys, os
from mathutils import Vector as V, Matrix
f = os.path.abspath(sys.argv[1]); bpy.ops.wm.open_mainfile(filepath=f); NOME = 'Tensor Y - Chanfros iguais'
o = bpy.data.objects['Tensor da correia Y']
if NOME in o.modifiers: sys.exit('Já está feito.')
X0, X1, Y0, Y1, ZT, ZB = -29., 5., -22., 5., -1.15, 0.  # ZB é lido na malha
d = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
ZB = max(v.co.z for v in d.vertices if v.co.x > 4.9); X0 = min(v.co.x for v in d.vertices); X1 = max(v.co.x for v in d.vertices); Y0 = min(v.co.y for v in d.vertices); Y1 = max(v.co.y for v in d.vertices)
print('#limites', X0, X1, Y0, Y1, ZB)
g = bpy.data.node_groups.new(NOME, 'GeometryNodeTree'); g.is_modifier = True; S = g.interface.new_socket
S('Peça', in_out='OUTPUT', socket_type='NodeSocketGeometry'); S('Peça', in_out='INPUT', socket_type='NodeSocketGeometry')
i = S('Chanfro (mm)', in_out='INPUT', socket_type='NodeSocketFloat'); i.default_value, i.min_value, i.max_value = 3., .1, 3.; i.description = 'A 45°, igual ao do braço: arestas da face de baixo e cantos da chapa'
N, L = g.nodes, g.links; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput'); b = N.new('GeometryNodeMeshBoolean'); b.operation = 'DIFFERENCE'; b.solver = 'MANIFOLD'; L.new(gi.outputs[0], b.inputs['Mesh 1'])
xm, ym = (X0 + X1) / 2, (Y0 + Y1) / 2; r = 2 ** -.5
# nome, aresta, normal para fora, direção para dentro/para cima, comprimento da aresta, até onde sobe
C = [('frente', V((xm, Y1, ZB)), V((0, r, r)), V((0, -r, r)), 60, 4.9), ('esquerda', V((X0, ym, ZB)), V((-r, 0, r)), V((r, 0, r)), 50, 3.5), ('direita', V((X1, ym, ZB)), V((r, 0, r)), V((-r, 0, r)), 50, 3.5)]
for sx, x in ((-1, X0), (1, X1)):
    for sy, y in ((-1, Y0), (1, Y1)): C.append(('canto', V((x, y, 2.)), V((sx * r, sy * r, 0)), V((-sx * r, sy * r, 0)), 12, 7.))
for nome, e, n, t, comp, sobe in C:
    desce = 7. if nome == 'canto' else 12.; a = t.cross(n)
    c = N.new('GeometryNodeMeshCube'); c.label = 'Chanfro, ' + nome; c.inputs['Size'].default_value = (comp, sobe + desce, 10.)
    m = N.new('ShaderNodeVectorMath'); m.operation = 'SCALE'; m.inputs[0].default_value = -n * r; L.new(gi.outputs[1], m.inputs['Scale'])
    s = N.new('ShaderNodeVectorMath'); s.operation = 'ADD'; s.inputs[1].default_value = e + n * 5 + t * (sobe - desce) / 2; L.new(m.outputs[0], s.inputs[0])
    q = N.new('GeometryNodeTransform'); q.inputs['Rotation'].default_value = Matrix((a, t, n)).transposed().to_euler(); L.new(c.outputs[0], q.inputs['Geometry']); L.new(s.outputs[0], q.inputs['Translation']); L.new(q.outputs[0], b.inputs['Mesh 2'])
mt = N.new('GeometryNodeSetMaterial'); mt.inputs['Material'].default_value = bpy.data.materials['PEÇAS IMPRESSAS']; L.new(b.outputs[0], mt.inputs[0])
h = N.new('GeometryNodeSetShadeSmooth'); h.inputs['Shade Smooth'].default_value = False; L.new(mt.outputs[0], h.inputs[0]); L.new(h.outputs[0], go.inputs[0])
for k, n in enumerate(N): n.location = (k % 4 * 220, -(k // 4) * 220)
o.modifiers.new(NOME, 'NODES').node_group = g
bpy.data.texts[0].write('\nCHANFROS IGUAIS (2027-01-01, 22:32, pedido do Ricardo): arestas de baixo e cantos da chapa a 3 mm, como no braço. Uma só medida, no modificador "' + NOME + '".\n')
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f, compress=True, relative_remap=False); print('#ok')
