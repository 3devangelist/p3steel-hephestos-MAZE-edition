"""Folgas de encaixe de 0,15 a 0,2 mm por lado, onde Ricardo não deu medida (Ricardo, 2027-01-01, 22:33).
Uso: python folgas_encaixes.py PASTA_BLENDER   (grava quatro peças e o eixo_x_extrusor.blend; só muda o que está na lista abaixo)
- suporte_lm8uu_y_plastico: o berço volta à altura do rolamento (Subida 0) e fica com 0,2 mm à volta do LM8UU. Estava 0,4 mm metido nele.
- x_end_motor, x_end_idler: varões 0,15 (furo 8,3 em vez de 8,154), rolamento do Z 0,2 (15,4 em vez de 15,13), porca M3 0,15 (5,8 em vez de 5,7);
  furos dos varões 0,151 mm mais abaixo, no eixo dos varões; x_end_idler no sítio simétrico do x_end_motor (estava 0,185 mm em X e 0,079 em Y ao lado do fuso e do varão).
- batente_y: abertura por cima do varão com 8,4 mm (eram 6,7, o varão de 8 não entrava)."""
import bpy, sys, os, math
R = os.path.abspath(sys.argv[1]) + '/pecas/'
def abre(f): bpy.ops.wm.open_mainfile(filepath=R + f + '.blend')
def grava(f, nota):
    t = bpy.data.texts.get('Anexo') or bpy.data.texts.new('Anexo'); t.write('\n\nFolgas de encaixe (2027-01-01, pedido do Ricardo): ' + nota + '\n')
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=R + f + '.blend', compress=True, relative_remap=False); print('ok', f)
def soquete(g, nome, v, desc, lo=0., hi=1.):
    if any(i.name == nome for i in g.interface.items_tree): sys.exit('Já está feito: ' + nome)
    s = g.interface.new_socket(nome, in_out='INPUT', socket_type='NodeSocketFloat'); s.default_value = v; s.min_value = lo; s.max_value = hi; s.description = desc; return s
def poe(m, nome, v):
    s = next(i for i in m.node_group.interface.items_tree if i.name == nome and i.in_out == 'INPUT'); getattr(m.properties.inputs, s.identifier).value = v
def conta(g, op, a, b):
    m = g.nodes.new('ShaderNodeMath'); m.operation = op
    for s, v in zip(m.inputs, (a, b)):
        if isinstance(v, bpy.types.NodeSocket): g.links.new(v, s)
        else: s.default_value = v
    return m.outputs[0]
def xyz(g, x=0., y=0., z=0.):
    n = g.nodes.new('ShaderNodeCombineXYZ')
    for s, v in zip(n.inputs, (x, y, z)):
        if isinstance(v, bpy.types.NodeSocket): g.links.new(v, s)
        else: s.default_value = v
    return n.outputs[0]
def poe_em(g, geo, t, rot=(0, 0, 0)):
    n = g.nodes.new('GeometryNodeTransform'); g.links.new(geo, n.inputs['Geometry']); n.inputs['Rotation'].default_value = rot
    if isinstance(t, bpy.types.NodeSocket): g.links.new(t, n.inputs['Translation'])
    else: n.inputs['Translation'].default_value = t
    return n.outputs[0]

def lm8uu():
    f = 'eixo_y/suporte_lm8uu_y_plastico'; abre(f); m = bpy.data.objects['Suporte plástico LM8UU Y'].modifiers[0]; g = m.node_group; gi = g.nodes['Group Input']
    n = 'Folga ao rolamento (mm)'; soquete(g, n, .2, 'Por lado, entre o berço e o LM8UU de 15 mm'); poe(m, n, .2); poe(m, 'Subida do berço (mm)', 0.)
    fo = gi.outputs[n]; r = conta(g, 'ADD', fo, 7.5)
    c = g.nodes.new('GeometryNodeMeshCylinder'); c.label = 'Berço do rolamento'; c.inputs['Vertices'].default_value = 128; g.links.new(r, c.inputs['Radius']); c.inputs['Depth'].default_value = 60.
    cu = g.nodes.new('GeometryNodeMeshCube'); cu.label = 'Entrada do rolamento'; g.links.new(xyz(g, conta(g, 'MULTIPLY', r, 2.), 60., 20.), cu.inputs['Size'])
    u = g.nodes.new('GeometryNodeMeshBoolean'); u.operation = 'UNION'; u.solver = 'MANIFOLD'
    g.links.new(poe_em(g, c.outputs['Mesh'], (0, 0, 0), (math.pi / 2, 0, 0)), u.inputs['Mesh 2']); g.links.new(poe_em(g, cu.outputs['Mesh'], (0, 0, 10.)), u.inputs['Mesh 2'])
    b = g.nodes['Mesh Boolean.001']; d = g.nodes.new('GeometryNodeMeshBoolean'); d.operation = 'DIFFERENCE'; d.solver = b.solver; d.label = 'Berço com folga'
    g.links.new(g.nodes['Mesh Boolean'].outputs['Mesh'], d.inputs['Mesh 1']); g.links.new(u.outputs['Mesh'], d.inputs['Mesh 2']); g.links.new(d.outputs['Mesh'], b.inputs['Mesh 1'])
    grava(f, '0,2 mm por lado entre o berço e o LM8UU (entrada "Folga ao rolamento"). O berço voltou à altura original; com a subida de 0,4 mm entrava no rolamento.')

