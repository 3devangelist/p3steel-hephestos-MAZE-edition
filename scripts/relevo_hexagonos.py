"""Baixo-relevo de hexágonos, 1 mm com paredes a 45°, como na tampa dos 230 V (Ricardo, 2027-01-01, 22:24 e 22:25): suporte do fim de curso Z, suporte do fim de curso Y e tampo da pinça do cabo da cama.
Os cortes ficam na malha do próprio objeto e o modificador subtrai-os; a entrada "Relevo de hexágonos" liga-os e desliga-os. Se a forma da peça mudar, correr outra vez: os cortes calculam-se pela face.
Uso: python relevo_hexagonos.py PASTA_BLENDER [parte do nome da peça]   (precisa de shapely; grava as três peças)"""
import bpy, bmesh, sys, os, math
from mathutils import Vector
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
R = os.path.abspath(sys.argv[1]) + '/pecas/'; PROF, FORA, FENDA, BEIRA = 1., .35, .8, 1.5
d30 = math.hypot(-142.63 + 166.35, 335.66 - 321.97); a30 = math.atan2(335.66 - 321.97, -142.63 + 166.35)
# ficheiro, objeto, eixos da face (u, v, normal), altura da face, passo, direção da fila, centro de um hexágono
PECAS = (('fim_de_curso_z/suporte_fim_de_curso_z', 'Suporte do fim de curso Z', (0, 2, 1), 10., d30 / 2, a30, (-166.35, 321.97)),      # os dois furos ao centro de um hexágono cheio
         ('fins_de_curso/suporte_fim_de_curso_y', 'Suporte do fim de curso Y (lado direito)', (0, 1, 2), 8.9, 6.24, math.pi / 2, (119.18 + 6.24 * math.sqrt(3) / 4, 9.7 + 2.72)),          # duas filas à largura da face
         ('eixo_y/pinca_cama_abracadeira', 'Pinça do cabo da cama - Abraçadeira', (0, 1, 2), 66.2, 6.1, 0., (-47. - 3.05, 82.6)))
def convexo(q):
    """maior pedaço convexo: corta por retas que passam nos cantos reentrantes"""
    for _ in range(12):
        if q.convex_hull.area - q.area < .05: break
        c = list(orient(q).exterior.coords)[:-1]; n_ = len(c); melhor = None
        for k in range(n_):
            a, b, d = c[k - 1], c[k], c[(k + 1) % n_]
            if (b[0] - a[0]) * (d[1] - b[1]) - (b[1] - a[1]) * (d[0] - b[0]) >= -1e-9: continue
            for t in range(24):
                x, y = math.cos(t * math.pi / 12), math.sin(t * math.pi / 12); z = q.intersection(Polygon([(b[0] + 99 * x, b[1] + 99 * y), (b[0] - 99 * x, b[1] - 99 * y), (b[0] - 99 * x - 99 * y, b[1] - 99 * y + 99 * x), (b[0] + 99 * x - 99 * y, b[1] + 99 * y + 99 * x)]))
                z = max(getattr(z, 'geoms', [z]), key=lambda w: w.area)
                if z.geom_type != 'Polygon': continue
                nota = z.area - 3 * (z.convex_hull.area - z.area)
                if melhor is None or nota > melhor[0]: melhor = (nota, z)
        if not melhor: break
        q = melhor[1]
    return q.convex_hull
