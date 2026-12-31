"""Furos de 2 mm para parafusos Bossard onde prendem a ventoinha do hotend e a turbina (Ricardo, 2026-12-31). Já foi corrido; pode repetir-se.
Cada peça recebe o modificador "Furos Bossard dos ventiladores": enche o furo antigo, abre o de 2 mm no eixo do ventilador e o "Filetes Bossard" arredonda a boca.
Uso: python furos_ventiladores.py <pasta blender>, com filetes_bossard.py ao lado."""
import bpy, sys, os
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filetes_bossard as F
P = sys.argv[-1].rstrip('/') + '/'; F.P = P; N = 'Furos Bossard dos ventiladores'
D = Vector((0, .66937, .74293)).normalized(); X = Vector((1, 0, 0))
# peça: [(boca do furo, direção, Ø do enchimento, comprimento do enchimento, fundo do furo, desvio do furo antigo ao novo)], eixos da máquina
def turb(p, t): return Vector(p) + D * t
HF = -19.95
PECAS = {
 'DissEd - Corpo do extrusor': [((HF, -32.75, 189.572), X, 3.8, 7.0, 7.4), ((HF, -32.75, 221.572), X, 3.8, 6.8, 7.4)],
 'DissEd - Tampa do extrusor': [((HF, -64.75, 189.572), X, 3.8, 6.4, 8.0), ((HF, -64.75, 221.572), X, 3.8, 6.6, 7.2), (turb((40.2, -77.22, 179.28), 15), D, 4.1, None, 8, (-.15, .2405, -.2167))],
 'DissEd - Suporte da ventoinha': [(turb((-2.45, -105.72, 204.94), 15), D, 6.8, None, 6)]}
# parafusos: comprimento: [(centro do topo da cabeça, direção)]. A cabeça de 5,5 assenta no furo de 4 mm do ventilador e fica 0,75 mm acima da aresta
C = .75
PARAF = {25: [((-39.95 + 2.5 - C, y, z), X) for y in (-32.75, -64.75) for z in (189.572, 221.572)] + [(turb((40.2, -77.22, 179.28), -C), D)], 20: [(turb((-2.45, -105.72, 204.94), -C), D)]}
def faces(ob, p, d):
    """entrada e saída do plástico, medidas à volta do eixo"""
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); Mi = ob.matrix_world.inverted(); u = d.orthogonal().normalized(); v = d.cross(u); R = []; nn = None
    import math
    for r in (3.4, 3.8):
        for k in range(16):
            a = k * math.pi / 8; q = Mi @ (p + (u * math.cos(a) + v * math.sin(a)) * r - d * 3); dl = (Mi.to_3x3() @ d).normalized(); t = []; o = q
            while 1:
                h = e.ray_cast(o, dl, distance=14)
                if not h[0] or len(t) > 6: break
                t.append((h[1] - q).length - 3); o = h[1] + dl * 1e-3
            if len(t) >= 2: R.append((round(t[0], 3), round(t[1], 3)))
    from collections import Counter
    return [Counter(x[i] for x in R).most_common(1)[0][0] for i in (0, 1)]
