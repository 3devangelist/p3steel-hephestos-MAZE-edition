"""Pinça do cabo da cama mais curta em Y (Ricardo, 2027-01-01, 22:34 e 22:35).
Tampa: de 16 para 9,2 mm, 1,5 mm de parede para lá do rebaixo da cabeça dos parafusos; a base acaba na mesma face.
Cantos da ponta com raio 4,6 mm centrado no eixo do parafuso, iguais na tampa e na base. Parafusos 3,4 mm para dentro e 0,3 mm para o meio, para a parede ser igual à volta.
Base: o chanfro de 3 mm da face de baixo acompanha os cantos redondos (os cubos dos scripts anteriores saem).
Uso: python pinca_curta.py PASTA_BLENDER   (grava a tampa, a base e eixo_y.blend). Depois correr relevo_hexagonos.py PASTA_BLENDER pinca"""
import bpy, sys, os, math
R = os.path.abspath(sys.argv[1]) + '/'; XC, DX, Y0, ZC = -47., 10.4, 78., 3.1; PAR = 1.5; RC = ZC + PAR; YP = Y0 + RC; Y1 = YP + RC; MEIO = 15.; CH = 3.; FURO = 1.65
def gravar(f): bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f, compress=True, relative_remap=False)
def no(N, t, **k):
    n = N.new(t)
    for a, b in k.items(): setattr(n, a, b)
    return n
# ---- tampa: a malha passa a ser só o contorno a direito; furos e chanfros nos nós
f = R + 'pecas/eixo_y/pinca_cama_abracadeira.blend'; bpy.ops.wm.open_mainfile(filepath=f); o = bpy.data.objects['Pinça do cabo da cama - Abraçadeira']; g = o.modifiers[0].node_group; N, L = g.nodes, g.links
C = [(XC - MEIO, Y0), (XC + MEIO, Y0)] + [(XC + DX + RC * math.cos(a * math.pi / 64), YP + RC * math.sin(a * math.pi / 64)) for a in range(33)] + [(XC - DX + RC * math.cos(a * math.pi / 64), YP + RC * math.sin(a * math.pi / 64)) for a in range(32, 65)]
n = len(C); mt = o.data.materials[0]; me = o.data; me.clear_geometry(); me.from_pydata([(x, y, 60.3) for x, y in C] + [(x, y, 66.2) for x, y in C], [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)])
me.attributes.new('relevo', 'INT', 'POINT'); me.update(); b = N['Mesh Boolean'].inputs['Mesh 2']
if not any(x.label.startswith('Tampa') for x in N):
    for s in (-1, 1):
        for rt, r, z0, z1 in (('Tampa, rebaixo da cabeça', ZC, 63., 70.), ('Tampa, passagem do parafuso', FURO, 55., 64.)):
            c = no(N, 'GeometryNodeMeshCylinder', label=rt); c.inputs['Vertices'].default_value = 128; c.inputs['Radius'].default_value = r; c.inputs['Depth'].default_value = z1 - z0
            t = no(N, 'GeometryNodeTransform'); t.inputs['Translation'].default_value = (XC + s * DX, YP, (z0 + z1) / 2); L.new(c.outputs['Mesh'], t.inputs[0]); L.new(t.outputs[0], b)
        c = no(N, 'GeometryNodeMeshCube', label='Tampa, chanfro de 3 mm'); c.inputs['Size'].default_value = (20., 60., 20.); t = no(N, 'GeometryNodeTransform'); t.inputs['Rotation'].default_value = (0, math.pi / 4, 0)
        d = (10 - CH / math.sqrt(2)) / math.sqrt(2); t.inputs['Translation'].default_value = (XC + s * (MEIO + d), YP, 66.2 + d); L.new(c.outputs['Mesh'], t.inputs[0]); L.new(t.outputs[0], b)
