"""Pontas do X: cada um dos quatro parafusos de aperto do rolamento do Z leva porca M3 (pedido de Ricardo, 2026-12-31), em cavidade sextavada aberta para o lado do fuso.
Correr com eixo_x_extrusor.blend aberto, depois de acertar_pontas_x.py. Não grava. Pode repetir-se. Malhas originais intactas; "Aperto do rolamento: Bossard por fora" ligado volta ao Bossard."""
import bpy, math
from mathutils import Vector
g = bpy.data.node_groups['Extremo do X (x_end)']; OBS = [bpy.data.objects[n] for n in ('x_end_motor', 'x_end_idler')]
NOVAS = (('Aperto: porca M3 entre faces (mm)', 5.7, 'Porca M3 de 5,5 mm com 0,2 mm de folga'), ('Aperto: assento da porca (mm)', 10.4, 'Distância do eixo do fuso ao fundo da cavidade'))
def por(o, mod, nome, v):
    m = o.modifiers[mod]
    for i in m.node_group.interface.items_tree:
        if i.name == nome: getattr(m.properties.inputs, i.identifier).value = v
if NOVAS[0][0] not in [i.name for i in g.interface.items_tree]:
    N, L = g.nodes, g.links; antes = set(N)
    for nm, v, d in NOVAS: s = g.interface.new_socket(nm, in_out='INPUT', socket_type='NodeSocketFloat'); s.default_value = v; s.description = d
    gi = N['Group Input'].outputs; af, ass = (gi[x[0]] for x in NOVAS); dsv, apa = gi['Aperto: desvio ao fuso (mm)'], gi['Aperto: passagem (mm)']
    def n(t, lab='', **k):
        x = N.new(t); x.label = lab
        for a, b in k.items(): setattr(x, a, b)
        return x
    def put(v, s):
        if hasattr(v, 'links'): L.new(v, s)
        else: s.default_value = v
    def m(op, a, b):
        x = n('ShaderNodeMath', operation=op); put(a, x.inputs[0]); put(b, x.inputs[1]); return x.outputs[0]
    def furo(s0, s1, z, raio, lados, lab):      # ao longo do parafuso; s negativo é para o lado da cabeça
        c = n('GeometryNodeMeshCylinder', lab); c.inputs['Vertices'].default_value = lados; put(raio, c.inputs['Radius']); put(m('SUBTRACT', s1, s0), c.inputs['Depth'])
        p = n('ShaderNodeCombineXYZ'); put(m('MULTIPLY', m('ADD', s0, s1), .5), p.inputs[0]); put(dsv, p.inputs[1]); put(z, p.inputs[2])
        t = n('GeometryNodeTransform'); L.new(c.outputs['Mesh'], t.inputs['Geometry']); t.inputs['Rotation'].default_value = (0, math.pi / 2, 0); L.new(p.outputs[0], t.inputs['Translation']); return t.outputs[0]
    j = n('GeometryNodeJoinGeometry', 'Aperto com porca M3'); fundo = m('MULTIPLY', ass, -1.)
    for z in (-12.1, -46.1):      # unidos: moldes sobrepostos deixavam um disco por cortar
        b = n('GeometryNodeMeshBoolean', 'Furo e cavidade', operation='UNION', solver='MANIFOLD')
        L.new(furo(-18.5, m('ADD', fundo, .5), z, m('MULTIPLY', apa, .5), 48, 'Passagem do M3'), b.inputs['Mesh 2'])
        L.new(furo(fundo, -4.6, z, m('MULTIPLY', af, .5 / math.cos(math.pi / 6)), 6, 'Cavidade da porca M3'), b.inputs['Mesh 2']); L.new(b.outputs[0], j.inputs[0])
    # o perfil da coluna passa a ser tirado 0,5 mm mais abaixo: apanhava a ponta da cavidade antiga e deixava uma racha
    for x in antes:
        for q in x.inputs:
            if q.is_linked or not hasattr(q, 'default_value'): continue
            v = q.default_value
            if q.type == 'VALUE' and 14.999 < v < 15.201: q.default_value = v + .5
            elif q.type == 'VECTOR' and x.type == 'TRANSFORM_GEOMETRY' and abs(v[2] + 15.2) < .001: v[2] = -15.6
            elif q.type == 'VECTOR' and x.label == 'Fatia da coluna': v[2] = .2
            elif q.type == 'VALUE' and x.type == 'MATH' and x.operation == 'DIVIDE' and abs(v - .4) < .001: q.default_value = .2
    t = n('GeometryNodeTransform', 'Direção do parafuso de aperto'); L.new(j.outputs[0], t.inputs['Geometry']); L.new(gi['Fuso: centro no topo (mm)'], t.inputs['Translation'])
    r = n('ShaderNodeCombineXYZ'); L.new(gi['Aperto: ângulo'], r.inputs[2]); L.new(r.outputs[0], t.inputs['Rotation'])
    fur = next(x for x in N if x.type == 'SWITCH' and x.label == 'Aperto com Bossard' and any(l.to_node == N['Join Geometry.002'] for l in x.outputs[0].links)); L.new(t.outputs[0], fur.inputs[1])
    for k, x in enumerate([x for x in N if x not in antes]): x.location = (-2600 + (k % 8) * 220, -10000 - (k // 8) * 260)
    bpy.context.view_layer.update()
    for o in OBS:
        for nm, v, d in NOVAS: por(o, 'Extremo do X', nm, v)
        # sem rosca no plástico não há filete na boca dos furos 3 e 4
        f = o.modifiers['Filetes Bossard'].node_group; b = next(x for x in f.nodes if x.type == 'MESH_BOOLEAN'); s = f.interface.new_socket('Filetes no aperto do rolamento', in_out='INPUT', socket_type='NodeSocketBool'); s.default_value = False; s.description = 'Só se o aperto voltar ao Bossard'
        for x in [x for x in f.nodes if x.type == 'GROUP' and x.label in ('Furo 3', 'Furo 4')]:
            w = f.nodes.new('GeometryNodeSwitch'); w.input_type = 'GEOMETRY'; w.label = x.label; w.location = x.location + Vector((190, 0)); f.links.new(next(q for q in f.nodes if q.type == 'GROUP_INPUT').outputs[s.name], w.inputs[0])
            for l in [l for l in f.links if l.from_node == x and l.to_node == b]: f.links.remove(l)
            f.links.new(x.outputs[0], w.inputs[2]); f.links.new(w.outputs[0], b.inputs['Mesh 2'])
        por(o, 'Extremo do X', 'Aperto do rolamento: Bossard por fora', False); o.update_tag()
VELHO, PAR, POR = 'X - Bossard 3x12 (aperto do rolamento)', 'X - Parafuso M3x12 (aperto do rolamento)', 'X - Porca M3 (aperto do rolamento)'
if PAR not in bpy.data.objects:
    v = bpy.data.objects[VELHO]; lib = next(l.filepath for l in bpy.data.libraries if 'biblioteca' in l.filepath)
    for nome, peca, ds in ((PAR, 'Parafuso M3x12', 19.07 - 18.15), (POR, 'Porca M3', 19.07 - 10.4)):      # o Bossard tinha o topo da cabeça a 19,07 mm do fuso
        p = next((o for o in bpy.data.objects if o.library and o.name == peca), None)
        if not p:
            with bpy.data.libraries.load(bpy.path.abspath(lib), link=True, relative=True) as (a, b): b.objects = [peca]
            p = b.objects[0]
        o = v.copy(); o.data = v.data.copy(); o.name = o.data.name = nome
        for c in v.users_collection: c.objects.link(o)
        from mathutils import Euler
        for q, a in zip(o.data.vertices, o.data.attributes['rot'].data): q.co += Euler(a.vector).to_matrix() @ Vector((0, 0, -ds))
        m = o.modifiers['Distribuir fixação']
        for i in m.node_group.interface.items_tree:
            if i.name == 'Peça da biblioteca': getattr(m.properties.inputs, i.identifier).value = p
    v.hide_viewport = v.hide_render = True      # fica guardado para quem voltar ao Bossard
t = bpy.data.texts.get('Anexo')
if t and 'Porcas M3 no aperto do rolamento' not in t.as_string():
    t.use_fake_user = True; t.cursor_set(len(t.lines) - 1, character=len(t.lines[-1].body))
    t.write('\n\nPorcas M3 no aperto do rolamento (2026-12-31)\nVale sobre o que está acima. Os quatro apertos do rolamento do Z levam parafuso M3x12 e porca M3 em cavidade sextavada (5,7 mm entre faces, 3,2 mm de fundo), que entra pelo lado do fuso, antes de montar o fuso. A porca T8 continua com Bossard 3x10.\n')
bpy.context.view_layer.update()
