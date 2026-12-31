"""Suportes das fontes e fuso único (Ricardo, 2026-12-31). Já foi corrido; pode repetir-se.
- "Fuso do rasgo" existe uma só vez, em biblioteca.blend, e repete-se por instância nos suportes das fontes, na tampa dos 230 V e na caixa da MKS. Aba de 0,8 mm sem chanfro, parafuso Bossard 3x10.
- Suporte da Anet: moldura calculada a partir dos quatro furos da fonte. Sai o apoio do canto de baixo (Y 20,5, Z 95) nos três suportes.
Uso: python suportes_e_fusos.py <pasta blender>, com filetes_bossard.py ao lado."""
import bpy, sys, os, math
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filetes_bossard as F
P = sys.argv[-1].rstrip('/') + '/'; F.P = P; FU = 'Fuso do rasgo'; D = bpy.data
def BO(l): return 'Parafuso Bossard 3x%d' % l
def poe(x, nome, v): i = next(s.identifier for s in x.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT' and s.name == nome); getattr(x.properties.inputs, i).value = v
def liga(f, tipo, nomes, link=True):
    with D.libraries.load(P + f, link=link, relative=True) as (a, b): setattr(b, tipo, nomes)
    return getattr(b, tipo)
def guarda(o):
    c = D.collections.get('Versões anteriores (não apagar)')
    if not c: c = D.collections.new('Versões anteriores (não apagar)'); bpy.context.scene.collection.children.link(c); c.hide_viewport = c.hide_render = True
    for q in list(o.users_collection): q.objects.unlink(o)
    c.objects.link(o)
def espalha(nome, peca, pts, cols):
    """pts: [(posição, rotação)]"""
    o = D.objects.get(nome)
    if o: D.objects.remove(o)
    me = D.meshes.new(nome); me.from_pydata([tuple(p) for p, r in pts], [], []); a = me.attributes.new('rot', 'FLOAT_VECTOR', 'POINT')   # o nome certo acerta-se em baixo, conforme o grupo do ficheiro
    for i, (p, r) in enumerate(pts): a.data[i].vector = r
    o = D.objects.new(nome, me); [c.objects.link(o) for c in cols]; m = o.modifiers.new('Distribuir fixação', 'NODES')
    g = D.node_groups.get('Distribuir fixação') or liga('estrutura.blend', 'node_groups', ['Distribuir fixação'], False)[0]; m.node_group = g; poe(m, 'Peça da biblioteca', peca); me.attributes['rot'].name = next(i.default_value for n in g.nodes if n.bl_idname == 'GeometryNodeInputNamedAttribute' for i in n.inputs if i.type == 'STRING'); return o
def peca(nome): return next((o for o in D.objects if o.library and o.name == nome), None) or liga('biblioteca.blend', 'objects', [nome])[0]
def rot(sentido, vertical):
    """eixo do fuso para sentido*X; ao comprido em Y, ou em Z se vertical"""
    m = Matrix.Rotation(sentido * math.pi / 2, 3, 'Y')
    if vertical: m = Matrix.Rotation(math.pi / 2, 3, 'X') @ m
    return tuple(m.to_euler())
def par(sentido): return (0, -sentido * math.pi / 2, 0)              # parafuso: a haste vai para sentido*X
class N:
    def __init__(s, nome):
        g = D.node_groups.get(nome)
        if g: D.node_groups.remove(g)
        s.g = D.node_groups.new(nome, 'GeometryNodeTree'); s.g.is_modifier = True; F.sock(s.g, 'Peça', 'NodeSocketGeometry', 'OUTPUT'); F.sock(s.g, 'Peça', 'NodeSocketGeometry')
    def e(s, n, v, d='', t='NodeSocketFloat', mn=-1000, mx=1000): F.sock(s.g, n, t, v=v, d=d, **({} if t != 'NodeSocketFloat' else dict(mn=mn, mx=mx)))
    def pronto(s): s.n, s.m, s.K = F.nos(s.g); s.o = s.n('NodeGroupInput').outputs
    def so(s, *a):
        r = a[0]
        for x in a[1:]: r = s.m('ADD', r, x)
        return r
    def me(s, a, b): return s.m('SUBTRACT', a, b)
    def vez(s, a, b): return s.m('MULTIPLY', a, b)
    def vec(s, *a):
        v = s.n('ShaderNodeCombineXYZ')
        for x, i in zip(a, v.inputs):
            if isinstance(x, (int, float)): i.default_value = x
            else: s.K(x, i)
        return v.outputs[0]
    def fatia(s, x, y, z, ly, lz, r):
        """retângulo no plano YZ, centro (y,z), em X=x, cantos de raio r"""
        q = s.n('GeometryNodeCurvePrimitiveQuadrilateral')
        for v, i in ((ly, 'Width'), (lz, 'Height')):
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: s.K(v, q.inputs[i])
        c = q.outputs[0]
        if r is not None:
            f = s.n('GeometryNodeFilletCurve'); s.K(c, f.inputs['Curve'])
            try: f.inputs['Mode'].default_value = 'Poly'
            except Exception: f.mode = 'POLY'
            f.inputs['Count'].default_value = 24
            if isinstance(r, (int, float)): f.inputs['Radius'].default_value = r
            else: s.K(r, f.inputs['Radius'])
            c = f.outputs[0]
        fl = s.n('GeometryNodeFillCurve'); s.K(c, fl.inputs[0]); t = s.n('GeometryNodeTransform'); s.K(fl.outputs[0], t.inputs['Geometry']); s.K(s.vec(x, y, z), t.inputs['Translation']); t.inputs['Rotation'].default_value = (math.pi / 2, 0, math.pi / 2); return t.outputs[0]
    def casca(s, *fs):
        j = s.n('GeometryNodeJoinGeometry'); [s.K(x, j.inputs[0]) for x in fs]; h = s.n('GeometryNodeConvexHull'); s.K(j.outputs[0], h.inputs[0]); return h.outputs[0]
    def cil(s, x0, x1, y, z, d):
        c = s.n('GeometryNodeMeshCylinder', fill_type='NGON'); c.inputs['Vertices'].default_value = 64; s.K(s.vez(d, .5), c.inputs['Radius']); s.K(s.me(x1, x0), c.inputs['Depth']); t = s.n('GeometryNodeTransform'); s.K(c.outputs['Mesh'], t.inputs['Geometry']); s.K(s.vec(s.vez(s.so(x0, x1), .5), y, z), t.inputs['Translation']); t.inputs['Rotation'].default_value = (0, math.pi / 2, 0); return t.outputs[0]
    def bo(s, op, a, *b):
        x = s.n('GeometryNodeMeshBoolean', operation=op, solver='MANIFOLD')
        if op == 'UNION': s.K(a, x.inputs[1])
        else: s.K(a, x.inputs[0])
        for q in b: s.K(q, x.inputs[1])
        return x.outputs[0]
    def se(s, c, sim, nao=None):
        x = s.n('GeometryNodeSwitch', input_type='GEOMETRY'); s.K(c, x.inputs[0]); s.K(sim, x.inputs[2])
        if nao: s.K(nao, x.inputs[1])
        return x.outputs[0]
    def fim(s, r, mat):
        x = s.n('GeometryNodeSetMaterial'); s.K(r, x.inputs['Geometry']); x.inputs['Material'].default_value = mat; q = s.n('NodeGroupOutput'); s.K(x.outputs[0], q.inputs[0]); F.arruma(s.g); return s.g
def mete(o, g, nome):
    for x in [x for x in o.modifiers if x.name == nome]: o.modifiers.remove(x)
    x = o.modifiers.new(nome, 'NODES'); x.node_group = g; x.show_expanded = False; return x
def mat_pet(): return next(x for x in D.materials if x.name == 'PEÇAS IMPRESSAS')
APOIOS = [(60.5, 95.0, 0), (21.5, 155.1, 1), (21.5, 215.1, 1)]   # Y, Z, rasgo ao alto
def anet():
    """Moldura a partir dos furos da fonte: cantos de fora e de dentro concêntricos com cada furo"""
    s = N('Suporte Anet - Moldura pelos furos'); e = s.e
    e('Furo de baixo à frente: Y (mm)', 18., 'Centro do furo da fonte'); e('Furo de baixo à frente: Z (mm)', 108.95, 'Centro do furo da fonte'); e('Entre-eixos em Y (mm)', 86., 'Do STL da fonte; confirmar na fonte real'); e('Entre-eixos em Z (mm)', 126., 'Do STL da fonte; confirmar na fonte real')
    e('Do furo à borda de fora (mm)', 8., 'Raio dos cantos, com centro no furo'); e('Largura da barra (mm)', 16.5); e('Tirar por dentro (mm)', 5., 'Offset da parede de dentro (Ricardo, 31 de dezembro)'); e('Chanfro (mm)', 2.4, 'Do lado da chapa', mn=.05, mx=6)
    e('Face da chapa (mm)', 121.52); e('Face da fonte (mm)', 128.52); e('Rebaixo da cabeça: diâmetro (mm)', 8.72); e('Rebaixo da cabeça: fundo (mm)', 5.24); e('Passagem do parafuso (mm)', 4.48)
    e('Carne à volta da rosca (mm)', 3.5, 'Dentes dos apoios dos fusos'); e('Encaixe no rasgo (mm)', 1.5); e('Folga no rasgo (mm)', .2, 'Por lado'); e('Furo da rosca (mm)', 2.); e('Apoio do canto de baixo', False, 'Choca com o extrusor (Ricardo, 31 de dezembro)', 'NodeSocketBool'); s.pronto()
    o = s.o; m = s.m; y0, z0, ey, ez, R = [o[k] for k in ('Furo de baixo à frente: Y (mm)', 'Furo de baixo à frente: Z (mm)', 'Entre-eixos em Y (mm)', 'Entre-eixos em Z (mm)', 'Do furo à borda de fora (mm)')]; ch, x0, x1 = o['Chanfro (mm)'], o['Face da chapa (mm)'], o['Face da fonte (mm)']
    y1, z1 = s.so(y0, ey), s.so(z0, ez); cy, cz = s.so(y0, s.vez(ey, .5)), s.so(z0, s.vez(ez, .5)); R2 = s.vez(R, 2); Rc = s.me(R, ch)
    fora = s.casca(s.fatia(x0, cy, cz, s.so(ey, s.vez(Rc, 2)), s.so(ez, s.vez(Rc, 2)), Rc), s.fatia(s.so(x0, ch), cy, cz, s.so(ey, R2), s.so(ez, R2), R), s.fatia(x1, cy, cz, s.so(ey, R2), s.so(ez, R2), R))
    dentro = s.vez(s.me(s.me(o['Largura da barra (mm)'], o['Tirar por dentro (mm)']), R), 2); xa, xb = s.me(x0, 1.), s.so(x1, 1.); jy, jz = s.me(ey, dentro), s.me(ez, dentro)
    jan = s.casca(s.fatia(xa, cy, cz, jy, jz, None), s.fatia(xb, cy, cz, jy, jz, None)); xaa, xbb = s.me(x0, 2.), s.so(x1, 2.); cantos = [(a, b) for a in (y0, y1) for b in (z0, z1)]
    ca = s.vez(s.so(o['Carne à volta da rosca (mm)'], s.vez(o['Furo da rosca (mm)'], .5)), 2)          # largura do dente
    def dente(y, z, v, a, b): l = s.so(ca, 8.); q = (ca, l) if v else (l, ca); r = s.me(s.vez(ca, .5), .01); return s.casca(s.fatia(a, y, z, *q, r), s.fatia(b, y, z, *q, r))
    jan = s.bo('DIFFERENCE', jan, *[s.cil(xaa, xbb, a, b, R2) for a, b in cantos], *[dente(y, z, v, xaa, xbb) for y, z, v in APOIOS if v])
    corpo = s.bo('DIFFERENCE', fora, jan); mais = []; fr = []; fg = o['Folga no rasgo (mm)']; lc, la = s.me(16., s.vez(fg, 2)), s.me(8., s.vez(fg, 2)); xe = s.me(x0, o['Encaixe no rasgo (mm)'])
    def apoio(y, z, v):
        q = (la, lc) if v else (lc, la); q2 = tuple(s.me(k, 1.) for k in q); r = s.me(s.vez(la, .5), .01); L = [s.casca(s.fatia(xe, y, z, *q2, s.me(r, .5)), s.fatia(s.so(xe, .5), y, z, *q, r), s.fatia(s.so(x0, .5), y, z, *q, r))]
        if not v: l = s.so(ca, 8.); r2 = s.me(s.vez(ca, .5), .01); zt = s.so(z0, 0.); L.append(s.casca(*[s.fatia(x, y, zz, l, ca, r2) for x in (x0, x1) for zz in (z, s.me(z0, 4.))]))
        return L, s.cil(s.me(xe, 1.), s.so(x1, 1.), y, z, o['Furo da rosca (mm)'])
    for a in APOIOS: L, f = apoio(*a); mais += L; fr.append(f)
    L, f = apoio(20.5, 95., 0); lig = o['Apoio do canto de baixo']; mais += [s.se(lig, x) for x in L]; fr.append(s.se(lig, f))
    corpo = s.bo('UNION', corpo, *mais); xr = s.so(x0, o['Rebaixo da cabeça: fundo (mm)'])
    for a, b in cantos: fr += [s.cil(xaa, xr, a, b, o['Rebaixo da cabeça: diâmetro (mm)']), s.cil(xaa, xbb, a, b, o['Passagem do parafuso (mm)'])]
    return s.fim(s.bo('DIFFERENCE', corpo, *fr), mat_pet())
def sem_canto(moldura):
    """LRS-350: tira o apoio do rasgo Y 20,5 Z 95 depois da peça feita. Eixos da peça (origem X 121,525, Y 63, Z 147,95; x da peça = Z, z da peça = X)"""
    s = N('Suporte LRS-350 - Sem apoio do canto' + (' (moldura)' if moldura else '')); s.e('Apoio do canto de baixo', False, 'Choca com o extrusor (Ricardo, 31 de dezembro)', 'NodeSocketBool'); s.e('Chanfro da moldura (mm)', 3.) ; s.pronto(); o = s.o; W = lambda g: g
    ch = o['Chanfro da moldura (mm)']; X0 = 121.525
    def prisma(q, a, b):
        """polígono convexo (X,Y) da máquina, de Z=a a Z=b"""
        L = []
        for x, y in q:
            for z in (a, b): l = s.n('GeometryNodeMeshLine'); l.inputs['Count'].default_value = 1; s.K(s.vec(x, y, z), l.inputs['Start Location']); L.append(l.outputs[0])
        return s.casca(*L)
    if moldura:   # a borda de fora da moldura está em Y 29, com chanfro do lado da chapa
        t = s.bo('DIFFERENCE', PECA(s), M2L(s, prisma([(s.so(X0, ch), 5.), (130., 5.), (130., 29.), (s.so(X0, ch), 29.)], 88.5, 101.5)), M2L(s, prisma([(119., 5.), (s.so(X0, ch, .001), 5.), (s.so(X0, ch, .001), 28.999), (X0, s.so(29., ch)), (119., s.so(29., ch))], 88.5, 101.5)))
    else:
        t = s.bo('UNION', s.bo('DIFFERENCE', PECA(s), M2L(s, prisma([(119., 11.), (X0, 11.), (X0, 30.), (119., 30.)], 90.5, 99.5))), M2L(s, s.cil(X0, 128.5, 20.5, 95., 3.)))
    return s.fim(s.se(o['Apoio do canto de baixo'], o['Peça'], t), mat_pet())
def PECA(s): return s.o['Peça']
def M2L(s, g):
    t = s.n('GeometryNodeTransform'); s.K(g, t.inputs['Geometry']); t.inputs['Mode'].default_value = 'Matrix' if hasattr(t.inputs.get('Mode', None), 'default_value') else None
    c = s.n('FunctionNodeMatrixTranspose') if 0 else s.n('FunctionNodeCombineMatrix'); M = OBJ.matrix_world.inverted()
    for j in range(4):
        for i in range(4): c.inputs[j * 4 + i].default_value = M[i][j]
    s.K(c.outputs[0], t.inputs['Transform']); return t.outputs[0]
OBJ = None
def biblioteca():
    F.abre('biblioteca.blend'); base = D.objects.get('Parafuso para plástico 3x12 embeber') or D.objects[BO(12)]; col = base.users_collection[0]
    if BO(10) not in D.objects: o = base.copy(); o.data = base.data.copy(); o.name = o.data.name = BO(10); col.objects.link(o); o.location = (2, 40, 0); poe(o.modifiers[0], 'Comprimento (mm)', 10.)
    if FU not in D.objects:
        mat = D.materials['PEÇAS IMPRESSAS']; g = liga('estrutura.blend', 'node_groups', [FU], False)[0]; g.name = FU
        for x in g.nodes:
            if x.bl_idname == 'GeometryNodeSetMaterial': x.inputs['Material'].default_value = mat
            if x.bl_idname == 'GeometryNodeFilletCurve': x.inputs['Count'].default_value = max(16, x.inputs['Count'].default_value)
        me = D.meshes.new(FU); me.materials.append(mat); o = D.objects.new(FU, me); c = D.collections.new('Biblioteca - Peças impressas repetidas'); bpy.context.scene.collection.children.link(c); c.objects.link(o); o.location = (60, 60, 0); o.modifiers.new(FU, 'NODES').node_group = g
        for l in list(D.libraries): D.libraries.remove(l)
    for k, v in (('Comprimento', 19.6), ('Largura', 11.6), ('Espessura da aba', .8), ('Chanfro', 0.), ('Furo M3', 3.4), ('Folga no rasgo', .2), ('Encaixe no rasgo', 1.4)): poe(D.objects[FU].modifiers[0], k, v)
    F.grava()
XC = 118.525; XP = XC - .8
def estrutura():
    global OBJ
    F.abre('estrutura.blend'); cols = [D.collections[n] for n in ('Suporte da fonte Anet A8', 'Suporte da fonte LRS-350-24', 'Suporte da fonte LRS-350-24 (moldura)')]
    for n in ('frame_fonte_fusos', 'Suporte da fonte - Parafuso para plástico 3x12', 'Calço do rasgo - Suporte LRS-350', 'Suporte LRS-350 - Calços repetidos', 'Fuso do rasgo - Suporte LRS-350', 'Suporte LRS-350 - Fusos repetidos'):
        if n in D.objects: guarda(D.objects[n])
    espalha('Suportes das fontes - Fusos do rasgo', peca(FU), [((XC, y, z), rot(1, v)) for y, z, v in APOIOS], cols); espalha('Suportes das fontes - Bossard 3x10', peca(BO(10)), [((XP, y, z), par(1)) for y, z, v in APOIOS], cols)
    o = D.objects['P3STEEL-Frame_Fonte']; o.modifiers['Suporte Anet - Furos da rosca'].show_viewport = o.modifiers['Suporte Anet - Furos da rosca'].show_render = False
    mete(o, anet(), 'Suporte Anet - Moldura pelos furos'); F.filetes(o.name, [((120.02, y, z), F.X) for y, z, v in APOIOS])
    for n, mo in (('Suporte da fonte LRS-350', 0), ('Suporte da fonte LRS-350 (moldura)', 1)):
        OBJ = o = D.objects[n]; mete(o, sem_canto(mo), 'Sem apoio do canto'); F.filetes(n, F.LRS[-3:])
    t = D.texts['Anexo']; s = t.as_string().rstrip(); k = 'SUPORTES DAS FONTES, 31 DE DEZEMBRO (Ricardo)'
    if k not in s: s += '\n\n' + k + '\nVale sobre o que está acima. Três fusos em cada suporte: saiu o do canto de baixo (Y 20,5, Z 95), que chocava com o extrusor. O fuso é um só, "Fuso do rasgo" em biblioteca.blend, com aba de 0,8 mm sem chanfro, repetido por instância. Parafuso Bossard 3x10.\nSuporte da Anet: a moldura calcula-se a partir dos quatro furos da fonte (modificador "Suporte Anet - Moldura pelos furos"). Os cantos são sempre concêntricos com os furos. Parede de dentro 5 mm mais para fora; ficam dentes à volta das roscas. Entre-eixos de 86 x 126 mm, lido de um STL: confirmar na fonte real.\nO apoio do canto volta a ligar-se em cada modificador. As versões anteriores estão na coleção "Versões anteriores (não apagar)".\n'
    t.clear(); t.write(s); t.use_fake_user = True; F.grava()
def tampa():
    F.abre('tampa_230v.blend'); f, p = peca(FU), peca(BO(10))
    for n in ('Anet A8', 'LRS-350'):
        c = D.collections['Tampa 230 V - ' + n]
        for o in list(c.objects):
            if o.name.startswith(n + ' - Fuso do rasgo') or o.name.startswith(n + ' - Parafuso para plástico'): guarda(o)
        espalha(n + ' - Fusos do rasgo', f, [((XC, y, 10.), rot(1, 0)) for y in (60.5, 100.5)], [c]); espalha(n + ' - Bossard 3x10', p, [((XP, y, 10.), par(1)) for y in (60.5, 100.5)], [c])
    t = D.texts['Anexo']; s = t.as_string().replace('com 2 fusos e 2 parafusos Bossard BN 2043 3x12', 'com 2 fusos e 2 parafusos Bossard BN 2043 3x10').replace('- Fusos: mesmo desenho e chanfro dos do suporte da fonte, com 2,8 mm de encaixe.', '- Fusos: a mesma peça dos suportes das fontes ("Fuso do rasgo", em biblioteca.blend), com aba de 0,8 mm.'); t.clear(); t.write(s); t.use_fake_user = True; F.grava()
def mks():
    F.abre('caixa_mks.blend'); c = D.collections['Caixa MKS - Base']; pts = []
    for i in range(1, 5):
        o = D.objects.get('Aperto à chapa %d' % i)
        if o: l = o.location; pts.append(((-XC, l.y, l.z), rot(-1, i > 2))); guarda(o)
    if pts: espalha('Caixa MKS - Fusos do rasgo', peca(FU), pts, [c]); o = D.objects['Caixa MKS - Parafusos para plástico 3x10']; Mi = o.matrix_world.inverted()
    if pts:
        for v in o.data.vertices: w = o.matrix_world @ v.co; w.x = -XP; v.co = Mi @ w
    t = D.texts['Anexo']; s = t.as_string().rstrip(); k = 'APERTOS À CHAPA (Ricardo, 31 de dezembro)'
    if k not in s: s += '\n\n' + k + '\nOs quatro apertos passam a ser o "Fuso do rasgo" de biblioteca.blend, igual ao dos suportes das fontes, com aba de 0,8 mm. Parafuso Bossard 3x10. O resto da caixa não mudou.\n'
    t.clear(); t.write(s); t.use_fake_user = True; F.grava()
if __name__ == '__main__': biblioteca(); estrutura(); tampa(); mks()
