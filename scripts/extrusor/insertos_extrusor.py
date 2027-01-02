"""Insertos M3 no extrusor e no carro do X, e acertos pedidos por Ricardo a 2027-01-02, das 10:15 às 10:30.
- Carro e corpo: o mesmo topo (Z 287,3) e os mesmos lados (X -23,9 e 28,1), sem ressaltos na junta. Costas do carro lisas, com chanfro de 8,5 mm até ao apoio dos rolamentos.
- Porcas do extrusor e do carro da Bear passam a insertos CNC Kitchen M3x5,7: as cavidades enchem-se e abre-se furo de 4 mm. Parafusos em falta: orelha do suporte da turbina, tampa ao corpo e hotend. A ventoinha do hotend também passa a M3 com inserto; a turbina fica com Bossard.
- Corpo: bloco dos ímanes à altura da peça ao lado (+0,15 mm).
- Tampa: abertura do hotend com os lados tangentes ao arco do corpo e filetes de 5 mm.
- Traseiras da Bear: sem o rasgo do cabo do sensor de filamento.
Os hexágonos fazem-se a seguir, com hexagonos_extrusor.py.
Cada peça recebe um modificador; as malhas ficam intactas. Uso: python insertos_extrusor.py PASTA_BLENDER"""
import bpy, sys, os, math
from mathutils import Vector as V, Euler
R = os.path.abspath(sys.argv[-1]) + '/'; PE = R + 'pecas/extrusor/'
bpy.context.preferences.filepaths.save_version = 0
def abre(f): bpy.ops.wm.open_mainfile(filepath=f)
def grava(f, nota=''):
    if nota: next(t for t in bpy.data.texts if t.name.startswith('Anexo')).write('\n\nINSERTOS E ACERTOS (2027-01-02, pedido do Ricardo): ' + nota + '\n')
    bpy.ops.wm.save_as_mainfile(filepath=f, compress=True, relative_remap=False); print('#ok', os.path.basename(f), flush=True)
