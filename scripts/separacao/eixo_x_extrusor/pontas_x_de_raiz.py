"""Pontas do X (x_end_motor e x_end_idler) desenhadas de raiz em Geometry Nodes. Um modificador por peça, medidas como entradas, sem malhas importadas nem moldes.
Eixos de trabalho: U = da face de dentro da peça para fora, V = a partir do eixo dos varões (+ para a frente), Z = a partir do topo. No fim passa às coordenadas da máquina.
Uso: python pontas.py <pasta blender do repositório> <pasta de saída>"""
import bpy, math, sys
SEG = 64
class X:                                        # valor ou saída de nó, com contas
    def __init__(s, k, v): s.k, s.v = k, v
    def _o(a, op, b):
        if not isinstance(a, X) and not isinstance(b, X): raise TypeError
        k = a.k if isinstance(a, X) else b.k; n = k.n('ShaderNodeMath', operation=op); k.put(a, n.inputs[0]); k.put(b, n.inputs[1]); return X(k, n.outputs[0])
    def __add__(a, b): return X._o(a, 'ADD', b)
    __radd__ = __add__
    def __sub__(a, b): return X._o(a, 'SUBTRACT', b)
    def __rsub__(a, b): return X._o(b, 'SUBTRACT', a)
    def __mul__(a, b): return X._o(a, 'MULTIPLY', b)
    __rmul__ = __mul__
    def __truediv__(a, b): return X._o(a, 'DIVIDE', b)
    def __neg__(a): return a * -1.
