"""Põe um filete de 1 mm na entrada de todos os furos de 2 mm onde um parafuso Bossard para plástico rosca, para o parafuso se guiar sozinho (Ricardo, 2026-12-30).
Cada peça recebe um último modificador "Filetes Bossard", com a posição da boca de cada furo como entrada. O corte vem de um só grupo de nós, em biblioteca.blend. As malhas e os outros modificadores ficam intactos.
Correr em segundo plano: python filetes_bossard.py <pasta blender>. Pode repetir-se: refaz os modificadores."""
import bpy, sys, math
P = sys.argv[-1].rstrip('/') + '/'
CORTE = 'Filete de entrada Bossard'
bpy.context.preferences.filepaths.save_version = 0
def abre(f): bpy.ops.wm.open_mainfile(filepath=P + f)
def grava(): bpy.ops.wm.save_mainfile(compress=True)
def nos(g):
    def n(t, **k):
        x = g.nodes.new(t)
        for a, v in k.items(): setattr(x, a, v)
        return x
    def m(op, a, b=None):
        x = n('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: g.links.new(v, x.inputs[i])
        return x.outputs[0]
    return n, m, g.links.new
def sock(g, nome, t, io='INPUT', v=None, painel=None, mn=None, mx=None, d=''):
    s = g.interface.new_socket(name=nome, in_out=io, socket_type=t, parent=painel, description=d)
    if mn is not None: s.min_value = mn
    if mx is not None: s.max_value = mx
    if v is not None: s.default_value = v
    return s
def arruma(g):                                   # colunas por profundidade, da esquerda para a direita
    prof = {}
    def p(x):
        if x.name not in prof: prof[x.name] = 0; prof[x.name] = 1 + max([p(l.from_node) for i in x.inputs for l in i.links] or [-1])
        return prof[x.name]
    col = {}
    for x in g.nodes: k = p(x); x.location = (k * 200, -170 * col.get(k, 0)); col[k] = col.get(k, 0) + 1
def grupo_corte():
    g = bpy.data.node_groups.get(CORTE)
    if g: g.nodes.clear(); g.interface.clear()
    else: g = bpy.data.node_groups.new(CORTE, 'GeometryNodeTree')
    g.use_fake_user = True
    sock(g, 'Entrada (mm)', 'NodeSocketVector', d='Centro da boca do furo, na face onde a rosca começa')
    sock(g, 'Direção', 'NodeSocketVector', v=(0, 0, 1), d='Para onde o parafuso entra')
    sock(g, 'Filete (mm)', 'NodeSocketFloat', v=1.0, mn=.05, mx=3)
    sock(g, 'Furo (mm)', 'NodeSocketFloat', v=2.0, mn=.5, mx=10, d='Diâmetro do furo da rosca')
    sock(g, 'Material', 'NodeSocketMaterial')
    sock(g, 'Corte', 'NodeSocketGeometry', 'OUTPUT')
    n, m, L = nos(g); e = n('NodeGroupInput'); o = e.outputs
    # cilindro de 64 lados com 19 anéis: um fora da peça, 17 no quarto de volta (16 divisões) e um já dentro do furo. O último anel do filete entra 0,05 mm no furo, para o corte não ficar rente à parede
    c = n('GeometryNodeMeshCylinder', fill_type='NGON'); c.inputs['Vertices'].default_value = 64; c.inputs['Side Segments'].default_value = 18; c.inputs['Radius'].default_value = 1; c.inputs['Depth'].default_value = 18
    pos = n('GeometryNodeInputPosition'); s = n('ShaderNodeSeparateXYZ'); L(pos.outputs[0], s.inputs[0])
    k = m('ROUND', m('ADD', s.outputs[2], 9.0)); a = m('MULTIPLY', m('SUBTRACT', m('MINIMUM', m('MAXIMUM', k, 1), 17), 1), math.pi / 32)
    r1 = m('DIVIDE', o['Furo (mm)'], 2)
    fora, fim = m('LESS_THAN', k, .5), m('GREATER_THAN', k, 17.5)
    raio = m('SUBTRACT', m('ADD', r1, m('MULTIPLY', o['Filete (mm)'], m('SUBTRACT', 1, m('SINE', a)))), m('ADD', m('MULTIPLY', fim, .05), m('MULTIPLY', m('GREATER_THAN', k, 16.5), .05)))
    z = m('ADD', m('MULTIPLY', o['Filete (mm)'], m('SUBTRACT', 1, m('COSINE', a))), m('MULTIPLY', m('SUBTRACT', fim, fora), .1))
    x = n('ShaderNodeCombineXYZ'); L(m('MULTIPLY', s.outputs[0], raio), x.inputs[0]); L(m('MULTIPLY', s.outputs[1], raio), x.inputs[1]); L(z, x.inputs[2])
    sp = n('GeometryNodeSetPosition'); L(c.outputs['Mesh'], sp.inputs['Geometry']); L(x.outputs[0], sp.inputs['Position'])
    al = n('FunctionNodeAlignRotationToVector', axis='Z'); L(o['Direção'], al.inputs['Vector'])
    t = n('GeometryNodeTransform'); L(sp.outputs[0], t.inputs['Geometry']); L(o['Entrada (mm)'], t.inputs['Translation']); L(al.outputs[0], t.inputs['Rotation'])
    sm = n('GeometryNodeSetMaterial'); L(t.outputs[0], sm.inputs['Geometry']); L(o['Material'], sm.inputs['Material'])
    f = n('NodeGroupOutput'); L(sm.outputs[0], f.inputs[0]); arruma(g)
def filetes(peca, furos, especial=None):         # furos: [(boca, direção)] em coordenadas da peça; especial: {n.º do furo: (filete, porquê)}
    ob = bpy.data.objects[peca]; N = 'Filetes Bossard'; especial = especial or {}
    for x in [x for x in ob.modifiers if x.name == N]: ob.modifiers.remove(x)
    mat = [x for x in ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.materials if x][0].original
    nome = N + ' - ' + peca; g = bpy.data.node_groups.get(nome)
    if g: bpy.data.node_groups.remove(g)
    g = bpy.data.node_groups.new(nome, 'GeometryNodeTree'); g.is_modifier = True
    corte = bpy.data.node_groups.get((CORTE, '//biblioteca.blend'))
    if not corte:
        with bpy.data.libraries.load(P + 'biblioteca.blend', link=True, relative=True) as (a, b): b.node_groups = [CORTE]
        corte = b.node_groups[0]
    sock(g, 'Peça', 'NodeSocketGeometry', 'OUTPUT'); sock(g, 'Peça', 'NodeSocketGeometry')
    sock(g, 'Fazer os filetes', 'NodeSocketBool', v=True); sock(g, 'Filete na entrada (mm)', 'NodeSocketFloat', v=1.0, mn=.05, mx=3)
    sock(g, 'Furo da rosca (mm)', 'NodeSocketFloat', v=2.0, mn=.5, mx=10, d='Tem de ser igual ao furo feito na peça')
    for i, (r, d) in especial.items(): sock(g, 'Filete do furo %d (mm)' % i, 'NodeSocketFloat', v=r, mn=.05, mx=3, d=d)
    pn = g.interface.new_panel('Boca dos furos (mudar se os furos mudarem)', default_closed=True)
    for i, (b, d) in enumerate(furos, 1): sock(g, 'Furo %d' % i, 'NodeSocketVector', v=b, painel=pn)
    n, m, L = nos(g); e = n('NodeGroupInput'); o = e.outputs; bo = n('GeometryNodeMeshBoolean', operation='DIFFERENCE', solver='MANIFOLD'); L(o['Peça'], bo.inputs[0])
    for i, (b, d) in enumerate(furos, 1):
        q = n('GeometryNodeGroup', node_tree=corte, label='Furo %d' % i); q.inputs['Direção'].default_value = d; q.inputs['Material'].default_value = mat
        L(o['Furo %d' % i], q.inputs['Entrada (mm)']); L(o['Furo da rosca (mm)'], q.inputs['Furo (mm)'])
        L(o['Filete do furo %d (mm)' % i] if i in especial else o['Filete na entrada (mm)'], q.inputs['Filete (mm)']); L(q.outputs[0], bo.inputs[1])
    sw = n('GeometryNodeSwitch', input_type='GEOMETRY'); L(o['Fazer os filetes'], sw.inputs[0]); L(o['Peça'], sw.inputs[1]); L(bo.outputs[0], sw.inputs[2])
    sm = n('GeometryNodeSetMaterial'); L(sw.outputs[0], sm.inputs['Geometry']); sm.inputs['Material'].default_value = mat
    f = n('NodeGroupOutput'); L(sm.outputs[0], f.inputs[0]); arruma(g)
    x = ob.modifiers.new(N, 'NODES'); x.node_group = g; x.show_expanded = False
    bpy.context.view_layer.update(); print('#', peca, len(furos), 'furos', flush=True)
S = math.sqrt(1 - .54464 ** 2); X, _X, Z, Y = (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 1, 0)
APERTO = [((0, 8.9, 49.95), _X), ((0, 48.9, 49.95), _X), ((0, 9.9, 109.95), _X), ((0, 9.9, 169.95), _X)]
MKS = [((-10.9, y, z), X) for z in (141.95, 6.95) for y in (90.4, 14.4)]
MOSFET = [((-6.9, y, z), X) for y in (13.669, 77.469) for z in (158.96, 196.96)]
TAMPA = [((-55.6, 5.8, 199.706), X), ((-55.6, 89.7, 159.606), X), ((-55.6, 5.8, 5.8), X)]
LRS = [((-52.95, 42.5, -1.4), Z), ((-52.95, 2.5, -1.4), Z), ((7.15, 41.5, -1.4), Z), ((67.15, 41.5, -1.4), Z)]
T230 = [((121.55, 60.5, 10), X), ((121.55, 100.5, 10), X)]
TUDO = {
 'caixa_mks.blend': [('Caixa MKS - Base', APERTO + MKS + MOSFET + TAMPA + [((-27.4, 102, 17.5), Z)], {16: (.58, 'Parafuso do tubo de PTFE: a rosca começa dentro da passagem de 3,2 mm, não cabe mais')})],
 'suporte_fonte_anet.blend': [('P3STEEL-Frame_Fonte', [((120.02, y, z), X) for y, z in ((60.5, 95), (21.5, 155.1), (21.5, 215.1))])],
 'suporte_fonte_lrs350.blend': [('Suporte da fonte LRS-350', LRS), ('Suporte da fonte LRS-350 (moldura)', LRS)],
 'tampa_230v.blend': [('Tampa 230 V - Anet A8 (peça)', T230), ('Tampa 230 V - LRS-350 (peça)', T230)],
 'eixo_x_extrusor.blend': [('x_end_motor', [((8.6368, 17.389, -5.9954), Z), ((21.3648, 4.661, -5.9954), Z), ((24.5107, 21.4827, 6.1), (-.54464, -S, 0)), ((24.5107, 21.4827, 40.1), (-.54464, -S, 0))]),
                           ('x_end_idler', [((6.3643, 6.3658, -2.1871), Z), ((-6.3637, -6.3622, -2.1871), Z), ((-9.5096, 10.4595, 9.9083), (.54464, -S, 0)), ((-9.5096, 10.4595, 43.9083), (.54464, -S, 0))])],
 'fins_de_curso.blend': [('Clipe do fim de curso X', [((-139.3, -10.8, 219.7), (0, -1, 0))]), ('Suporte do fim de curso Y (lado direito)', [((90, 29.2, 7), (0, 0, -1)), ((90, 48.2, 7), (0, 0, -1)), ((126.45, 13, 4.3), _X), ((126.45, 33, 4.3), _X)])],
 'eixo_y.blend': [('Suporte impresso do rolo Y', [((-6.3, -208.5, 23.39), Y), ((6.3, -208.5, 23.39), Y)])]}
if __name__ == '__main__':
    abre('biblioteca.blend'); grupo_corte(); grava()
    for f, L in TUDO.items():
        abre(f)
        for x in L: filetes(*x)
        grava()