INS, FUNDO = 5.7, .5
class Nos:
    solver = 'MANIFOLD'
    def __init__(s, ob, nome, maquina=True):
        if nome in ob.modifiers: sys.exit('Já está feito: ' + nome)
        s.ob = ob; g = s.g = bpy.data.node_groups.new(nome, 'GeometryNodeTree'); g.is_modifier = True; s.nome = nome; s.K = g.links.new
        g.interface.new_socket('Peça', in_out='OUTPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Peça', in_out='INPUT', socket_type='NodeSocketGeometry')
        q = g.interface.new_socket('Ligado', in_out='INPUT', socket_type='NodeSocketBool'); q.default_value = True; q.description = 'Desligado, a peça volta ao que era'
        s.inp = {}; s.gi = s.n('NodeGroupInput'); s.m = ob.matrix_world.inverted() if maquina else None; s.mais = []; s.menos = []; s.depois = []
    def n(s, t, **k):
        x = s.g.nodes.new(t)
        for a, v in k.items(): setattr(x, a, v)
        return x
    def entrada(s, nome, v, a, b, d):
        i = s.g.interface.new_socket(nome, in_out='INPUT', socket_type='NodeSocketFloat'); i.default_value, i.min_value, i.max_value, i.description = v, a, b, d; return next(o for o in s.gi.outputs if o.name == nome)
    def metade(s, x):
        m = s.n('ShaderNodeMath', operation='MULTIPLY'); m.inputs[1].default_value = .5; s.K(x, m.inputs[0]); return m.outputs[0]
    def cil(s, p, d, a, b, r, nome, r2=None, lados=64):
        """do ponto p + d*a até p + d*b; r pode ser uma entrada (diâmetro)"""
        p, d = V(p), V(d).normalized(); c = s.n('GeometryNodeMeshCone' if r2 is not None else 'GeometryNodeMeshCylinder', fill_type='NGON'); c.label = nome; c.inputs['Vertices'].default_value = lados; c.inputs['Depth'].default_value = b - a
        for so, v in ((('Radius Bottom', r), ('Radius Top', r2)) if r2 is not None else (('Radius', r),)):
            if isinstance(v, (int, float)): c.inputs[so].default_value = v
            else: s.K(s.metade(v), c.inputs[so])
        t = s.n('GeometryNodeTransform'); s.K(c.outputs['Mesh'], t.inputs[0]); t.inputs['Translation'].default_value = p + d * (a if r2 is not None else (a + b) / 2); t.inputs['Rotation'].default_value = d.to_track_quat('Z', 'Y').to_euler(); return t.outputs[0]
    def casco(s, pts, nome):
        j = s.n('GeometryNodeJoinGeometry')
        for p in pts:
            q = s.n('GeometryNodePoints'); q.inputs['Count'].default_value = 1; q.inputs['Position'].default_value = p; s.K(q.outputs[0], j.inputs[0])
        h = s.n('GeometryNodeConvexHull'); h.label = nome; s.K(j.outputs[0], h.inputs[0]); return h.outputs[0]
    def caixa(s, a, b, nome): return s.casco([(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])], nome)
    def prisma(s, x0, x1, yz, nome): return s.casco([(x, y, z) for x in (x0, x1) for y, z in yz], nome)
    def boo(s, op, a, L, nome=''):
        b = s.n('GeometryNodeMeshBoolean', operation=op, solver=s.solver); b.label = nome
        if a is not None: s.K(a, b.inputs['Mesh 1' if op == 'DIFFERENCE' else 'Mesh 2'])
        for x in L: s.K(x, b.inputs['Mesh 2'])
        return b.outputs['Mesh']
    def local(s, L):
        if s.m is None or not L: return L
        j = s.boo('UNION', None, L) if len(L) > 1 else L[0]; t = s.n('GeometryNodeTransform'); t.label = 'Eixos da máquina para a peça'; l, r, e = s.m.decompose(); t.inputs['Translation'].default_value = l; t.inputs['Rotation'].default_value = r.to_euler(); s.K(j, t.inputs[0]); return [t.outputs[0]]
    def fecha(s, indice=None):
        w = getattr(s, 'base', None) or s.gi.outputs['Peça']
        if s.mais: w = s.boo('UNION', w, s.local(s.mais), 'Encher')
        if s.menos: w = s.boo('DIFFERENCE', w, s.local(s.menos), 'Abrir')
        if s.depois: w = s.boo('UNION', w, s.local(s.depois), 'Encher no fim')
        sm = s.n('GeometryNodeSetMaterial'); s.K(w, sm.inputs[0]); sm.inputs['Material'].default_value = next(m for m in s.ob.data.materials if m and m.name.startswith('PEÇAS IMPRESSAS')) if any(m and m.name.startswith('PEÇAS IMPRESSAS') for m in s.ob.data.materials) else bpy.data.materials['PEÇAS IMPRESSAS']
        sw = s.n('GeometryNodeSwitch', input_type='GEOMETRY'); s.K(s.gi.outputs['Ligado'], sw.inputs[0]); s.K(s.gi.outputs['Peça'], sw.inputs[1]); s.K(sm.outputs[0], sw.inputs[2]); o = s.n('NodeGroupOutput'); s.K(sw.outputs[0], o.inputs[0])
        for i, n in enumerate(s.g.nodes): n.location = (i // 14 * 220, -(i % 14) * 170)
        x = s.ob.modifiers.new(s.nome, 'NODES'); x.node_group = s.g; x.show_expanded = False
        if indice is not None: s.ob.modifiers.move(len(s.ob.modifiers) - 1, indice)
    def furos(s):
        s.di = s.entrada('Furo do inserto (mm)', 4., 3.5, 5., 'CNC Kitchen M3x5,7: 4,0'); s.pa = s.entrada('Passagem do parafuso (mm)', 3.4, 3., 4.5, 'Folga do M3')
    def inserto(s, p, dentro, nome, passa=0., extra=FUNDO):
        """p: topo do inserto; dentro: para onde entra; passa: até onde vai a passagem do parafuso"""
        s.menos.append(s.cil(p, dentro, -.05, INS + extra, s.di, 'Inserto ' + nome))
        if passa: s.menos.append(s.cil(p, dentro, INS, passa, s.pa, 'Passagem ' + nome))
NM = 'Insertos M3'; Y, mY = (0, 1, 0), (0, -1, 0)
IC, IE = [], []                     # insertos do carro e do extrusor: (topo, direção de fora)
X0, X1, ZT, CH, YF = -23.9, 28.1, 287.3, 4., -28.7          # lados, topo, chanfro e junta, iguais no carro e no corpo
NF = 'Faces alinhadas'
YS = -45.746          # junta do corpo com a tampa
def resguardo(o, lado):
    """defletor do ar da ventoinha: face ao centro e duas inclinadas; metade no corpo (lado 1), metade na tampa (-1)"""
    q = Nos(o, 'Resguardo do hotend'); m = -46.; T_, B_, F_ = m + 4.4 * lado, m + 10.3 * lado, m + 2.4 * lado; XT = -6.
    q.mais.append(q.casco([(x, y, 198.4) for x in (XT, XT - 1.6) for y in (YS, T_)] + [(XT, y, 190.6) for y in (YS, B_)] + [(XT, B_, 192.5), (XT - 2.5, B_, 191.)] + [(-13.5, y, 187.6) for y in (YS, F_)], 'Resguardo'))
    if lado == 1: q.mais.append(q.casco([(x, y, z + d) for x, y, z in ((-13.5, -43.6, 187.6), (-13.5, -37.8, 187.6), (-7.9, -37.8, 189.84)) for d in (0, .8)], 'Resguardo, canto com o braço'))      # tapa a cova que ficava na aresta
    q.fecha()
# ------------------------------------------------ carro do X
abre(PE + 'bear_carro_x.blend'); o = bpy.data.objects['Bear - Carro X']; q = Nos(o, NF); YB, YR, ZR, ZC = -20.9, -12.4, 256.2, 264.65
q.mais += [q.caixa((X0, YF, 250.), (-22.1, YB, ZT - CH), 'Lado esquerdo da chapa'), q.casco([(x, y, z) for y in (YF, YB) for x, z in ((X0, ZT - CH), (X0 + CH, ZT), (-18.3, ZT), (-22.1, 283.))], 'Chanfro do topo, esquerda'),
           q.caixa((X0, YF, 230.), (-22.2, -23.6, 250.5), 'Lado esquerdo'), q.caixa((X0, -23.8, 227.5), (-22.8, -22.5, 250.5), 'Lado esquerdo, junto ao rolamento'), q.caixa((X0, -26., 227.5), (-22.2, -23.6, 231.), 'Lado esquerdo, junto aos cabos'), q.caixa((26.6, YF, 218.7), (X1, -22.9, 251.2), 'Lado direito'), q.caixa((27., -23.5, 250.), (X1, YB, 251.2), 'Lado direito, em cima'),
           q.casco([(x, YB - .3, 250.2) for x in (X0, X1)] + [(x, y, ZC) for x in (X0, X1) for y in (YB, YB - .3)] + [(X0, YR, 250.2), (X0 + 6, YR, ZR), (X1 - 6, YR, ZR), (X1, YR, 250.2)], 'Chanfro grande das costas')]
q.menos += [q.prisma(X0 - 2, X1 + 2, [(YB, ZC), (YR, ZR), (YR + 5, ZR), (YR + 5, ZT + 4), (YB, ZT + 4)], 'Placa que sobressaía'), q.cil((2.676, -24.05, 267.728), Y, 0, 9, 3.1, 'Cabeça do parafuso do BMG')]
for a, s_ in ((X0, 1), (X1, -1)):      # o que sobrava da placa nos cantos do chanfro
    P3 = [V((a, YB, ZC)), V((a + 6 * s_, YR, ZR)), V((a, YR, 250.2))]; k = (P3[1] - P3[0]).cross(P3[2] - P3[0]).normalized(); k = k if k.y > 0 else -k; q.menos.append(q.casco([tuple(x + k * d) for x in P3 for d in (0, 5)], 'Canto do chanfro grande'))
# 10:47: por baixo, as três arestas do corpo (rampa, face do braço, rampa) descem num só chanfro até à aresta Y -22,4 Z 185 do carro
q.menos.append(q.prisma(-17., 21., [(-29.7, 189.925), (-22.4, 185.), (-22.4, 180.), (-29.7, 180.)], 'Chanfro por baixo'))
q.depois.append(q.casco([(-7.5, YF, 189.25), (-7.5, YF, 191.), (-11.65, YF, 185.1), (-15.4, YF, 185.1), (-15.4, YF, 191.), (-10., -22.4, 185.), (-13.6, -22.4, 185.), (-10., -22.4, 187.2), (-13.6, -22.4, 187.2), (-15.4, -23.5, 187.5), (-15.4, -23.5, 189.)], 'Canto do chanfro por baixo'))
for xa, xb, zb, xc in ((17.1, 19.6, 187.97, 17.8),):
    q.depois.append(q.casco([(xa, YF, 189.25), (xa, YF, 191.), (xb, YF, zb), (xb, YF, 191.), (xc, -22.4, 185.), (xc, -22.4, 187.2), (xb, -23.5, 187.5), (xb, -23.5, 189.)], 'Canto do chanfro por baixo'))
q.fecha()
q = Nos(o, NM); q.furos()
for n, x, z, y in (('em baixo, esquerda', -7.449, 212.572, -20.4), ('em baixo, direita', 12.553, 212.572, -20.4), ):
    q.mais.append(q.cil((x, y, z), mY, 0, 4.6, 3.5, 'Porca ' + n)); q.inserto((x, y, z), mY, n, 9.); IC.append(((x, y, z), Y))
for n, x in (('orelha esquerda', -16.449), ('orelha direita', 23.76)):      # 10:59: entram pela face do corpo e não se veem por trás; M3x8
    p = (x, YF, 281.271); q.mais += [q.cil((x, YB, 281.271), mY, 0, 4.6, 3.5, 'Porca ' + n), q.cil(p, Y, .05, 7.8, 2.1, 'Furo antigo ' + n)]; q.inserto(p, Y, n, 0, .2); IC.append((p, mY))
for n, x, z in (('traseira, meio', 2.1, 220.), ('traseira, cima esquerda', -10.9, 230.4), ('traseira, cima direita', 15.1, 230.4)):
    q.mais += [q.cil((x, -28.7, z), Y, 0, 7.6, 3.55, 'Porca ' + n), q.cil((x, -28.7, z), Y, 0, 1., 4.05, 'Boca da porca ' + n)]
    q.menos.append(q.cil((x, -26., z), mY, -.01, 3.2, 2.6, 'Entrada ' + n)); q.inserto((x, -26., z), Y, n, 14.); IC.append(((x, -26., z), mY))
q.menos.append(q.caixa((-24.5, -29.2, 225.), (-6.5, -26., 230.), 'Passagem dos cabos'))
for x in (-7.9, 12.1):              # porcas quadradas de baixo: o inserto entra pela face da traseira
    q.mais.append(q.caixa((x - 2.85, -17.65, 181.95), (x + 2.85, -14.9, 188.5), 'Porca quadrada')); q.inserto((x, -12.4, 185.), mY, 'traseira, baixo', 6.5); IC.append(((x, -12.4, 185.), Y))
for x in (-10.9, 15.1):             # as de cima entram pela frente, mais longe do rolamento
    a = [(-17.85, 249.65), (-14.9, 249.65), (-14.9, 255.9), (-12.4, 255.9), (-12.4, 256.2), (-17.8, 258.2), (-17.85, 258.2)]; q.mais.append(q.prisma(x - 2.85, x + 2.85, a, 'Porca quadrada')); q.mais.append(q.cil((x, -12.4, 252.7), mY, .05, 6, 2.3, 'Furo antigo'))
    q.inserto((x, -28.7, 252.7), Y, 'traseira, cima', 17.); IC.append(((x, -28.7, 252.7), mY))
D = V((0, math.sin(1.4), math.cos(1.4))); p = V((2.1, 26., 191.76)) - D * 31.4; q.menos.append(q.cil(p, -D, -1.6, INS + .3, q.di, 'Inserto da guia dos cabos')); IC.append((tuple(p), tuple(D)))
q.fecha()
grava(PE + 'bear_carro_x.blend', 'porcas trocadas por insertos M3x5,7 (modificador "Insertos M3") com a passagem dos parafusos. Lados e topo à face do corpo (modificador "Faces alinhadas"), costas lisas com chanfro de 8,5 mm.')
# ------------------------------------------------ corpo
abre(PE + 'dissed_corpo.blend'); o = bpy.data.objects['DissEd - Corpo do extrusor']; b = bpy.data.objects['Encaixe do berço - base']
for v in b.data.vertices:
    if abs(v.co.z - 197.42) < .01: v.co.z = 197.57
# 11:12: os fios dos ímanes saem por cima, num canal aberto; os furos antigos por baixo ficam como opção, desligados
eb = o.modifiers['Encaixe do berço'].node_group; sk = eb.interface.new_socket('Fios por baixo (furos antigos)', in_out='INPUT', socket_type='NodeSocketBool'); sk.default_value = False; getattr(o.modifiers['Encaixe do berço'].properties.inputs, sk.identifier).value = False
for n in ('Transform Geometry.002', 'Transform Geometry.005'):
    l = eb.nodes[n].outputs[0].links[0]; para = l.to_socket; eb.links.remove(l); w = eb.nodes.new('GeometryNodeSwitch'); w.input_type = 'GEOMETRY'; eb.links.new(next(x for x in next(k for k in eb.nodes if k.bl_idname == 'NodeGroupInput').outputs if x.identifier == sk.identifier), w.inputs[0]); eb.links.new(eb.nodes[n].outputs[0], w.inputs[2]); eb.links.new(w.outputs[0], para)
q = Nos(o, NF); YO = -40.56          # a orelha esquerda vai até à beira da prateleira (era -34,75)
q.mais += [q.prisma(X0, -22.3, [(YF, 232.6), (YF, 275.27), (-40.56, 275.27), (-38.75, 272.6), (-38.75, 232.6)], 'Lado esquerdo'), q.prisma(X0, -22.3, [(YF, 275.), (YF, ZT - CH), (YO, ZT - CH), (YO, 275.)], 'Orelha esquerda, lado'), q.casco([(x, y, z) for y in (-34.5, YO) for x, z in ((-22.5, 275.), (-22.5, 283.), (-18.4, 287.1), (-11., 287.1), (-11., 275.))], 'Orelha esquerda, para a frente'),
           q.casco([(x, y, z) for y in (YF, YO) for x, z in ((X0, ZT - CH), (X0, 283.1), (-22.3, 283.1), (-18.3, 287.1), (-18.3, ZT), (X0 + CH, ZT))], 'Orelha esquerda, chanfro'), q.caixa((-19., YO, 286.9), (-11., YF, ZT), 'Orelha esquerda, topo'),
           q.casco([(x, y, z) for y in (YF, -35.2) for x, z in ((27.6, 224.26), (27.795, 224.26), (X1, 224.56), (X1, 262.), (27.6, 262.))], 'Lado direito'), q.prisma(27.6, X1, [(YF, 261.45), (YF, ZT - CH), (-43.65, ZT - CH), (-43.65, 261.45)], 'Orelha direita, lado'),
           q.casco([(x, y, z) for y in (YF, -43.65) for x, z in ((X1, ZT - CH), (X1, 283.1), (27.6, 283.1), (23.6, 287.1), (23.6, ZT), (X1 - CH, ZT))], 'Orelha direita, chanfro'), q.caixa((18.55, -43.65, 286.9), (24., YF, ZT), 'Orelha direita, topo'),
           q.casco([(x, y, z) for y in (YF, -38.4) for x, z in ((-17.8, 185.1), (-11.65, 185.1), (-7.5, 189.25), (17.1, 189.25), (17.1, 190.), (14.6, 191.), (-7., 191.), (-17.8, 186.5))], 'Braço por baixo, sem degraus')]      # 10:45: a face de baixo vai de uma rampa à outra; a rampa da esquerda desce 1,25 mm para dar parede ao inserto da ventoinha (11:05)
q.fecha(o.modifiers.find('Material de impressão'))
q = Nos(o, NM); q.furos(); HF = -19.95; cx6 = q.entrada('Caixa da cabeça (mm)', 6.3, 5.8, 7.5, 'Parafusos M3x8 das orelhas, sem anilha')
for x, y in ((-16.449, YO), (23.76, -43.65)): q.menos += [q.cil((x, -31., 281.271), mY, 0, -31. - y + 1, cx6, 'Caixa da orelha'), q.cil((x, -28., 281.271), mY, 0, 4, q.pa, 'Passagem da orelha')]
q.mais += [q.cil((2.676, -35.2, 267.728), Y, 0, 4.1, 3.62, 'Porca do BMG'), q.cil((2.676, -35.2, 267.728), Y, 0, .6, 4.3, 'Boca da porca do BMG'), q.cil((-18.362, -28.7, 234.757), mY, 0, 10.3, 3.5, 'Porca da tampa')]
q.inserto((2.676, -35.2, 267.728), Y, 'do BMG', 8.); IE.append(((2.676, -35.2, 267.728), mY))
q.inserto((-18.362, -28.7, 234.757), mY, 'da tampa, em cima', 18.); IE.append(((-18.362, -28.7, 234.757), Y))
q.inserto((21.409, -54.82, 192.427), Y, 'da tampa, em baixo'); IE.append(((21.409, -54.82, 192.427), mY))
for z in (189.572, 221.572): q.inserto((HF, -32.75, z), (1, 0, 0), 'da ventoinha', 7.8, .1); IE.append(((HF, -32.75, z), (-1, 0, 0)))
for x in (-.627, 6.673): q.mais.append(q.cil((x, -28.7, 213.821), mY, 0, 13.6, 2.1, 'Furo antigo do hotend')); q.inserto((x, -28.7, 213.821), mY, 'do hotend', 14.5); IE.append(((x, -28.7, 213.821), Y))
FX0, FX1, FZ, FT = 21.8, 25.3, 193.8, 197.57      # canal dos fios: 3,5 mm de largura, aberto em cima e atrás
q.menos += [q.caixa((FX0, -45.6, FZ), (FX1, -27.5, FT + 1), 'Canal dos fios dos ímanes'), q.casco([(FX0, y, FT - 1) for y in (-45.6, -27.5)] + [(FX1, y, FT - 1) for y in (-45.6, -27.5)] + [(x, y, z) for x in (FX0 - 1, FX1 + 1) for y in (-46.6, -27.5) for z in (FT, FT + .6)], 'Canal dos fios, boca com chanfro')]
q.menos += [q.caixa((FX1 - .2, y - 1., FZ + .2), (26.5, y + 1., FT + .5), 'Passagem do íman ao canal') for y in (-44.1, -34.9)]
q.fecha(); resguardo(o, 1); o.modifiers.move(o.modifiers.find('Material de impressão'), len(o.modifiers) - 1); grava(PE + 'dissed_corpo.blend', 'lados e topo à face do carro do X (modificador "Faces alinhadas"). Insertos M3x5,7 no lugar das porcas, nos dois furos da ventoinha, nos dois do hotend e no da tampa em baixo. Bloco dos ímanes 0,15 mm mais alto, à face da peça ao lado (Z 197,57). Resguardo do hotend: defletor que leva o ar da ventoinha às alhetas e o tira do bloco quente; fica a 4,8 mm do bloco e a 0,8 mm do dissipador.')
# ------------------------------------------------ tampa
abre(PE + 'dissed_tampa.blend'); o = bpy.data.objects['DissEd - Tampa do extrusor']; q = Nos(o, 'Abertura do hotend')
fi = q.entrada('Filete dos cantos (mm)', 5., .5, 7.9, 'Os dois cantos da frente'); r = 8.095; cx, cy = 2.551, -45.748; k = (59.78 - 58.38) / 3.; zt = 221.321; f = lambda z: -58.38 - (221.3 - z) * k      # frente inclinada
zb = 218.25; E = [(cx - r - .6, cx - r + 6), (cx + r - 6, cx + r + .6)]
for a, c in E: q.mais.append(q.casco([(x, f(z) + d, z) for x in (a, c) for z in (zb, zt) for d in (-1., 6.)], 'Canto'))
# cortador: retângulo com dois cantos redondos, inclinado como a frente
cu = q.n('GeometryNodeCurvePrimitiveQuadrilateral'); cu.inputs['Width'].default_value = 2 * r; cu.inputs['Height'].default_value = 30.
fc = q.n('GeometryNodeFilletCurve'); fc.inputs['Mode'].default_value = 'Poly' if 'Mode' in fc.inputs else None; fc.inputs['Count'].default_value = 24; q.K(cu.outputs[0], fc.inputs['Curve']); q.K(fi, fc.inputs['Radius'])
en = q.n('GeometryNodeFillCurve'); q.K(fc.outputs[0], en.inputs['Curve']); en.inputs['Mode'].default_value = 'N-gons'
ex = q.n('GeometryNodeExtrudeMesh'); q.K(en.outputs[0], ex.inputs['Mesh']); ex.inputs['Offset'].default_value = (0, 0, 1); ex.inputs['Offset Scale'].default_value = 6.; ex.inputs['Individual'].default_value = False
fl = q.n('GeometryNodeFlipFaces'); q.K(en.outputs[0], fl.inputs[0]); jo = q.n('GeometryNodeJoinGeometry'); q.K(ex.outputs['Mesh'], jo.inputs[0]); q.K(fl.outputs[0], jo.inputs[0]); mg = q.n('GeometryNodeMergeByDistance'); q.K(jo.outputs[0], mg.inputs[0])
po = q.n('GeometryNodeInputPosition'); sx = q.n('ShaderNodeSeparateXYZ'); q.K(po.outputs[0], sx.inputs[0]); mu = q.n('ShaderNodeMath', operation='MULTIPLY'); mu.inputs[1].default_value = k; q.K(sx.outputs[2], mu.inputs[0]); cb = q.n('ShaderNodeCombineXYZ'); q.K(mu.outputs[0], cb.inputs[1]); sp = q.n('GeometryNodeSetPosition'); q.K(mg.outputs[0], sp.inputs[0]); q.K(cb.outputs[0], sp.inputs['Offset'])
z0 = 217.; t = q.n('GeometryNodeTransform'); t.label = 'Abertura tangente ao arco'; q.K(sp.outputs[0], t.inputs[0]); t.inputs['Translation'].default_value = (cx, f(z0) + 15., z0); q.menos.append(t.outputs[0])
q.fecha()
q = Nos(o, NM); q.furos()
q.inserto((HF, -64.75, 221.572), (1, 0, 0), 'da ventoinha', 7.8, .1); IE.append(((HF, -64.75, 221.572), (-1, 0, 0)))
q.menos.append(q.cil((HF, -64.75, 189.572), (1, 0, 0), -.05, 7.5, q.pa, 'Passagem para a conduta do ar'))      # este parafuso prende a conduta: o inserto está nela
q.inserto((4.811, -68.7, 213.721), Y, 'do suporte da turbina', 0, .3); IE.append(((4.811, -68.7, 213.721), mY))
q.fecha(); q = Nos(o, 'Abertura lateral do ar')      # fica como está; só abre mais quando uma medida sobe
r2 = math.sqrt(2); lg = q.entrada('Largura (mm)', 4., 4., 7., 'Medida a direito, entre as duas paredes; 4 é a de origem'); al = q.entrada('Altura (mm)', 23., 23., 24., '23 é a de origem')
cu = q.n('GeometryNodeCurvePrimitiveQuadrilateral'); q.K(lg, cu.inputs['Width']); q.K(al, cu.inputs['Height']); fc = q.n('GeometryNodeFilletCurve'); fc.inputs['Mode'].default_value = 'Poly'; fc.inputs['Count'].default_value = 24; fc.inputs['Radius'].default_value = 1.9; q.K(cu.outputs[0], fc.inputs['Curve'])
en = q.n('GeometryNodeFillCurve'); q.K(fc.outputs[0], en.inputs['Curve']); en.inputs['Mode'].default_value = 'N-gons'; ex = q.n('GeometryNodeExtrudeMesh'); q.K(en.outputs[0], ex.inputs['Mesh']); ex.inputs['Offset'].default_value = (0, 0, 1); ex.inputs['Offset Scale'].default_value = 17.; ex.inputs['Individual'].default_value = False
fl = q.n('GeometryNodeFlipFaces'); q.K(en.outputs[0], fl.inputs[0]); jo = q.n('GeometryNodeJoinGeometry'); q.K(ex.outputs['Mesh'], jo.inputs[0]); q.K(fl.outputs[0], jo.inputs[0]); mg = q.n('GeometryNodeMergeByDistance'); q.K(jo.outputs[0], mg.inputs[0])
# x do perfil para (1,-1,0), y para cima, comprimento para (1,1,0); a parede da esquerda não mexe
from mathutils import Matrix
me_ = q.metade(lg); cx_ = q.n('ShaderNodeCombineXYZ'); q.K(me_, cx_.inputs[0]); t1 = q.n('GeometryNodeTransform'); q.K(mg.outputs[0], t1.inputs[0]); q.K(cx_.outputs[0], t1.inputs['Translation'])
n_, d_ = V((1, -1, 0)) / r2, V((1, 1, 0)) / r2; M_ = Matrix((n_, V((0, 0, -1)), d_)).transposed(); t2 = q.n('GeometryNodeTransform'); q.K(t1.outputs[0], t2.inputs[0]); t2.inputs['Rotation'].default_value = M_.to_euler(); t2.inputs['Translation'].default_value = n_ * (57.97 / r2) + d_ * -57. + V((0, 0, 206.1)); assert M_.determinant() > 0
c1, c2 = q.n('FunctionNodeCompare', operation='GREATER_THAN'), q.n('FunctionNodeCompare', operation='GREATER_THAN'); q.K(lg, c1.inputs[0]); c1.inputs[1].default_value = 4.001; q.K(al, c2.inputs[0]); c2.inputs[1].default_value = 23.001; ou = q.n('FunctionNodeBooleanMath', operation='OR'); q.K(c1.outputs[0], ou.inputs[0]); q.K(c2.outputs[0], ou.inputs[1])
sv = q.n('GeometryNodeSwitch', input_type='GEOMETRY'); q.K(ou.outputs[0], sv.inputs[0]); q.K(t2.outputs[0], sv.inputs[2]); q.menos.append(sv.outputs[0])
q.fecha(); resguardo(o, -1); grava(PE + 'dissed_tampa.blend', 'abertura do hotend com os lados tangentes ao arco do corpo e filetes de 5 mm (modificador "Abertura do hotend"); insertos M3x5,7 na ventoinha e no suporte da turbina; metade do resguardo do hotend.')
# ------------------------------------------------ conduta do ar
abre(PE + 'prusa_conduta_ventoinha.blend'); o = bpy.data.objects['Prusa - Conduta da ventoinha']; q = Nos(o, NM); q.solver = 'MANIFOLD'; q.furos(); p = (-13.43, -64.75, 189.572)
import bmesh      # a malha de origem tem um triângulo em falta: tapa-se nos nós, para os cortes saírem fechados
bm = bmesh.new(); bm.from_mesh(o.data); ab = [e for e in bm.edges if len(e.link_faces) == 1]; assert len(ab) == 3
lo = ab[0].link_loops[0]; A_, B_ = lo.link_loop_next.vert, lo.vert; C_ = next(v for e in ab for v in e.verts if v not in (A_, B_)); tri = [v.co.copy() for v in (A_, B_, C_)]; bm.free()
ci = q.n('GeometryNodeMeshCircle', fill_type='NGON'); ci.label = 'Triângulo em falta'; ci.inputs['Vertices'].default_value = 3; w = ci.outputs[0]
for i_, c_ in enumerate(tri):
    ix = q.n('GeometryNodeInputIndex'); eq = q.n('FunctionNodeCompare', data_type='INT', operation='EQUAL'); q.K(ix.outputs[0], next(k for k in eq.inputs if k.type == 'INT')); [k for k in eq.inputs if k.type == 'INT'][1].default_value = i_
    sp = q.n('GeometryNodeSetPosition'); q.K(w, sp.inputs[0]); q.K(eq.outputs[0], sp.inputs['Selection']); ve = q.n('FunctionNodeInputVector'); ve.vector = c_; q.K(ve.outputs[0], sp.inputs['Position']); w = sp.outputs[0]
no_ = (tri[1] - tri[0]).cross(tri[2] - tri[0]); jo = q.n('GeometryNodeJoinGeometry'); q.K(q.gi.outputs['Peça'], jo.inputs[0]); q.K(w, jo.inputs[0]); mg = q.n('GeometryNodeMergeByDistance'); mg.inputs['Distance'].default_value = .00005; q.K(jo.outputs[0], mg.inputs[0]); q.base = mg.outputs[0]
q.mais += [q.prisma(-11.5, -9.1, [(-68.3, 186.5), (-68.3, 192.9), (-63.133, 192.9), (-59.209, 189.465), (-59.209, 187.053), (-59.187, 186.787), (-59.187, 186.5)], 'Porca'), q.cil(p, (1, 0, 0), .02, 6., 2.1, 'Furo antigo')]
q.menos.append(q.cil(p, (1, 0, 0), -.05, 7., q.di, 'Inserto')); IE.append((p, (-1, 0, 0)))
# 11:23: folga de 0,2 à tampa em todas as faces do encaixe, menos na que o parafuso aperta (X -13,45)
fz = lambda x: 187.33 + .5355 * (x + 13.45) - .227; xc = lambda a, b, ya, yb: q.casco([(x, y, z) for y in (ya, yb) for x, z in ((a, fz(a)), (b, fz(b)), (a, fz(a) + 1.), (b, fz(b) + 1.))], 'Ombro')
q.menos += [xc(-15.6, -13.449, -70.5, -56.), xc(-15.6, -11.2, -59.3, -56.), q.casco([(x, y, z) for x in (-13.6, -11.2) for y, z in ((-59.45, fz(x)), (-59.1, fz(x)), (-59.45, 190.6), (-59.1, 190.6))], 'Frente, junto à lingueta'),
            q.prisma(-11.21, -7.3, [(-59.45, 187.6), (-59.15, 187.), (-59.1, 187.), (-59.1, 190.6), (-59.45, 190.6)], 'Frente'), q.caixa((-13.6, -70.5, 194.37), (-7.3, -58., 195.), 'Topo')]
q.fecha(); grava(PE + 'prusa_conduta_ventoinha.blend', 'folga de 0,2 mm à tampa no encaixe, menos na face que o parafuso aperta; inserto M3x5,7 no lugar da porca; prende com o parafuso de baixo da ventoinha do hotend, agora M3x30.')
# ------------------------------------------------ traseiras da Bear
NR = 'Sem rasgo do sensor de filamento'
abre(PE + 'bear_traseira_canal_largo_cima.blend'); o = bpy.data.objects['Bear - Traseira do carro X (canal largo) - cima']; q = Nos(o, NR, False)
q.mais += [q.prisma(56.6, 68.6, [(-33.1, 0), (-34.1, 1.), (-34.1, 7.8), (-25.75, 7.8), (-25.75, 0)], 'Topo'), q.prisma(61.3, 70.2, [(-27, 0), (-8.1, 0), (-5.3, 2.8), (-5.3, 3.5), (-27, 3.5)], 'Rasgo')]
q.fecha(0); grava(PE + 'bear_traseira_canal_largo_cima.blend', 'rasgo do cabo do sensor de filamento fechado; chanfros iguais.')
abre(PE + 'bear_traseira_canal_largo_baixo.blend'); o = bpy.data.objects['Bear - Traseira do carro X (canal largo) - baixo']; q = Nos(o, NR, False); d = 5.      # a malha está 5 mm afastada, para imprimir
cant = [(-3, 0), (-5, 2.8), (-5, 4.3)]
q.mais += [q.prisma(66.6, 72.3, [(y + d, z) for y, z in cant + [(6, 4.3), (6, 0)]], 'Rasgo, ao lado do parafuso'), q.prisma(65.8, 72.3, [(y + d, z) for y, z in cant + [(-1.3, 4.3), (-1.3, 0)]], 'Rasgo, em cima'), q.prisma(63.2, 72.3, [(y + d, z) for y, z in ((5.2, 0), (5.2, 4.3), (13.9, 4.3), (13.9, 0))], 'Rasgo, em baixo')]
q.menos += [q.cil((63.6, 17.1 + d, 0), (0, 0, 1), -.5, 4.6, 5., 'Abertura do cabo', lados=92), q.cil((63.6, 17.1 + d, 0), (0, 0, 1), -.2, .3, 5.5, 'Chanfro da abertura', 5., 92)]
q.fecha(0); grava(PE + 'bear_traseira_canal_largo_baixo.blend', 'rasgo do cabo do sensor de filamento fechado; a abertura do cabo de baixo e os chanfros ficam iguais.')
# ------------------------------------------------ ferragens
abre(R + 'eixo_x_extrusor.blend'); O = bpy.data.objects
def rot(d): return V(d).normalized().to_track_quat('Z', 'Y').to_euler()
def le(ob): return [(tuple(v.co), tuple(a.vector)) for v, a in zip(ob.data.vertices, ob.data.attributes['rot'].data)]
def poe(ob, L):
    ob.data.clear_geometry(); ob.data.from_pydata([p for p, _ in L], [], []); a = ob.data.attributes.get('rot') or ob.data.attributes.new('rot', 'FLOAT_VECTOR', 'POINT')
    for i, (_, r_) in enumerate(L): a.data[i].vector = r_
def novo(nome, modelo, peca, L):
    m = O[modelo]; x = m.copy(); x.data = m.data.copy(); x.name = x.data.name = nome; [c.objects.link(x) for c in m.users_collection]; x.modifiers[0].properties.inputs.Socket_2.value = next(k for k in O if k.library and k.name == peca); poe(x, L); return x
if not any(k.library and k.name == 'Parafuso M3x8' for k in O):
    with bpy.data.libraries.load('//biblioteca.blend', link=True) as (de, pa): pa.objects = ['Parafuso M3x8']
def esconde(n): O[n].hide_viewport = O[n].hide_render = True
E12, E25, EB25, EB20 = 'Extrusor - Parafuso M3x12', 'Extrusor - Parafuso M3x25', 'Extrusor - Bossard 3x25 dos ventiladores', 'Extrusor - Bossard 3x20 dos ventiladores'
poe(O[E12], le(O[E12]) + [((21.409, -61.7, 192.427), rot(mY))])
for n in [k.name for k in O if k.name.startswith('Extrusor - Parafuso') and 'rot' in getattr(k.data, 'attributes', {})]:      # o do BMG encosta 0,3 mm mais fundo, para a cabeça ficar à face
    l = le(O[n])
    if any(abs(p[0] - 2.676) < .05 and abs(p[2] - 267.728) < .05 for p, _ in l): print('#bmg', n, [p for p, _ in l if abs(p[0] - 2.676) < .05 and abs(p[2] - 267.728) < .05]); poe(O[n], [((p[0], p[1] - .3, p[2]) if abs(p[0] - 2.676) < .05 and abs(p[2] - 267.728) < .05 else p, r_) for p, r_ in l])
b = le(O[EB25]); poe(O[E25], le(O[E25]) + [((-37.45, p[1], p[2]), rot((-1, 0, 0))) for p, _ in b[:4] if not (abs(p[1] + 64.75) < .1 and p[2] < 200)]); poe(O[EB20], le(O[EB20]) + [b[4]]); esconde(EB25)
novo('Extrusor - Parafuso M3x35', 'Extrusor - Parafuso M3x30', 'Parafuso M3x35', le(O['Extrusor - Parafuso M3x30'])); poe(O['Extrusor - Parafuso M3x30'], [((-37.45, -64.75, 189.572), rot((-1, 0, 0)))])
novo('Extrusor - Parafuso M3x10', E12, 'Parafuso M3x10', [((4.811, -73.2, 213.721), rot(mY))])
novo('Extrusor - Parafuso M3x20', E12, 'Parafuso M3x20', [((x, -49.93, 213.821), rot(mY)) for x in (-.627, 6.673)])
c = le(O['Carro Bear - Parafuso M3x10']); novo('Carro Bear - Parafuso M3x20', 'Carro Bear - Parafuso M3x10', 'Parafuso M3x20', c[:2]); poe(O['Carro Bear - Parafuso M3x10'], c[2:])
novo('Extrusor - Inserto M3x5,7', E12, 'Inserto M3x5,7', [(p, rot(d)) for p, d in IE]); novo('Carro Bear - Inserto M3x5,7', 'Carro Bear - Parafuso M3x10', 'Inserto M3x5,7', [(p, rot(d)) for p, d in IC])
for n in ('Extrusor - Parafuso M3x16', 'Extrusor - Parafuso M3x25'): poe(O[n], [k for k in le(O[n]) if abs(k[0][2] - 281.271) > .1])
for k in [k for k in O if 'Anilha M3' in k.name and 'rot' in getattr(k.data, 'attributes', {})]:
    l = [a for a in le(k) if abs(a[0][2] - 281.271) > .1 or a[0][1] > -30]
    if len(l) != len(k.data.vertices): print('#anilhas', k.name, len(k.data.vertices), len(l)); poe(k, l)
novo('Extrusor - Parafuso M3x8', E12, 'Parafuso M3x8', [((x, -31., 281.271), rot(mY)) for x in (-16.449, 23.76)])
for nome, y, cor, dy in (('Extrusor - Fio do íman +', -44.1, (.6, .02, .02, 1), -.75), ('Extrusor - Fio do íman -', -34.9, (.02, .05, .5, 1), .75)):      # 1,2 mm com isolamento (estimado), até à guia dos cabos
    c = bpy.data.curves.new(nome, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .6; c.bevel_resolution = 8; c.resolution_u = 12; c.use_fill_caps = True; sp = c.splines.new('NURBS')
    P = [(27.5, y, 194.5), (25.6, y, 194.5), (23.55 + dy, y, 194.6), (23.55 + dy, max(y + 3, -33.), 194.7), (23.55 + dy, -31.5, 194.9), (23.55 + dy, -30.2, 197.), (23.4 + dy, -30.1, 202.), (23.2 + dy, -30., 206.6), (22.6 + dy, -27., 206.6), (22. + dy, -23., 206.3), (19.5 + dy, -17.5, 206.3), (13., -12.9 + dy * .9, 206.3), (7., -11.5 + dy * .8, 205.5), (2.1 + dy, -7., 204.), (2.1 + dy, -2., 202.)]
    sp.points.add(len(P) - 1); sp.order_u = 3; sp.use_endpoint_u = True
    for k, a in zip(sp.points, P): k.co = (*a, 1); k.radius = .36 if a[0] > 25 else 1.      # dentro do bloco vai só o cobre de 0,43
    m = bpy.data.materials.new(nome); m.diffuse_color = cor; m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = cor; c.materials.append(m); x = bpy.data.objects.new(nome, c); [k.objects.link(x) for k in O[E12].users_collection]
for n in ('Extrusor - Porca de freio M3', 'Carro Bear - Porca M3', 'Carro Bear - Porca quadrada M3'): esconde(n)
grava(R + 'eixo_x_extrusor.blend', '%d insertos M3x5,7 no carro do X e %d no extrusor, no lugar das porcas (escondidas). Parafusos novos: M3x10 no suporte da turbina, M3x12 da tampa ao corpo, M3x20 no hotend (2) e em cima na traseira (2), M3x25 na ventoinha (3) e M3x30 no que prende também a conduta, M3x35 na tampa, M3x8 nas duas orelhas sem anilha. Turbina com dois Bossard 3x20.' % (len(IC), len(IE)))