class K:                                        # construtor de um grupo de nós
    def __init__(s, nome):
        s.g = bpy.data.node_groups.new(nome, 'GeometryNodeTree'); s.N, s.L = s.g.nodes, s.g.links; s.gi = s.N.new('NodeGroupInput'); s.go = s.N.new('NodeGroupOutput'); s.painel = None; s.frame = None
    def n(s, t, lab='', **k):
        x = s.N.new(t); x.label = lab
        for a, b in k.items(): setattr(x, a, b)
        if s.frame: x.parent = s.frame
        return x
    def secao(s, nome): s.frame = s.N.new('NodeFrame'); s.frame.label = nome; s.frame.label_size = 28
    def put(s, v, q):
        if isinstance(v, X): v = v.v
        if hasattr(v, 'is_output'): s.L.new(v, q)
        elif isinstance(v, tuple) and any(isinstance(a, X) for a in v):
            c = s.n('ShaderNodeCombineXYZ'); [s.put(a, b) for a, b in zip(v, c.inputs)]; s.L.new(c.outputs[0], q)
        else: q.default_value = v
    def ent(s, nome, v, tipo='NodeSocketFloat', desc='', sub=None):
        i = s.g.interface.new_socket(nome, in_out='INPUT', socket_type=tipo, parent=s.painel)
        if v is not None: i.default_value = v
        i.description = desc
        if sub: i.subtype = sub
        q = s.gi.outputs[i.identifier] if i.identifier in s.gi.outputs else next(o for o in s.gi.outputs if o.identifier == i.identifier)
        return X(s, q) if tipo in ('NodeSocketFloat', 'NodeSocketInt') else q
    def novo_painel(s, nome, fechado=False): s.painel = s.g.interface.new_panel(nome, default_closed=fechado)
    def saida(s, nome, q): s.g.interface.new_socket(nome, in_out='OUTPUT', socket_type='NodeSocketGeometry'); s.L.new(q, next(i for i in s.go.inputs if i.name == nome))
    def tr(s, g, t=(0., 0., 0.), r=(0., 0., 0.), sc=(1., 1., 1.), lab=''):
        k = s.n('GeometryNodeTransform', lab); s.L.new(g, k.inputs['Geometry']); s.put(t, k.inputs['Translation']); s.put(r, k.inputs['Rotation']); s.put(sc, k.inputs['Scale']); return k.outputs[0]
    def pontos(s, pts):                         # lista de pontos escrita num só nó
        l = s.n('GeometryNodeMeshLine'); l.inputs['Count'].default_value = len(pts)
        w = s.n('GeometryNodeIndexSwitch', 'Pontos', data_type='VECTOR')
        while len(w.index_switch_items) < len(pts): w.index_switch_items.new()
        s.L.new(s.n('GeometryNodeInputIndex').outputs[0], w.inputs['Index'])
        for p, q in zip(pts, w.inputs[1:]): s.put(tuple(float(a) if not isinstance(a, X) else a for a in p), q)
        k = s.n('GeometryNodeSetPosition'); s.L.new(l.outputs[0], k.inputs['Geometry']); s.L.new(w.outputs[0], k.inputs['Position']); return k.outputs[0]
    def junta(s, *q):
        j = s.n('GeometryNodeJoinGeometry'); [s.L.new(a, j.inputs[0]) for a in q]; return j.outputs[0]
    def casco(s, lab, pts, *mais):              # sólido convexo que passa pelos pontos
        c = s.n('GeometryNodeConvexHull', lab); p = s.pontos(pts); s.L.new(s.junta(p, *mais) if mais else p, c.inputs[0]); return c.outputs[0]
    def caixa(s, lab, u, v, z):
        c = s.n('GeometryNodeMeshCube', lab); s.put(tuple(b - a for a, b in (u, v, z)), c.inputs['Size'])
        return s.tr(c.outputs['Mesh'], tuple((a + b) * .5 for a, b in (u, v, z)))
    def cone(s, lab, cen, a, b, ra, rb, eixo='Z'):      # de a até b ao longo do eixo; raio ra em a, rb em b
        c = s.n('GeometryNodeMeshCone', lab); c.inputs['Vertices'].default_value = SEG; s.put(ra, c.inputs['Radius Bottom']); s.put(rb, c.inputs['Radius Top']); s.put(b - a, c.inputs['Depth'])
        g = s.tr(c.outputs['Mesh'], (0., 0., a)); r = {'Z': (0., 0., 0.), 'U': (0., math.pi / 2, 0.), 'V': (-math.pi / 2, 0., 0.)}[eixo]
        t = {'Z': (cen[0], cen[1], 0.), 'U': (0., cen[0], cen[1]), 'V': (cen[0], 0., cen[1])}[eixo]; return s.tr(g, t, r)
    def cil(s, lab, cen, a, b, r, eixo='Z'): return s.cone(lab, cen, a, b, r, r, eixo)
    def gota(s, lab, cen, a, b, r, bico, eixo):         # furo deitado, com bico para imprimir sem suportes
        m = r * .09; f = (lambda p, h, q: (p, cen[0] + h, cen[1] + q)) if eixo == 'U' else (lambda p, h, q: (cen[0] + h, p, cen[1] + q))
        return s.casco(lab, [f(p, h, -bico) for p in (a, b) for h in (m, -m)], s.cil('', cen, a, b, r, eixo))
    def boole(s, op, lab, a, *bs):
        k = s.n('GeometryNodeMeshBoolean', lab, operation=op, solver='MANIFOLD')
        if op == 'DIFFERENCE': s.L.new(a, k.inputs['Mesh 1'])
        else: s.L.new(a, k.inputs['Mesh 2'])
        for b in bs: s.L.new(b, k.inputs['Mesh 2'])
        return k.outputs[0]
    def liga(s, cond, g, senao=None):
        w = s.n('GeometryNodeSwitch', input_type='GEOMETRY'); s.put(cond, w.inputs[0]); s.L.new(g, w.inputs[2])
        if senao is not None: s.L.new(senao, w.inputs[1])
        return w.outputs[0]
    def grupo(s, gr, lab='', **k):
        x = s.n('GeometryNodeGroup', lab); x.node_tree = gr
        for a, b in k.items(): s.put(b, x.inputs[a])
        return x
    def contorno(s, lab, pts, v0, v1, orla0=0., orla1=0.):     # contorno em (U, Z, raio do canto), puxado de v0 a v1; orlas arredondadas nas duas faces
        x = s.pontos([(p[0], p[1], 0.) for p in pts]); l = s.n('GeometryNodeMeshToCurve'); s.L.new(x, l.inputs[0])
        cy = s.n('GeometryNodeSetSplineCyclic'); s.L.new(l.outputs[0], cy.inputs[0]); cy.inputs['Cyclic'].default_value = True
        fr = s.n('GeometryNodeFilletCurve'); s.L.new(cy.outputs[0], fr.inputs[0]); fr.inputs['Mode'].default_value = 'Poly'; fr.inputs['Count'].default_value = 12
        w = s.n('GeometryNodeIndexSwitch', 'Raios', data_type='FLOAT')
        while len(w.index_switch_items) < len(pts): w.index_switch_items.new()
        s.L.new(s.n('GeometryNodeInputIndex').outputs[0], w.inputs['Index'])
        for p, q in zip(pts, w.inputs[1:]): q.default_value = float(p[2]) if len(p) > 2 else 0.
        s.L.new(w.outputs[0], fr.inputs['Radius'])
        fi = s.n('GeometryNodeFillCurve', lab); s.L.new(fr.outputs[0], fi.inputs[0]); fi.inputs['Mode'].default_value = 'N-gons'
        ex = s.n('GeometryNodeExtrudeMesh', mode='FACES'); s.L.new(fi.outputs[0], ex.inputs[0]); ex.inputs['Individual'].default_value = False; ex.inputs['Offset'].default_value = (0., 0., 1.); ex.inputs['Offset Scale'].default_value = v1 - v0
        ff = s.n('GeometryNodeFlipFaces'); s.L.new(fi.outputs[0], ff.inputs[0]); mg = s.n('GeometryNodeMergeByDistance'); s.L.new(s.junta(ex.outputs[0], ff.outputs[0]), mg.inputs[0]); mg.inputs['Distance'].default_value = .0005
        g = mg.outputs[0]
        for z, r in ((0., orla0), (v1 - v0, orla1)):
            if not r: continue
            e = s.n('GeometryNodeInputMeshEdgeVertices'); cs = []
            for q in e.outputs[2:4]:
                sp = s.n('ShaderNodeSeparateXYZ'); s.L.new(q, sp.inputs[0]); c = s.n('FunctionNodeCompare', operation='EQUAL', data_type='FLOAT'); s.L.new(sp.outputs[2], c.inputs[0]); c.inputs[1].default_value = z; next(i for i in c.inputs if i.name == 'Epsilon').default_value = .001; cs.append(c.outputs[0])
            an = s.n('FunctionNodeBooleanMath', operation='AND'); s.L.new(cs[0], an.inputs[0]); s.L.new(cs[1], an.inputs[1])
            b = s.n('GeometryNodeMeshBevel', 'Orla arredondada'); s.L.new(g, b.inputs[0]); s.L.new(an.outputs[0], b.inputs['Selection']); b.inputs['Offset'].default_value = r; b.inputs['Segments'].default_value = 6; g = b.outputs[0]
        # plano (U,Z) -> peça: x=U, y=Z, z=V
        q = s.n('GeometryNodeFlipFaces'); s.L.new(s.tr(s.tr(g, (0., 0., v0)), r=(math.pi / 2, 0., 0.), sc=(1., 1., -1.), lab='Contorno ao alto'), q.inputs[0]); return q.outputs[0]
    def arruma(s):                              # posições: por colunas, dentro de cada secção
        x0 = 0; fr = [f for f in s.N if f.type == 'FRAME'] + [None]
        for f in fr:
            ns = [q for q in s.N if q.type not in ('FRAME', 'GROUP_INPUT', 'GROUP_OUTPUT') and q.parent == f]
            for k, q in enumerate(ns): q.location = (x0 + (k // 9) * 230, -(k % 9) * 260); q.hide = q.bl_idname in ('ShaderNodeMath', 'GeometryNodeInputIndex')
            x0 += (len(ns) // 9 + 2) * 230
        s.gi.location = (-600, 0); s.go.location = (x0, 0)

U0, S, B = None, (11.525, -15.0), (28.53, -15.0)       # fuso e rolamento do Z
ANG = math.radians(57); dU, dV = -math.cos(ANG), -math.sin(ANG); eU, eV = math.sin(ANG), -math.cos(ANG)   # rasgo do aperto e parafusos (perpendiculares)
def ap(s, t, z=None): p = (B[0] + s * dU + t * eU, B[1] + s * dV + t * eV); return p if z is None else (*p, z)
H = 58.0

def coluna(bib):
    """O que é igual nas duas pontas: rolamento do Z com aperto, anel da porca T8 e batente."""
    k = K('Pontas do X - Coluna do Z'); e = k.ent
    I = {}
    for nome, v, d in MED_COL: I[nome] = e(nome, v, 'NodeSocketBool' if isinstance(v, bool) else 'NodeSocketFloat', d)
    mat = k.ent('Material', None, 'NodeSocketMaterial')
    k.secao('Corpo da coluna')
    man = k.cil('Camisa do rolamento', B, -H, 0., 10.91)
    par = k.casco('Ligação à camisa', [(u, v, z) for v in (-17., 0.) for u, z in ((15., -H), (10.8, -H + 4.2), (10.8, 0.), (30., -H), (30., 0.))]); fora = k.caixa('Lado de fora a direito', (28.53, 39.44), (-15., 0.), (-H, 0.))
    conc = k.casco('Concordância com a camisa', [(u, v, z) for u, v in ((16.5, -16.4), (17.31, -17.), (18.4, -19.1), (22, -16.4), (22, -19.1)) for z in (-H, 0)])
    # abas do aperto: contorno (s ao longo do rasgo, z), com as pontas chanfradas
    def aba(lab, perf, t, ponta, tp, meio=None): return k.casco(lab, [ap(s, 0., z) for s, z in perf] + [ap(s, t, z) for s, z in meio or perf] + [ap(s, tp, z) for s, z in ponta])
    cima = [(5, 0), (10.9, 0), (19.15, -8.25), (19.15, -15.75), (10.15, -24.75), (5, -24.75)]; baixo = [(s, -H - z) for s, z in cima]
    cp = [(5, 0), (9.0, 0), (17.27, -8.27), (17.27, -15.73), (8.25, -24.75), (5, -24.75)]; bp = [(s, -H - z) for s, z in cp]
    cn = [(5, 0), (16.4, 0), (16.4, -1.79), (19.15, -4.54), (19.15, -15.75), (10.15, -24.75), (5, -24.75)]; cnp = [(5, 0), (16.4, 0), (16.77, -2.9), (16.77, -16.72), (9.0, -24.5), (5, -24.75)]
    bn = [(5, -H), (10.9, -H), (19.15, -49.75), (19.15, -42.25), (10.15, -33.25), (5, -33.25)]; bnp = [(5, -H), (9.95, -H), (16.77, -50.72), (16.77, -41.28), (8.75, -33.25), (5, -33.25)]
    A = [aba('Aba de cima, lado da cabeça', cima, 5.43, cp, 7.), aba('Aba de baixo, lado da cabeça', baixo, 5.43, bp, 7.), aba('Aba de cima, lado do fuso', cima, -5.45, cnp, -7., cn), aba('Aba de baixo, lado do fuso', bn, -5.45, bnp, -7.)]
    lg = [k.casco('Aba até à cava do fuso', [ap(s, t, z) for t in (-6.5, -11) for s, z in q]) for q in (((4, 0), (12.3, 0), (12.3, -21.2), (9., -24.5), (4, -24.5)), ((4, -H), (9.95, -H), (12.3, -55.65), (12.3, -36.8), (8.75, -33.25), (4, -33.25)))]
    corpo = k.boole('UNION', 'Coluna', man, par, fora, conc, *A, *lg)
    cava = k.cil('Cava do fuso e da porca T8', (8.88, -16.95), -H - 1, -I['Porca T8: altura do anel (mm)'], I['Cava do fuso: diâmetro (mm)'] / 2)
    anel = k.cil('Anel da porca T8', S, -I['Porca T8: altura do anel (mm)'], 0., I['Porca T8: diâmetro do anel (mm)'] / 2)
    k.saida('Soma', k.boole('UNION', 'Com o anel', k.boole('DIFFERENCE', 'Sem a cava', corpo, cava), anel))
    k.secao('Furos do rolamento e da porca T8')
    r = I['Rolamento: diâmetro do furo (mm)'] / 2; fundo = I['Batente: altura (mm)'] - H
    C = [k.cil('Furo do rolamento', B, fundo, 1., r), k.cone('Entrada do rolamento', B, -2.2, .01, r, r + .25), k.cone('Chanfro da entrada', B, -.25, .01, r + .2, r + .46), k.cil('Furo do batente', B, -H - 1, fundo + .01, I['Batente: diâmetro interior (mm)'] / 2)]
    h = I['Rasgo do aperto: largura (mm)'] / 2; c = k.n('GeometryNodeMeshCube', 'Rasgo do aperto'); k.put((24., I['Rasgo do aperto: largura (mm)'], H + 2), c.inputs['Size'])
    C.append(k.tr(c.outputs[0], ap(12., 0., -H / 2), (0., 0., math.atan2(dV, dU))))
    C.append(k.cil('Passagem do corpo da porca T8 e do fuso', S, -H - 1, 1., I['Porca T8: furo do corpo (mm)'] / 2))
    dd = I['Porca T8: entre parafusos (mm)'] / 2 * math.sqrt(.5); fr2 = I['Porca T8: furo da rosca (mm)']; pr = I['Porca T8: fundo do furo (mm)']
    for sg in (1, -1):
        cu, cv = S[0] + dd * sg, S[1] + dd * sg; C.append(k.cil('Furo Bossard da porca T8', (cu, cv), -pr, 1., fr2 / 2))
        C.append(k.grupo(bib, 'Filete da entrada', **{'Entrada (mm)': (cu, cv, 0.), 'Direção': (0., 0., -1.), 'Filete (mm)': I['Filete na boca dos furos Bossard (mm)'], 'Furo (mm)': fr2, 'Material': mat}).outputs[0])
    k.secao('Aperto do rolamento: parafusos M3 com porca')
    def parte(g, z): return k.tr(g, ap(11.545, 0., z), (0., 0., math.atan2(eV, eU)))    # eixo U local = eixo do parafuso, da porca para a cabeça
    for z in (-12.1, -46.1):
        a = I['Aperto: assento da cabeça (mm)']; C.append(parte(k.gota('Cabeça do parafuso', (0., 0.), a, 14., I['Aperto: furo da cabeça (mm)'] / 2, I['Aperto: furo da cabeça (mm)'] / 2 * 1.12, 'U'), z))
        C.append(parte(k.cil('Passagem do M3', (0., 0.), -14., a + .01, I['Aperto: passagem (mm)'] / 2, 'U'), z))
        p = I['Aperto: assento da porca (mm)']; c = k.n('GeometryNodeMeshCylinder', 'Cavidade da porca M3'); c.inputs['Vertices'].default_value = 6; k.put(I['Aperto: porca entre faces, com folga (mm)'] / math.sqrt(3), c.inputs['Radius']); k.put(14. - p, c.inputs['Depth'])
        C.append(parte(k.liga(I['Aperto: com porca M3'], k.tr(c.outputs[0], (-(14. + p) * .5, 0., 0.), (0., math.pi / 2, 0.))), z))
    j = C[0]; k.saida('Corta', k.boole('UNION', 'Tudo o que se tira', j, *C[1:]))
    k.arruma(); return k.g

MED_COL = [
 ('Rolamento: diâmetro do furo (mm)', 15.208, 'LM8LUU, 15 mm'), ('Batente: altura (mm)', 6.42, 'Fundo onde o rolamento encosta'), ('Batente: diâmetro interior (mm)', 11.0, ''),
 ('Rasgo do aperto: largura (mm)', 1.0, 'O mesmo em toda a altura, batente incluído'),
 ('Porca T8: altura do anel (mm)', 6.0, 'Plástico que agarra os Bossard 3x10'), ('Porca T8: diâmetro do anel (mm)', 25.0, ''), ('Porca T8: furo do corpo (mm)', 10.5, 'Passam o corpo da porca T8 e o fuso'),
 ('Porca T8: entre parafusos (mm)', 18.0, 'Porca da Ender 3, dois furos'), ('Porca T8: furo da rosca (mm)', 2.0, 'Bossard BN 2043 de 3 mm, direto no plástico'), ('Porca T8: fundo do furo (mm)', 9.0, ''),
 ('Filete na boca dos furos Bossard (mm)', 1.0, ''), ('Cava do fuso: diâmetro (mm)', 16.86, 'Espaço à volta do fuso por baixo do anel'),
 ('Aperto: com porca M3', True, 'Desligado, fica só o furo'), ('Aperto: passagem (mm)', 3.4, ''), ('Aperto: porca entre faces, com folga (mm)', 5.7, ''),
 ('Aperto: assento da porca (mm)', 3.86, 'Do meio do rasgo até onde a porca encosta'), ('Aperto: furo da cabeça (mm)', 5.8, ''), ('Aperto: assento da cabeça (mm)', 3.89, 'Do meio do rasgo até onde a cabeça encosta')]
MED_VAR = [('Varões: diâmetro do furo (mm)', 8.154, ''), ('Varões: entre centros (mm)', 45.0, ''), ('Varões: bico do furo (mm)', 4.477, 'Do centro à ponta de baixo, para imprimir sem suportes'), ('Fendas de reforço da Prusa', True, 'Fendas de 0,1 mm por dentro, que obrigam o programa de corte a pôr mais paredes; não se veem')]

def comum(k, col, extra):
    I = {}
    def entra(t, L):
        k.novo_painel(t)
        for nome, v, d in L: I[nome] = k.ent(nome, v, 'NodeSocketBool' if isinstance(v, bool) else 'NodeSocketFloat', d)
    entra('Rolamento do Z, porca T8 e aperto', MED_COL); entra('Varões do X', MED_VAR)
    for t, L in extra: entra(t, L)
    k.novo_painel('Material e lugar'); I['mat'] = k.ent('Material', None, 'NodeSocketMaterial'); k.painel = None
    k.secao('Coluna do Z (igual nas duas pontas)'); c = k.grupo(col, 'Coluna do Z', **{n: I[n] for n, *_ in MED_COL}, Material=I['mat']); return I, c.outputs['Soma'], c.outputs['Corta']

def varoes(k, I, fim, u0):              # furos dos varões, rebaixo e janelas quadradas do rebaixo
    k.secao('Furos dos varões'); r = I['Varões: diâmetro do furo (mm)'] / 2; bk = I['Varões: bico do furo (mm)']; C = []
    for z in (-6.0, -6.0 - I['Varões: entre centros (mm)']):
        C += [k.gota('Furo do varão', (0., z), -1., fim, r, bk, 'U'), k.cone('Entrada do varão', (0., z), -.01, .5, r + .3, r, 'U'), k.cone('Rebaixo', (0., z), u0 - 1.65, u0, r - .02, 5., 'U'), k.cil('Rebaixo', (0., z), u0 - .01, u0 + 3., 5., 'U')]
    return C + [k.caixa('Janela de cima', (u0, u0 + 3.), (-1.5, 1.5), (-6., 1.)), k.caixa('Janela de baixo', (u0, u0 + 3.), (-1.5, 1.5), (-H - 1., -51.))]

def fecha(k, I, soma, corta, pos, esp):
    k.secao('Juntar, furar e pôr no lugar'); g = k.boole('DIFFERENCE', 'Peça', k.boole('UNION', 'Tudo o que se soma', soma[0], *soma[1:]), *corta)
    g = k.tr(g, pos, sc=(-1., 1., 1.) if esp else (1., 1., 1.), lab='Para as coordenadas da máquina')
    if esp: q = k.n('GeometryNodeFlipFaces', 'O espelho vira as faces'); k.L.new(g, q.inputs[0]); g = q.outputs[0]
    s1 = k.n('GeometryNodeSetShadeSmooth', 'Curvas lisas', domain='FACE'); k.L.new(g, s1.inputs[0]); a = k.n('GeometryNodeInputMeshEdgeAngle'); c = k.n('FunctionNodeCompare', 'Arestas vivas acima de 25°', operation='GREATER_THAN'); k.L.new(a.outputs[0], c.inputs[0]); c.inputs[1].default_value = math.radians(25)
    s2 = k.n('GeometryNodeSetShadeSmooth', 'Arestas vivas', domain='EDGE'); k.L.new(s1.outputs[0], s2.inputs[0]); k.L.new(c.outputs[0], s2.inputs['Selection']); s2.inputs['Shade Smooth'].default_value = False
    m = k.n('GeometryNodeSetMaterial'); k.L.new(s2.outputs[0], m.inputs[0]); k.L.new(I['mat'], m.inputs['Material']); k.saida('Peça', m.outputs[0]); k.arruma()

def motor(col):
    k = K('x_end_motor'); I, soma, corta = comum(k, col, [('Motor do X', [('Motor: furo dos parafusos (mm)', 3.25, 'M3'), ('Motor: furo das cabeças (mm)', 5.79, ''), ('Motor: entre furos (mm)', 31.0, 'NEMA 17'), ('Motor: rebaixo do centro, diâmetro (mm)', 22.8, ''), ('Motor: rebaixo do centro, fundo (mm)', 2.7, '')]),
        ('Bolso para o acoplador do Z', [('Fazer o bolso', True, ''), ('Bolso: diâmetro (mm)', 21.1, 'Acoplador de 19 mm, com 1 mm de folga à volta'), ('Bolso: fundo (mm)', 4.0, '')])])
    A, C = [soma], [corta]; k.secao('Corpo')
    A.append(k.caixa('Bloco dos varões', (0, 39.44), (-8.5, 7.5), (-H, 0)))
    A.append(k.casco('Parede de trás', [(u, v, z) for u, v in ((5.7, -7), (6.0, -8.5), (7.2, -9.5), (39.44, -9.5), (39.44, -7)) for z in (-H, 0)]))
    A.append(k.casco('Parede de trás, por baixo do anel', [(0, -8, -20.1), (7.4, -8, -20.1), (0, -8.5, -20.1), (7.4, -8.5, -20.1)] + [(u, v, z) for u, v in ((0, -8), (0, -9.93), (1, -10.93), (6.4, -10.93), (7.4, -9.93), (7.4, -8)) for z in (-15.1, 0)]))
    V = lambda L, v: [(u, v, z) for u, z in L]
    A.append(k.casco('Frente', V([(0, 0), (34.5, 0), (34.5, -56), (0, -56)], 9.5) + V([(0, 0), (36.5, 0), (36.5, -H), (0, -H)], 7.5) + V([(0, 0), (36.5, -H)], 0)))
    A.append(k.casco('Frente, faixa de cima', V([(0, 0), (68.98, 0), (71.87, -2.9), (0, -2.9)], 9.5) + V([(0, 0), (71.79, 0), (76.67, -4.88), (0, -4.88)], 7.5) + V([(0, 0), (71.79, 0), (76.67, -4.88), (0, -4.88)], 6.)))
    A.append(k.casco('Canto de cima', V([(30, -2), (39.5, -2.9), (34.5, -7.9), (30, -7.9)], 9.5) + V([(30, -2), (40.3, -4.88), (41.5, -3.7), (36.5, -8.7), (30, -8.7)], 7.5)))
    A.append(k.casco('Canto de baixo', V([(30, -45.9), (34.5, -45.9), (39.44, -50.84), (39.44, -56), (30, -56)], 9.5) + V([(30, -45.1), (36.5, -45.1), (39.44, -48.04), (39.44, -H), (30, -H)], 7.5)))
    A.append(k.casco('Canto de baixo, junto ao braço', V([(30, -45.9), (34.5, -45.9), (39.6, -51.), (30, -51.)], 9.5) + V([(30, -45.1), (36.5, -45.1), (42.4, -51.), (30, -51.)], 7.5)))
    k.secao('Braço do motor')
    fora = [(30, 0), (71.79, 0), (80, -8.2), (80, -16), (78, -18), (70, -18), (68.6, -16.6), (66.53, -13, 3.)]
    tras = fora + [(50.475, -13, 3.), (42.445, -26.9, 4.), (50.5, -40.85), (50.5, -47.9), (47.4, -51), (30, -51)]
    frente = fora + [(53.83, -13), (45.8, -26.9, 1.5), (50.5, -35.04), (50.5, -47.9), (47.4, -51), (30, -51)]
    A.append(k.contorno('Chapa de trás', tras, -10., -4.5, 0., .8)); A.append(k.contorno('Meio', tras, -4.6, 4.6)); A.append(k.contorno('Chapa da frente', frente, 4.5, 7.5, .8, .8))
    ref = [k.casco('Reforço de ' + t, V([(39, a), (50.5, a), (50.5, b), (39, b)], -9.9) + [(39.44, -13.72, c), (39.44, -13.72, d), (38, -13.72, c), (38, -13.72, d)]) for t, a, b, c, d in (('cima', 0, -20.1, -4.9, -15.1), ('baixo', -33.7, -51, -38.7, -46.1))]
    A.append(k.boole('INTERSECT', 'Reforços sem tapar a polia', k.boole('UNION', '', *ref), k.contorno('Contorno do braço', tras, -15., -9.)))
    A.append(k.casco('Pé', V([(0, -62), (15, -62), (17, -60), (17, -58.7), (0, -58.7)], 11.5) + V([(0, -56), (17, -56), (0, -62), (15, -62), (17, -60)], 9.5) + V([(0, -62), (15, -62), (17, -60), (17, -56), (0, -56)], -8.5)))
    C += varoes(k, I, 39.825, 30.3)
    k.secao('Passagem da correia e da polia')
    C.append(k.casco('Passagem da correia', [(u, v, z) for u in (-1, 25.) for v, z in ((5, -38.1), (5, -18.9), (2.1, -16), (-2.1, -16), (-5, -18.9), (-5, -38.1), (-2.1, -41), (2.1, -41))]))
    C.append(k.casco('Alargamento', [(24.9, v, z) for v, z in ((5, -37.4), (5, -18.9), (2.1, -16), (-2.1, -16), (-5, -18.9), (-5, -37.4))] + [(27.2, v, z) for v in (4.5, -4.5) for z in (-35.4, -18.4)]))
    C.append(k.caixa('Espaço da polia', (27., 62.), (-4.5, 4.5), (-35.4, -18.4)))
    k.secao('Motor do X: parafusos e rebaixo'); mu, mz = 58.5, -26.9; m = I['Motor: entre furos (mm)'] / 2; a = I['Motor: furo dos parafusos (mm)'] / 2; b = I['Motor: furo das cabeças (mm)'] / 2
    for su, sz in ((1, 1), (-1, 1), (-1, -1)):
        c = (mu + m * su, mz + m * sz); C += [k.gota('Parafuso do motor', c, -9., 9., a, a * 1.12, 'V'), k.gota('Cabeça do parafuso', c, -16., -7., b, b * 1.07, 'V')]
    C.append(k.cil('Rebaixo do centro do motor', (mu, mz), 7.5 - I['Motor: rebaixo do centro, fundo (mm)'], 9., I['Motor: rebaixo do centro, diâmetro (mm)'] / 2, 'V'))
    k.secao('Por baixo'); C.append(k.liga(I['Fazer o bolso'], k.cil('Bolso para o acoplador do Z', S, -63., I['Bolso: fundo (mm)'] - 62., I['Bolso: diâmetro (mm)'] / 2)))
    for v in (6.504, -2.996): C += [k.cil('Furo do pé', (7.525, v), -63., -55.5, .84), k.cone('Entrada', (7.525, v), -62.01, -59., 1.14, .84)]
    k.secao('Fendas de reforço'); f = [k.caixa('Fenda', *q) for q in (((76.95, 77.05), (-3.7, 4.2), (-13.05, -9.75)), ((40., 61.6), (.3, .4), (-4., -2.)), ((16.65, 16.75), (-26.65, -26.55), (-48.5, -43.5)), ((22.75, 22.85), (-30.6, -30.5), (-48.5, -43.2)), ((22.75, 22.85), (-30.6, -30.5), (-14.5, -9.3)))]
    C.append(k.liga(I['Fendas de reforço da Prusa'], k.junta(*f))); fecha(k, I, A, C, (-153.775, -15.804, 247.1846), True); return k.g

def idler(col):
    k = K('x_end_idler'); I, soma, corta = comum(k, col, [('Esticador da correia', [('Esticador: furo dos parafusos (mm)', 3.3, 'M3x35'), ('Esticador: furo das cabeças (mm)', 5.8, ''), ('Esticador: entre parafusos (mm)', 20.7, '')])])
    A, C = [soma], [corta]; k.secao('Corpo'); q = .8174
    A.append(k.casco('Bloco', [(0, 9.5, 0), (31.44, 9.5, 0), (37.44, 9.5, -7.34), (37.44, 9.5, -50.66), (33.07, 9.5, -56), (0, 9.5, -56), (0, 7.5, -H), (33.44, 7.5, -H), (39.44, 7.5, -7.34), (39.44, 7.5, -50.66), (39.44, 1.5, 0), (39.44, 1.5, -H), (0, -5, 0), (0, -5, -H), (39.44, -5, 0), (39.44, -5, -H)]))
    A.append(k.casco('Parede de trás', [(u, v, z) for u in (0, 39.44) for v, z in ((-4, 0), (-9.5, 0), (-9.5, -56), (-7.5, -H), (-4, -H))]))
    A.append(k.casco('Parede de trás mais grossa', [(0, -9, -6), (0, -9.5, -6), (1.93, -11.43, -6), (15, -11.43, -6), (15, -9, -6), (0, -9, -47.6), (0, -9.5, -47.6), (15, -9.5, -47.6), (15, -9, -47.6), (0, -9.5, -44.26), (1.93, -11.43, -44.26), (15, -11.43, -44.26), (0, -9, -5.5), (15, -9, -5.5), (0, -9.5, -5.5), (1.93, -11.43, -5.5), (15, -11.43, -5.5)]))
    A.append(k.casco('Painel da frente', [(u, 9.4, z) for u in (0, 28.7) for z in (-47.7, -9.1)] + [(u, 13.225, z) for u in (0, 25.28) for z in (-44.26, -12.53)]))
    C += varoes(k, I, 41., 27.25)
    k.secao('Encaixe do esticador')
    oct_ = [(-8.125, -38.12), (-8.125, -18.2), (-4.115, -14.2), (4.115, -14.2), (10.225, -20.3), (10.225, -36.02), (3.655, -42.6), (-3.655, -42.6)]
    bo = [(-9.125, -38.5), (-9.125, -17.8), (-4.5, -13.2), (4.5, -13.2), (11.225, -19.9), (11.225, -36.4), (4.05, -43.6), (-4.05, -43.6)]
    enc = k.casco('Encaixe', [(-1, v, z) for v, z in oct_] + [(15.6, 10.225, -36.02), (15.6, 10.225, -20.3), (19.2, 10.225, -32.5), (19.2, 10.225, -23.8), (18, 5, -41.25), (18, 5, -15.1), (24.4, 5, -34.7), (24.4, 5, -21.66), (15.7, -8.125, -38.12), (21.25, -8.125, -32.9), (21.25, -8.125, -23.4), (15.7, -8.125, -18.2), (18, -5, -41.25), (24.4, -5, -34.7), (24.4, -5, -21.66), (18, -5, -15.1), (17.4, 3.655, -42.6), (17.4, -3.655, -42.6), (17.4, 4.115, -14.2), (17.4, -4.115, -14.2)])
    bump = k.casco('Encosto do meio', [(u, v, z) for v in (-6, 6) for u, z in ((31, -33.78), (31, -22.57), (30.5, -33.28), (27, -29.78), (27, -26.57), (30.5, -23.07))])
    fun = k.casco('Fundo do encaixe', [(u, v, z) for u in (10, 30.5) for v, z in ((5, -41.25), (3.655, -42.6), (-3.655, -42.6), (-5, -41.25), (-5, -15.1), (-4.115, -14.2), (4.115, -14.2), (5, -15.1))])
    C += [k.boole('DIFFERENCE', 'Encaixe com o encosto', k.boole('UNION', '', enc, fun), bump), k.casco('Boca do encaixe', [(-.01, v, z) for v, z in bo] + [(.99, v, z) for v, z in oct_])]
    zc = -28.17; m = I['Esticador: entre parafusos (mm)'] / 2; a = I['Esticador: furo dos parafusos (mm)'] / 2; b = I['Esticador: furo das cabeças (mm)'] / 2
    for sg in (1, -1): C += [k.gota('Parafuso do esticador', (0., zc + m * sg), 28., 41., a, a * 1.12, 'U'), k.gota('Cabeça', (0., zc + m * sg), 36.74, 41., b, b * 1.07, 'U')]
    k.secao('Fendas de reforço'); f = [k.caixa('Fenda', *q) for q in (((16.65, 16.75), (-26.65, -26.55), (-48.5, -43.1)), ((22.75, 22.85), (-30.6, -30.5), (-48.5, -43.2)), ((22.75, 22.85), (-30.6, -30.5), (-14.5, -9.3)), *(((33.7, 33.8), (a, a + .1), z) for a in (-4.2, 4.1) for z in ((-40.1, -36.9), (-19.4, -16.2))))]
    C.append(k.liga(I['Fendas de reforço da Prusa'], k.junta(*f))); fecha(k, I, A, C, (153.96, -15.725, 247.1846), False); return k.g

def novo(repo):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(repo + '/biblioteca.blend', link=True) as (a, b): b.node_groups = ['Filete de entrada Bossard']; b.materials = ['PEÇAS IMPRESSAS']
    return bpy.data.node_groups['Filete de entrada Bossard'], bpy.data.materials['PEÇAS IMPRESSAS']
def peca(nome, g, mat):
    me = bpy.data.meshes.new(nome); o = bpy.data.objects.new(nome, me); m = o.modifiers.new(nome, 'NODES'); m.node_group = g; bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for i in g.interface.items_tree:
        if i.item_type == 'SOCKET' and i.in_out == 'INPUT': getattr(m.properties.inputs, i.identifier).value = mat if i.name == 'Material' else i.default_value
    o.update_tag(); bpy.context.view_layer.update(); return o

NOTA = {'x_end_motor': 'Bolso do acoplador com 21,1 mm: 1 mm de folga certo à volta do acoplador de 19 mm.\n', 'x_end_idler': 'Encaixe do esticador com 1,8 mm da face puxada para fora: fica 1 mm até à chapa da estrutura.\n'}
def anexo(n): return f"""{n}, desenhado de raiz em Geometry Nodes (31 de dezembro de 2026)

Peça do eixo X. Ligar a coleção "{n}", com o Empty na origem: está em coordenadas da máquina.
Um só modificador, "{n}", com as medidas como entradas. Não há malhas importadas nem moldes. A coluna do rolamento do Z, com a porca T8 e o aperto, é o grupo "Pontas do X - Coluna do Z", igual nas duas pontas.
Imprimir com a face da porca T8 na mesa.
Ferragens por ponta: dois Bossard BN 2043 3x10 na porca T8; dois M3x12 com porca M3 no aperto do rolamento.
{NOTA[n]}
Origem da forma: x_end da Bear (gregsaun/bear_extruder_and_x_axis, de Grégoire Saunier, GPL 3.0), que parte da Prusa i3 MK3 (Prusa Research, GPL 2.0 ou posterior). Este desenho segue as medidas dessas peças, por isso mantém a licença GPL 3.0. Alterações nossas: porca T8 da Ender 3 com Bossard, rolamento comprido com batente, porcas no aperto, encaixe do esticador e bolso do acoplador.
Feito por scripts/pontas_x_de_raiz.py.
"""
if __name__ == '__main__':
    import os; repo, saida = sys.argv[1:3]
    for n, f in (('x_end_motor', motor), ('x_end_idler', idler)):
        bib, mat = novo(repo); s = bpy.context.scene; s.unit_settings.system = 'METRIC'; s.unit_settings.length_unit = 'MILLIMETERS'; s.unit_settings.scale_length = .001
        o = peca(n, f(coluna(bib)), mat); o['direcao_impressao'] = [0., 0., -1.]; o.data.materials.append(mat)
        c = bpy.data.collections.new(n); s.collection.children.link(c); s.collection.objects.unlink(o); c.objects.link(o); c['peca_tipo'] = 'Imprimir'
        for a in (a for sc in bpy.data.screens for a in sc.areas if a.type == 'VIEW_3D'): a.spaces[0].lens = 50.; a.spaces[0].clip_start = 100.; a.spaces[0].clip_end = 1e6
        t = bpy.data.texts.new('Anexo'); t.use_fake_user = True; t.write(anexo(n))
        d = f'{saida}/pecas/eixo_x'; os.makedirs(d, exist_ok=True)
        for l in bpy.data.libraries: l.filepath = '//../../biblioteca.blend'
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=f'{d}/{n}.blend', compress=True, relative_remap=False)
