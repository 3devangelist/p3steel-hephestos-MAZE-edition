"""Pontas do X (x_end_motor e x_end_idler): batente do rolamento do Z unido ao corpo, com o rasgo do aperto a continuar por ele, e anel da porca T8 com 6 mm.
Correr com eixo_x_extrusor.blend aberto. Não grava. Pode repetir-se. Malhas originais intactas."""
import bpy, math
g = bpy.data.node_groups['Extremo do X (x_end)']
MOT, IDL = bpy.data.objects['x_end_motor'], bpy.data.objects['x_end_idler']
NOVAS = (('Batentes: largura do rasgo (mm)', 1.0, 'Igual ao rasgo do aperto no corpo'),
 ('Batentes: direção do rasgo', math.radians(-57), 'Do centro do rolamento para fora, vista de cima; a mesma do rasgo do aperto'),
 ('Porca T8: altura do anel (mm)', 6.0, 'Só com Bossard. Tira-se por baixo; a face da porca não muda'))
def por(o, nome, v):
    e = o.modifiers['Extremo do X'].properties.inputs
    for i in g.interface.items_tree:
        if i.name == nome: getattr(e, i.identifier).value = v
if NOVAS[0][0] not in [i.name for i in g.interface.items_tree]:
    N, L = g.nodes, g.links; antes = set(N)
    for nm, v, d in NOVAS:
        s = g.interface.new_socket(nm, in_out='INPUT', socket_type='NodeSocketFloat'); s.default_value = v; s.description = d
        if 'direção' in nm: s.subtype = 'ANGLE'
    gi = N['Group Input'].outputs; larg, dire, anel = (gi[x[0]] for x in NOVAS)
    def n(t, lab='', **k):
        x = N.new(t); x.label = lab
        for a, b in k.items(): setattr(x, a, b)
        return x
    def put(v, s):
        if hasattr(v, 'links'): L.new(v, s)
        else: s.default_value = v
    def m(op, a, b):
        x = n('ShaderNodeMath', operation=op); put(a, x.inputs[0]); put(b, x.inputs[1]); return x.outputs[0]
    def vec(x, y, z):
        c = n('ShaderNodeCombineXYZ'); [put(a, q) for a, q in zip((x, y, z), c.inputs)]; return c.outputs[0]
    def tr(geo, t=(0, 0, 0), r=(0, 0, 0), sc=(1, 1, 1), lab=''):
        k = n('GeometryNodeTransform', lab); L.new(geo, k.inputs['Geometry']); put(t, k.inputs['Translation']); put(r, k.inputs['Rotation']); put(sc, k.inputs['Scale']); return k.outputs[0]
    def cubo(tam, lab):
        c = n('GeometryNodeMeshCube', lab); put(tam, c.inputs['Size']); return c.outputs['Mesh']
    def boole(op, lab, a, *bs):
        k = n('GeometryNodeMeshBoolean', lab, operation=op, solver='MANIFOLD'); put(a, k.inputs['Mesh 1' if op == 'DIFFERENCE' else 'Mesh 2'])
        for b in bs: L.new(b, k.inputs['Mesh 2'])
        return k.outputs[0]
    # 1. batente: anel inteiro que entra na parede, com o rasgo do aperto a passar por ele a direito
    caixa = tr(tr(cubo(vec(12., larg, 80.), 'Rasgo do batente'), (9., 0, 0)), gi['Rolamento: centro (mm)'], vec(0., 0., dire), lab='Na direção do rasgo do aperto')
    bat = boole('DIFFERENCE', 'Batente com o rasgo do aperto', N['Menu Switch'].outputs['Output'], caixa)
    J5 = N['Join Geometry.005']
    for l in [l for l in L if l.to_node == J5 and l.from_node == N['Menu Switch']]: L.remove(l)
    L.new(bat, J5.inputs[0])
    # 2. anel da porca: por baixo dele fica só o perfil que a coluna do rolamento já tem 15 mm abaixo do topo
    PF, ESP = 15.0, .4; eixo = gi['Eixos da máquina para a peça']; fuso = gi['Fuso: centro no topo (mm)']
    corpo = N['Mesh Boolean.004']; c1 = N['Mesh Boolean.001']
    def zona(topo, fundo, raio, lab):
        c = n('GeometryNodeMeshCylinder', lab); c.inputs['Vertices'].default_value = 96; c.inputs['Radius'].default_value = raio; put(m('SUBTRACT', fundo, topo), c.inputs['Depth'])
        k = tr(cubo((60., 30., 60.), 'Não chegar ao varão'), (0, 10.3 + 15., 0))
        q = boole('DIFFERENCE', lab, tr(c.outputs['Mesh'], vec(0., 0., m('MULTIPLY', m('ADD', topo, fundo), -.5))), k)
        return tr(tr(q, fuso), r=eixo, lab='Para os eixos da peça')
    sx = n('ShaderNodeSeparateXYZ'); L.new(fuso, sx.inputs[0]); topo_z = m('MULTIPLY', sx.outputs[2], -1.)      # na peça o Z está virado
    fatia = tr(tr(tr(cubo((200., 200., ESP), 'Fatia da coluna'), (0, 0, -(PF + ESP / 2))), fuso), r=eixo)
    fat = boole('INTERSECT', 'Perfil da coluna', corpo.outputs[0], fatia)
    ini = m('SUBTRACT', anel, .5); k = m('DIVIDE', m('SUBTRACT', PF + .2, ini), ESP)
    # estica a fatia em Z: da distância PF..PF+ESP para ini..PF+0,2
    pr = tr(fat, vec(0., 0., m('SUBTRACT', m('ADD', topo_z, ini), m('MULTIPLY', k, m('ADD', topo_z, PF)))), sc=vec(1., 1., k), lab='Perfil esticado até ao anel')
    tira = boole('DIFFERENCE', 'O que sai por baixo do anel', zona(anel, PF + .1, 14., 'Zona por baixo do anel'), pr)
    enche = boole('INTERSECT', 'Coluna por baixo do anel', pr, zona(m('SUBTRACT', anel, .1), PF + .15, 13.95, 'Zona da coluna'))
    novo = boole('UNION', 'Anel baixo', boole('DIFFERENCE', 'Tirar por baixo', corpo.outputs[0], tira), enche)
    e = n('FunctionNodeBooleanMath', 'Bossard e porca Ender 3', operation='AND')
    L.new(gi['Porca Ender 3: Bossard por cima'], e.inputs[0]); L.new(next(q for q in N['Menu Switch.001'].outputs if q.name == 'Ender 3 (2 furos)'), e.inputs[1])
    s = n('GeometryNodeSwitch', 'Anel baixo só com Bossard', input_type='GEOMETRY'); L.new(e.outputs[0], s.inputs[0]); L.new(corpo.outputs[0], s.inputs[1]); L.new(novo, s.inputs[2])
    for l in list(c1.inputs['Mesh 1'].links): L.remove(l)
    L.new(s.outputs[0], c1.inputs['Mesh 1'])
    # sombreado: faces planas ficam planas e as curvas lisas, sem anéis falsos na face do batente
    sm = N['Set Material']; ori = sm.inputs[0].links[0].from_socket
    s1 = n('GeometryNodeSetShadeSmooth', 'Tudo liso', domain='FACE'); L.new(ori, s1.inputs[0])
    ea = n('GeometryNodeInputMeshEdgeAngle'); cp = n('ShaderNodeMath', 'Arestas vivas acima de 30°', operation='GREATER_THAN'); L.new(ea.outputs[0], cp.inputs[0]); cp.inputs[1].default_value = math.radians(30)
    s2 = n('GeometryNodeSetShadeSmooth', 'Arestas vivas', domain='EDGE'); L.new(s1.outputs[0], s2.inputs[0]); L.new(cp.outputs[0], s2.inputs['Selection']); s2.inputs['Shade Smooth'].default_value = False
    L.new(s2.outputs[0], sm.inputs[0])
    for k_, x in enumerate([x for x in N if x not in antes]): x.location = (-2600 + (k_ % 8) * 220, -7600 - (k_ // 8) * 260)
    bpy.context.view_layer.update()
    for o in (MOT, IDL):
        for nm, v, d in NOVAS: por(o, nm, v)
    por(IDL, 'Batentes: direção do rasgo', math.radians(-123))      # peça espelhada
    for o in (MOT, IDL):
        por(o, 'Batentes: diâmetro exterior (mm)', 18.4); por(o, 'Batentes: abertura', 0.); por(o, 'Porca T8: parede à volta (mm)', 2.3); o.update_tag()
# o solver exato devolvia a peça vazia depois desta alteração
for x in MOT.modifiers['Bolso para o acoplador do Z'].node_group.nodes:
    if x.type == 'MESH_BOOLEAN': x.solver = 'MANIFOLD'
bpy.context.view_layer.update()
# ferragens: a porca T8 passa ao 3x10 (o 3x12 saía 1,6 mm por baixo do anel de 6 mm); o aperto do rolamento fica com o 3x12
VELHO, N12, N10 = 'X - Bossard 3x12 (porca T8 e aperto do rolamento)', 'X - Bossard 3x12 (aperto do rolamento)', 'X - Bossard 3x10 (porca T8)'
if N10 not in bpy.data.objects:
    P10 = 'Parafuso Bossard 3x10'
    lib = next(l.filepath for l in bpy.data.libraries if 'biblioteca' in l.filepath)
    with bpy.data.libraries.load(bpy.path.abspath(lib), link=True, relative=True) as (a, b):
        assert P10 in a.objects, 'falta o Parafuso Bossard 3x10 na biblioteca'
        b.objects = [P10]
    p10 = b.objects[0]; o = bpy.data.objects[VELHO]; o.name = N12
    q = o.copy(); q.data = o.data.copy(); q.name = q.data.name = N10
    for c in o.users_collection: c.objects.link(q)
    def fica(ob, cima):      # os da porca estão todos à mesma altura, no topo
        import bmesh
        bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co.z > 250) != cima], context='VERTS'); bm.to_mesh(ob.data); bm.free()
    fica(o, False); fica(q, True); o.data.name = N12
    m = q.modifiers['Distribuir fixação']
    for i in m.node_group.interface.items_tree:
        if i.name == 'Peça da biblioteca': getattr(m.properties.inputs, i.identifier).value = p10
t = bpy.data.texts.get('Anexo')
if t and 'Batente do rolamento e anel da porca T8' not in t.as_string():
    t.use_fake_user = True; t.cursor_set(len(t.lines) - 1, character=len(t.lines[-1].body))
    t.write('\n\nBatente do rolamento e anel da porca T8 (2026-12-31)\nNas duas pontas do X. O batente é um anel inteiro unido à parede, com o rasgo do aperto a passar por ele a direito, 1 mm como no corpo. O anel da porca T8 tem 6 mm; por baixo fica o perfil da coluna do rolamento. A porca T8 leva Bossard 3x10 (4 no total) e o aperto do rolamento continua com 3x12 (4 no total). Medidas no modificador "Extremo do X".\n')
bpy.context.view_layer.update()