NOTA = '\nMAIS CURTA EM Y (2027-01-01, 22:34, pedido do Ricardo): 1,5 mm para lá da cabeça dos parafusos; cantos da ponta com raio 4,6 mm centrado no parafuso, iguais na tampa e na base. scripts/pinca_cama/pinca_curta.py\n'
bpy.data.texts[0].write(NOTA); gravar(f)
# ---- base
f = R + 'pecas/eixo_y/pinca_cama_base.blend'; bpy.ops.wm.open_mainfile(filepath=f); o = bpy.data.objects['Pinça do cabo da cama - Base']; g = o.modifiers[0].node_group; N, L = g.nodes, g.links
for x in N:
    for s in x.inputs:
        if s.type in ('VECTOR', 'VALUE') and x.bl_idname in ('ShaderNodeCombineXYZ', 'GeometryNodeGroup'):
            pass
    if x.bl_idname == 'ShaderNodeCombineXYZ' and abs(x.inputs[1].default_value - 86) < .01: x.inputs[0].default_value = XC + math.copysign(DX, x.inputs[0].default_value - XC); x.inputs[1].default_value = YP
    if x.bl_idname == 'GeometryNodeGroup' and abs(x.inputs['Entrada (mm)'].default_value[1] - 86) < .01: e = x.inputs['Entrada (mm)'].default_value; x.inputs['Entrada (mm)'].default_value = (XC + math.copysign(DX, e[0] - XC), YP, e[2])
if not any(x.label == 'Contorno' for x in N):
    bo = N['Mesh Boolean']
    for c in [x for x in N if x.label == 'Chanfro de baixo' or x.label.startswith('Chanfro, ') or x.label in ('Y do corte', 'Z do corte')]:
        for l in list(c.outputs[0].links):
            for l2 in list(l.to_node.outputs[0].links):
                if l2.to_node.bl_idname == 'GeometryNodeTransform': N.remove(l2.to_node)
            if l.to_node.bl_idname in ('GeometryNodeTransform', 'ShaderNodeCombineXYZ'): N.remove(l.to_node)
        N.remove(c)
    ch = next(s for s in N['Group Input'].outputs if s.name == 'Chanfro por baixo, à volta (mm)'); zc = no(N, 'ShaderNodeMath', operation='ADD'); L.new(ch, zc.inputs[0]); zc.inputs[1].default_value = 49.3
    j = no(N, 'GeometryNodeJoinGeometry'); hu = no(N, 'GeometryNodeConvexHull', label='Contorno')
    for x, y, r in ((XC - DX, YP, RC), (XC + DX, YP, RC), (XC - MEIO + 3, 44., 3.), (XC + MEIO - 3, 44., 3.)):
        rb = no(N, 'ShaderNodeMath', operation='SUBTRACT'); rb.inputs[0].default_value = r + .0005; L.new(ch, rb.inputs[1])
        for raio, z in ((rb.outputs[0], 49.3), (r, zc.outputs[0]), (r, 70.)):
            c = no(N, 'GeometryNodeMeshCircle', label='Canto r %.1f' % r); c.inputs['Vertices'].default_value = 128; t = no(N, 'GeometryNodeTransform'); v = no(N, 'ShaderNodeCombineXYZ'); v.inputs[0].default_value = x; v.inputs[1].default_value = y
            if isinstance(raio, float): c.inputs['Radius'].default_value = raio
            else: L.new(raio, c.inputs['Radius'])
            if isinstance(z, float): v.inputs[2].default_value = z
            else: L.new(z, v.inputs[2])
            L.new(v.outputs[0], t.inputs['Translation']); L.new(c.outputs[0], t.inputs[0]); L.new(t.outputs[0], j.inputs[0])
    L.new(j.outputs[0], hu.inputs[0]); it = no(N, 'GeometryNodeMeshBoolean', label='Contorno, cantos e chanfro'); it.operation = 'INTERSECT'; it.solver = 'MANIFOLD'; seg = bo.outputs[0].links[0].to_socket
    L.new(bo.outputs[0], it.inputs['Mesh 2']); L.new(hu.outputs[0], it.inputs['Mesh 2']); L.new(it.outputs[0], seg)
bpy.data.texts[0].write(NOTA); gravar(f)
# ---- parafusos
f = R + 'eixo_y.blend'; bpy.ops.wm.open_mainfile(filepath=f); o = bpy.data.objects['Y - Bossard 3x12 (pinça do cabo da cama)']
for v, x in zip(o.data.vertices, (XC - DX, XC + DX)): v.co = (x - .29, YP, 63.)
o.data.update(); gravar(f); print('#ok', YP, Y1)