def furos(peca, L):
    ob = bpy.data.objects[peca]
    for m in [m for m in ob.modifiers if m.name == N]: ob.modifiers.remove(m)
    nome = N + ' - ' + peca; g = bpy.data.node_groups.get(nome)
    if g: bpy.data.node_groups.remove(g)
    bpy.context.view_layer.update()
    mat = [x for x in ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.materials if x][0].original
    g = bpy.data.node_groups.new(nome, 'GeometryNodeTree'); g.is_modifier = True
    F.sock(g, 'Peça', 'NodeSocketGeometry', 'OUTPUT'); F.sock(g, 'Peça', 'NodeSocketGeometry'); F.sock(g, 'Fazer os furos', 'NodeSocketBool', v=True, d='Desligado, volta ao furo original'); F.sock(g, 'Furo da rosca (mm)', 'NodeSocketFloat', v=2.0, mn=.5, mx=6)
    Mi = ob.matrix_world.inverted(); R3 = Mi.to_3x3(); H = []
    for i, (p, d, dia, comp, fundo, *dv) in enumerate(L, 1):
        p = Vector(p); f = faces(ob, p, d); print('#  faces', peca, i, f, flush=True); p = p + d * f[0]; comp = comp or f[1] - f[0]
        dl = tuple((R3 @ d).normalized()); pl = tuple(Mi @ p); H.append((pl, dl, tuple(Mi @ (p + Vector(dv[0]))) if dv else pl)); pn = g.interface.new_panel('Furo %d' % i, default_closed=True)
        F.sock(g, 'Boca %d' % i, 'NodeSocketVector', v=pl, painel=pn); F.sock(g, 'Enchimento %d: centro' % i, 'NodeSocketVector', v=H[-1][2], painel=pn); F.sock(g, 'Enchimento %d: diâmetro (mm)' % i, 'NodeSocketFloat', v=dia, mn=1, mx=20, painel=pn); F.sock(g, 'Enchimento %d: comprimento (mm)' % i, 'NodeSocketFloat', v=comp, mn=.5, mx=40, painel=pn); F.sock(g, 'Furo %d: fundo (mm)' % i, 'NodeSocketFloat', v=fundo, mn=.5, mx=60, painel=pn)
    n, m, K = F.nos(g); e = n('NodeGroupInput'); o = e.outputs
    def cil(boca, dl, dia, comp, sobra):
        c = n('GeometryNodeMeshCylinder', fill_type='NGON'); c.inputs['Vertices'].default_value = 64; K(m('DIVIDE', dia, 2), c.inputs['Radius']); K(m('ADD', comp, sobra), c.inputs['Depth'])
        z = n('ShaderNodeCombineXYZ'); K(m('DIVIDE', m('SUBTRACT', comp, sobra), 2), z.inputs[2]); t0 = n('GeometryNodeTransform'); K(c.outputs['Mesh'], t0.inputs['Geometry']); K(z.outputs[0], t0.inputs['Translation'])
        al = n('FunctionNodeAlignRotationToVector', axis='Z'); al.inputs['Vector'].default_value = dl; t = n('GeometryNodeTransform'); K(t0.outputs[0], t.inputs['Geometry']); K(boca, t.inputs['Translation']); K(al.outputs[0], t.inputs['Rotation'])
        s = n('GeometryNodeSetMaterial'); K(t.outputs[0], s.inputs['Geometry']); s.inputs['Material'].default_value = mat; return s.outputs[0]
    un = n('GeometryNodeMeshBoolean', operation='UNION', solver='MANIFOLD'); K(o['Peça'], un.inputs[1]); di = n('GeometryNodeMeshBoolean', operation='DIFFERENCE', solver='MANIFOLD'); K(un.outputs[0], di.inputs[0])
    for i, (pl, dl, ce) in enumerate(H, 1):
        K(cil(o['Enchimento %d: centro' % i], dl, o['Enchimento %d: diâmetro (mm)' % i], o['Enchimento %d: comprimento (mm)' % i], 0.), un.inputs[1]); K(cil(o['Boca %d' % i], dl, o['Furo da rosca (mm)'], o['Furo %d: fundo (mm)' % i], 1.), di.inputs[1])
    w = n('GeometryNodeSwitch', input_type='GEOMETRY'); K(o['Fazer os furos'], w.inputs[0]); K(o['Peça'], w.inputs[1]); K(di.outputs[0], w.inputs[2]); q = n('NodeGroupOutput'); K(w.outputs[0], q.inputs[0]); F.arruma(g)
    x = ob.modifiers.new(N, 'NODES'); x.node_group = g; x.show_expanded = False; bpy.context.view_layer.update(); F.filetes(peca, [h[:2] for h in H])
def poe(x, nome, v): i = next(s.identifier for s in x.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT' and s.name == nome); getattr(x.properties.inputs, i).value = v
def nome_paraf(l): return 'Parafuso Bossard 3x%d' % l
if __name__ == '__main__':
    F.abre('biblioteca.blend'); b = bpy.data.objects.get('Parafuso para plástico 3x12 embeber') or bpy.data.objects[nome_paraf(12)]
    for l in PARAF:
        if nome_paraf(l) in bpy.data.objects: continue
        o = b.copy(); o.data = b.data.copy(); o.name = o.data.name = nome_paraf(l); b.users_collection[0].objects.link(o); o.location = (l * 1. - 8, 40, 0); poe(o.modifiers[0], 'Comprimento (mm)', float(l))
    F.grava(); F.abre('eixo_x_extrusor.blend')
    for p, L in PECAS.items(): furos(p, L)
    with bpy.data.libraries.load(P + 'biblioteca.blend', link=True, relative=True) as (a, c): c.objects = [nome_paraf(l) for l in PARAF]
    for l, L in PARAF.items():
        n = 'Extrusor - Bossard 3x%d dos ventiladores' % l; o = bpy.data.objects.get(n)
        if o: bpy.data.objects.remove(o)
        me = bpy.data.meshes.new(n); me.from_pydata([tuple(p) for p, d in L], [], []); a = me.attributes.new('rot', 'FLOAT_VECTOR', 'POINT')
        for i, (p, d) in enumerate(L): a.data[i].vector = (-Vector(d)).to_track_quat('Z', 'Y').to_euler()
        o = bpy.data.objects.new(n, me); bpy.data.collections['Fixação M3 - Extrusor'].objects.link(o); x = o.modifiers.new('Distribuir fixação', 'NODES'); x.node_group = bpy.data.node_groups['Distribuir fixação']
        poe(x, 'Peça da biblioteca', next(q for q in bpy.data.objects if q.library and q.name == nome_paraf(l)))
    t = bpy.data.texts['Anexo']; s = t.as_string().rstrip(); k = 'VENTILADORES COM BOSSARD (31 de dezembro)'
    if k not in s: t.clear(); t.write(s + '\n\n' + k + '\nVentoinha do hotend: quatro 3x25. Entram 6,8 mm no corpo e na tampa do extrusor.\nTurbina 50x50x15: um 3x25 em baixo, na tampa (6 mm de plástico), e um 3x20 em cima, no suporte (só 4 mm de plástico; o motor do extrusor não deixa usar mais comprido).\nParafusos BN 2043, embeber. Furo de 2 mm com filete de 1 mm; os furos antigos ficam cheios. Desligar "Fazer os furos" no modificador volta aos originais.\n')
    t.use_fake_user = True; F.grava()