def ponta(nome, quadro):
    f = 'eixo_x/' + nome; abre(f); m = bpy.data.objects[nome].modifiers[0]; g = m.node_group
    poe(m, 'Varões: diâmetro do furo (mm)', 8.3); poe(m, 'Rolamento: diâmetro do furo (mm)', 15.4); poe(m, 'Aperto: porca M3 entre faces, com folga (mm)', 5.8)
    n = 'Varões: descer os furos (mm)'; soquete(g, n, .151, 'Põe os furos no eixo dos varões do modelo. 0 = altura da Bear'); poe(m, n, .151)
    gi = g.nodes['Group Input']; t = xyz(g, 0., 0., conta(g, 'MULTIPLY', gi.outputs[n], -1.))
    fr = next(x for x in g.nodes if x.type == 'FRAME' and x.label == quadro); k = 0
    for l in [l for l in g.links if l.from_node.parent == fr and l.to_node.parent != fr and l.from_socket.type == 'GEOMETRY']:
        a, b = l.from_socket, l.to_socket; g.links.remove(l); g.links.new(poe_em(g, a, t), b); k += 1
    assert k, 'sem ligações dos furos'
    print(nome, 'furos dos varões:', k, 'ligações')
    if nome == 'x_end_idler':
        fe = next(x for x in g.nodes if x.type == 'FRAME' and x.label == 'Encaixe do esticador (Bear)'); k = 0   # o encaixe e os M3x35 ficam no eixo do esticador
        for l in [l for l in g.links if l.from_node.parent == fe and l.to_node.label == 'Peça']:
            a, b = l.from_socket, l.to_socket; g.links.remove(l); g.links.new(poe_em(g, a, (0., .123, -.092) if a.node.label in ('Parafuso do esticador', 'Cabeça') else (0., .085, -.137)), b); k += 1
        assert k == 13, k
        g.nodes['Transform Geometry.057'].inputs['Translation'].default_value = (153.775, -15.804, 247.185)
    grava(f, 'varões 8,3 mm (0,15 por lado) e furos 0,151 mm mais abaixo, no eixo dos varões; rolamento do Z 15,4 (0,2 por lado, aperta-se com os dois M3x12); porca M3 5,8 (0,15 por lado).' + (' Peça 0,185 mm em X e 0,079 em Y para o sítio simétrico do x_end_motor, em linha com o fuso e o varão do Z.' if nome == 'x_end_idler' else ''))

def batente():
    f = 'eixo_y/batente_y'; abre(f); V = bpy.data.objects['Y_stoper'].data.vertices; c = XC(V)
    k = [v for v in V if abs(abs(v.co.x - c) - 3.3585) < .01 and abs(v.co.z - 2) < .01]   # só a parede de dentro; a de fora é que segura a ponta do varão
    assert len(k) == 6, 'Já está feito, ou a peça mudou.'
    for v in k: v.co.x = c + math.copysign(4.2, v.co.x - c)
    print('batente', len(k), 'vértices'); grava(f, 'abertura do varão com 8,4 mm (0,2 por lado); tinha 6,7 e o varão de 8 não entrava.')
def XC(V): return (min(v.co.x for v in V) + max(v.co.x for v in V)) / 2
def ferragens():
    """eixo_x_extrusor.blend: parafusos e porcas do x_end_idler acompanham a peça (simétricos dos do x_end_motor)."""
    p = os.path.abspath(sys.argv[1]) + '/eixo_x_extrusor.blend'; bpy.ops.wm.open_mainfile(filepath=p)
    for n in ('X - Bossard 3x10 (porca T8)', 'X - Parafuso M3x12 (aperto do rolamento)', 'X - Porca M3 (aperto do rolamento)'):
        V = bpy.data.objects[n].data.vertices; e = [v for v in V if v.co.x < 0]; d = [v for v in V if v.co.x > 0]
        for v in d:
            w = min(e, key=lambda w: abs(w.co.x + v.co.x) + abs(w.co.y - v.co.y) + abs(w.co.z - v.co.z)); assert abs(w.co.x + v.co.x) < .2 and abs(w.co.y - v.co.y) < .1
            v.co = (-w.co.x, w.co.y, w.co.z)
    for v in bpy.data.objects['X - Parafuso M3x35'].data.vertices: v.co.x -= .185
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=p, compress=True, relative_remap=False); print('ok eixo_x_extrusor')
if __name__ == '__main__':
    lm8uu(); ponta('x_end_motor', 'Furos dos varões (Bear)'); ponta('x_end_idler', 'Furos dos varões (Bear)'); batente(); ferragens()