for f, n, (iu, iv, iw), h, HP, ang, (u0, v0) in PECAS:
    if len(sys.argv) > 2 and sys.argv[2] not in f: continue
    bpy.ops.wm.open_mainfile(filepath=R + f + '.blend'); D = bpy.data; o = D.objects[n]; m = o.modifiers[0]; g = m.node_group; L = g.links; N = g.nodes
    ent = next((i for i in g.interface.items_tree if i.name == 'Relevo de hexágonos'), None); SK = None
    if ent: getattr(m.properties.inputs, ent.identifier).value = False; o.data.update(); o.update_tag(); bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    face = unary_union([Polygon([(me.vertices[i].co[iu], me.vertices[i].co[iv]) for i in p.vertices]).buffer(1e-4) for p in me.polygons if p.normal[iw] > .9999 and abs(p.center[iw] - h) < .01])
    furos = [Polygon(z).buffer(BEIRA) for z in getattr(face, 'interiors', [])]; zona = face.buffer(-BEIRA, join_style=2).simplify(.01); r = (HP - FENDA) / math.sqrt(3); Q = []
    for i in range(-15, 16):
        for j in range(-15, 16):
            x = (i + .5 * (j % 2)) * HP; y = j * HP * math.sqrt(3) / 2; cu = u0 + x * math.cos(ang) - y * math.sin(ang); cv = v0 + x * math.sin(ang) + y * math.cos(ang)
            q = Polygon([(cu + r * math.cos(ang + math.pi / 6 + k * math.pi / 3), cv + r * math.sin(ang + math.pi / 6 + k * math.pi / 3)) for k in range(6)]).intersection(zona)
            for q in getattr(q, 'geoms', [q]):
                if q.geom_type != 'Polygon' or q.area < 7: continue
                q = q.simplify(.02)
                if any(q.buffer(.05).intersects(z) for z in furos): continue                  # toca num furo: fica cheio
                q = convexo(q)
                if q.area < (7 if HP > 10 else .7 * 2 * math.sqrt(3) * (r * math.sqrt(3) / 2) ** 2): continue      # nos pequenos, só hexágonos quase inteiros
                i_ = q.buffer(-PROF, join_style=2)
                if i_.geom_type == 'Polygon' and i_.area > 1: Q.append((q.buffer(FORA, join_style=2), i_))
    b = bmesh.new(); corpo = 0
    if 'relevo' in o.data.attributes or len(o.data.vertices):
        b.from_mesh(o.data); at = b.verts.layers.int.get('relevo')
        if at: bmesh.ops.delete(b, geom=[v for v in b.verts if v[at]], context='VERTS')
        corpo = len(b.verts)
    at = b.verts.layers.int.get('relevo') or b.verts.layers.int.new('relevo')
    for e, i_ in Q:
        vs = []
        for p, w in ((e, h + FORA), (i_, h - PROF)):
            for u, v in list(p.exterior.coords)[:-1]:
                c = [0, 0, 0]; c[iu], c[iv], c[iw] = u, v, w; x = b.verts.new(c); x[at] = 1; vs.append(x)
        bmesh.ops.convex_hull(b, input=vs)
    lixo = [v for v in b.verts if not v.link_faces]; bmesh.ops.delete(b, geom=lixo, context='VERTS')
    bmesh.ops.recalc_face_normals(b, faces=[x for x in b.faces if all(v[at] for v in x.verts)]); b.to_mesh(o.data); o.data.update()
    if not ent:
        mat = D.materials['PEÇAS IMPRESSAS']
        if not o.data.materials: o.data.materials.append(mat)
        ent = g.interface.new_socket('Relevo de hexágonos', in_out='INPUT', socket_type='NodeSocketBool'); ent.default_value = True; ent.description = 'Hexágonos rebaixados 1 mm, como na tampa dos 230 V'
        gi = N.new('NodeGroupInput'); gi.label = 'Relevo'; geo = next(s for s in gi.outputs if s.type == 'GEOMETRY'); lig = next(s for s in gi.outputs if s.name == 'Relevo de hexágonos')
        def atr(): a = N.new('GeometryNodeInputNamedAttribute'); a.data_type = 'INT'; a.inputs['Name'].default_value = 'relevo'; return next(s for s in a.outputs if s.name == 'Attribute')
        se = N.new('GeometryNodeSeparateGeometry'); L.new(geo, se.inputs['Geometry']); L.new(atr(), se.inputs['Selection'])
        if corpo:                                                                  # o resto do grupo recebe só o corpo
            for l in [l for l in L if l.from_node.bl_idname == 'NodeGroupInput' and l.from_node != gi and l.from_socket.type == 'GEOMETRY']: L.new(se.outputs['Inverted'], l.to_socket)
        out = next(x for x in N if x.bl_idname == 'NodeGroupOutput'); fim = out.inputs[0].links[0].from_node
        alvo = fim.inputs['Geometry'] if fim.bl_idname == 'GeometryNodeSetMaterial' else out.inputs[0]
        ant = alvo.links[0].from_socket; bo = N.new('GeometryNodeMeshBoolean'); bo.operation = 'DIFFERENCE'; bo.solver = 'MANIFOLD'; bo.label = 'Relevo de hexágonos'
        L.new(ant, bo.inputs['Mesh 1']); L.new(se.outputs['Selection'], bo.inputs['Mesh 2'])
        sw = N.new('GeometryNodeSwitch'); sw.input_type = 'GEOMETRY'; L.new(lig, sw.inputs['Switch']); L.new(ant, sw.inputs['False']); L.new(bo.outputs['Mesh'], sw.inputs['True']); L.new(sw.outputs[0], alvo)
        D.texts[0].write('\nRELEVO DE HEXÁGONOS (2027-01-01, pedido do Ricardo): 1 mm de fundo, paredes a 45°, à volta dos furos fica cheio. Liga-se e desliga-se no modificador; refaz-se com scripts/relevo_hexagonos.py.\n')
    getattr(m.properties.inputs, ent.identifier).value = True
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=R + f + '.blend', compress=True, relative_remap=False); print('ok', n, len(Q), 'hexágonos', 'corpo', corpo)
