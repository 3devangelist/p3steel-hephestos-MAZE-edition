"""Tampa dos 230 V: fusos iguais aos do suporte da fonte e passa-fios sem aba, à justa no rasgo (Ricardo, 2026-12-31). Já foi corrido; pode repetir-se.
Uso: python tampa_rasgos.py <pasta blender>, com filetes_bossard.py ao lado. As malhas antigas ficam por baixo dos modificadores."""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filetes_bossard as F
P = sys.argv[-1].rstrip('/') + '/'
def poe(x, nome, v): i = next(s.identifier for s in x.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT' and s.name == nome); getattr(x.properties.inputs, i).value = v
def passa_fios(mat):
    N = 'Passa-fios do rasgo'; g = bpy.data.node_groups.get(N)
    if g: bpy.data.node_groups.remove(g)
    g = bpy.data.node_groups.new(N, 'GeometryNodeTree'); g.is_modifier = True; f = lambda n, v, d='', mn=0, mx=60: F.sock(g, n, 'NodeSocketFloat', v=v, mn=mn, mx=mx, d=d)
    F.sock(g, 'Peça', 'NodeSocketGeometry', 'OUTPUT'); F.sock(g, 'Peça', 'NodeSocketGeometry')
    f('Rasgo: comprimento (mm)', 16.); f('Rasgo: altura (mm)', 8.); f('Folga por lado (mm)', .05, 'À justa. Aumentar se não entrar, diminuir se cair', -.3, 1); f('Espessura (mm)', 2.8, 'A chapa tem 3 mm'); f('Chanfro da ponta (mm)', .6, 'Para entrar melhor no rasgo', .05, 2)
    f('Abertura: comprimento (mm)', 12.8); f('Abertura: altura (mm)', 5.4); f('Quebra da aresta da abertura (mm)', .25, 'Dos dois lados, para não cortar o cabo', .02, 1)
    n, m, K = F.nos(g); o = n('NodeGroupInput').outputs
    def fatia(c, h, z):
        q = n('GeometryNodeCurvePrimitiveQuadrilateral'); K(h, q.inputs['Width']); K(c, q.inputs['Height']); fi = n('GeometryNodeFilletCurve'); K(q.outputs[0], fi.inputs['Curve']); 
        try: fi.inputs['Mode'].default_value = 'Poly'
        except Exception: fi.mode = 'POLY'
        fi.inputs['Count'].default_value = 24; K(m('SUBTRACT', m('DIVIDE', h, 2), .01), fi.inputs['Radius']); fl = n('GeometryNodeFillCurve'); K(fi.outputs[0], fl.inputs[0]); t = n('GeometryNodeTransform'); K(fl.outputs[0], t.inputs['Geometry']); v = n('ShaderNodeCombineXYZ')
        if isinstance(z, (int, float)): v.inputs[2].default_value = z
        else: K(z, v.inputs[2])
        K(v.outputs[0], t.inputs['Translation']); return t.outputs[0]
    def casca(*fs):
        j = n('GeometryNodeJoinGeometry'); [K(x, j.inputs[0]) for x in fs]; h = n('GeometryNodeConvexHull'); K(j.outputs[0], h.inputs[0]); return h.outputs[0]
    fo = m('MULTIPLY', o['Folga por lado (mm)'], 2); C, H, E, ch = m('SUBTRACT', o['Rasgo: comprimento (mm)'], fo), m('SUBTRACT', o['Rasgo: altura (mm)'], fo), o['Espessura (mm)'], o['Chanfro da ponta (mm)']; c2 = m('MULTIPLY', ch, 2)
    fora = casca(fatia(C, H, 0.), fatia(C, H, m('SUBTRACT', E, ch)), fatia(m('SUBTRACT', C, c2), m('SUBTRACT', H, c2), E))
    a, b, k = o['Abertura: comprimento (mm)'], o['Abertura: altura (mm)'], o['Quebra da aresta da abertura (mm)']; k4 = m('MULTIPLY', k, 4); A2, B2 = m('ADD', a, k4), m('ADD', b, k4)
    d = n('GeometryNodeMeshBoolean', operation='DIFFERENCE', solver='MANIFOLD'); K(fora, d.inputs[0])
    K(casca(fatia(a, b, -1.), fatia(a, b, m('ADD', E, 1))), d.inputs[1]); K(casca(fatia(A2, B2, m('MULTIPLY', k, -1)), fatia(a, b, k)), d.inputs[1]); K(casca(fatia(a, b, m('SUBTRACT', E, k)), fatia(A2, B2, m('ADD', E, k))), d.inputs[1])
    s = n('GeometryNodeSetMaterial'); K(d.outputs[0], s.inputs['Geometry']); s.inputs['Material'].default_value = mat; q = n('NodeGroupOutput'); K(s.outputs[0], q.inputs[0]); F.arruma(g); return g
if __name__ == '__main__':
    F.P = P; F.abre('tampa_230v.blend'); D = bpy.data; mat = next(x for x in D.materials if x.name == 'PEÇAS IMPRESSAS'); G = D.node_groups.get('Fuso do rasgo')
    if not G:
        with D.libraries.load(P + 'estrutura.blend', link=False) as (a, b): b.node_groups = ['Fuso do rasgo']
        G = b.node_groups[0]; G.name = 'Fuso do rasgo'
        for x in G.nodes:
            if x.bl_idname == 'GeometryNodeFilletCurve': x.inputs['Count'].default_value = max(x.inputs['Count'].default_value, 16)
    pf = passa_fios(mat)
    for o in D.objects:
        if o.library or 'Fuso do rasgo' not in o.name and 'Passa-fios' not in o.name: continue
        [o.modifiers.remove(x) for x in list(o.modifiers)]; fu = 'Fuso' in o.name; x = o.modifiers.new('Fuso do rasgo' if fu else 'Passa-fios do rasgo', 'NODES'); x.node_group = G if fu else pf
        if fu:
            for k, v in (('Comprimento', 19.6), ('Largura', 11.6), ('Espessura da aba', 3.), ('Chanfro', 1.8), ('Furo M3', 3.4), ('Folga no rasgo', .2), ('Encaixe no rasgo', 2.8)): poe(x, k, v)
    t = D.texts['Anexo']; s = t.as_string().rstrip(); a = 'fusos e passa-fios com a aba na mesa.'
    if a in s: s = s.replace(a, 'fusos com a aba na mesa; passa-fios com a ponta chanfrada para cima.')
    k = 'RASGOS (Ricardo, 31 de dezembro)'
    if k not in s: s += '\n\n' + k + '\n- Fusos: mesmo desenho e chanfro dos do suporte da fonte, com 2,8 mm de encaixe.\n- Passa-fios: sem aba, só o anel no rasgo, com chanfro de 0,6 mm na ponta. Mete-se por dentro da máquina, antes dos fios, e segura-se pelo aperto: 0,05 mm de folga por lado. Depois de montada, a tampa não o deixa sair para fora. Se cair ou não entrar, mudar a folga no modificador.\n'
    t.clear(); t.write(s); t.use_fake_user = True; F.grava()
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    import bmesh
    for o in D.objects:
        if o.library or 'Fuso do rasgo' not in o.name and 'Passa-fios' not in o.name: continue
        e = o.evaluated_get(dg); b = bmesh.new(); b.from_mesh(e.data); W = [o.matrix_world @ v.co for v in b.verts]
        print('#', o.name, 'abertas', sum(len(q.link_faces) != 2 for q in b.edges), 'vol', round(b.calc_volume(), 1), [(round(min(w[i] for w in W), 2), round(max(w[i] for w in W), 2)) for i in range(3)], [q and q.name for q in e.data.materials])
