"""Pontas do X da Bear (BearExxa MK2.5S) copiadas do CAD do autor em Geometry Nodes, com as adaptações à P3Steel atrás de uma entrada. Um modificador por peça, sem malhas importadas nem moldes.
Eixos de trabalho: U = da face de dentro da peça para fora, V = a partir do eixo dos varões (+ para a frente), Z = a partir do topo. No fim passa às coordenadas da máquina.
Uso: python pontas_x_da_bear.py <pasta blender do repositório> <pasta de saída>"""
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
    def liga(s, cond, g=None, senao=None):
        w = s.n('GeometryNodeSwitch', input_type='GEOMETRY'); s.put(cond, w.inputs[0]); g is not None and s.L.new(g, w.inputs[2])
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
    def planta(s, lab, pts, z0, z1):            # contorno visto de cima, em (U, V), puxado de z0 a z1
        x = s.pontos([(*p, 0.) for p in pts]); l = s.n('GeometryNodeMeshToCurve'); s.L.new(x, l.inputs[0])
        cy = s.n('GeometryNodeSetSplineCyclic'); s.L.new(l.outputs[0], cy.inputs[0]); cy.inputs['Cyclic'].default_value = True
        fi = s.n('GeometryNodeFillCurve', lab); s.L.new(cy.outputs[0], fi.inputs[0]); fi.inputs['Mode'].default_value = 'N-gons'
        ex = s.n('GeometryNodeExtrudeMesh', mode='FACES'); s.L.new(fi.outputs[0], ex.inputs[0]); ex.inputs['Individual'].default_value = False; ex.inputs['Offset'].default_value = (0., 0., 1.); ex.inputs['Offset Scale'].default_value = z1 - z0
        ff = s.n('GeometryNodeFlipFaces'); s.L.new(fi.outputs[0], ff.inputs[0]); mg = s.n('GeometryNodeMergeByDistance'); s.L.new(s.junta(ex.outputs[0], ff.outputs[0]), mg.inputs[0]); mg.inputs['Distance'].default_value = .0005
        return s.tr(mg.outputs[0], (0., 0., z0))
    def arruma(s):                              # posições: por colunas, dentro de cada secção
        x0 = 0; fr = [f for f in s.N if f.type == 'FRAME'] + [None]
        for f in fr:
            ns = [q for q in s.N if q.type not in ('FRAME', 'GROUP_INPUT', 'GROUP_OUTPUT') and q.parent == f]
            for k, q in enumerate(ns): q.location = (x0 + (k // 9) * 230, -(k % 9) * 260); q.hide = q.bl_idname in ('ShaderNodeMath', 'GeometryNodeInputIndex')
            x0 += (len(ns) // 9 + 2) * 230
        s.gi.location = (-600, 0); s.go.location = (x0, 0)

S, B = (11.525, -15.0), (28.525, -15.0)              # eixos do fuso e do rolamento do Z
R12 = ((5.968, -19.368), 12.068)                     # cilindro da cava do fuso
A57 = math.radians(57); dU, dV, eU, eV = -math.cos(A57), -math.sin(A57), math.sin(A57), -math.cos(A57)   # s = ao longo do rasgo, t = ao longo do parafuso
H = 58.0
def ap(s, t, z=None): p = (B[0] + s * dU + t * eU, B[1] + s * dV + t * eV); return p if z is None else (*p, z)
def no(s, t): return ap(s, t)
def esp(L): return [(s, t, -H - z) for s, t, z in L]
def prisma(pts, zs): return [(u, v, z) for u, v in pts for z in zs]

def coluna(bib):
    """O que é igual nas duas pontas da Bear: rolamento do Z com aperto, casa da porca do Z e cava do fuso."""
    k = K('Bear - Coluna do Z'); I = {}
    for nome, v, d in [AD] + MED_COL: I[nome] = k.ent(nome, v, 'NodeSocketBool' if isinstance(v, bool) else 'NodeSocketFloat', d)
    mat = k.ent('Material', None, 'NodeSocketMaterial'); ad = I[AD[0]]; f = X(k, ad)
    alt = f * I['Porca T8: altura da casa (mm)'] + (1. - f) * 13.5; d = 13.5 - alt      # a casa da Bear tem 13,5; d = quanto subiu por baixo
    k.secao('Corpo da coluna (Bear)')
    manga = k.cil('Manga do rolamento', B, -H, 0., 10.908); fora = k.caixa('Lado de fora a direito', (28.525, 39.433), (-15., 0.), (-H, 0.))
    lig = k.casco('Ligação da manga à parede', prisma(((8., -5.), (30., -5.), (30., -17.), (18.2, -17.), (17.9, -17.2), (8., -12.)), (-H, 0.)))
    def sob(r, z0, extra=()): return k.casco('Teto a 45°', [(*p, d + z0) for p in extra] + [(p[0] + 31.82, p[1] + 31.82, d + z0 - 45.) for p in extra], k.cone('', S, d + (z0 - 45.), d + z0, r + 45., r))
    teto = k.liga(ad, sob(6.75, -13.2), sob(6.75, -13.2, ((13.38, -8.51), (18.02, -13.14))))
    cava = k.boole('UNION', 'Cava do fuso', k.boole('INTERSECT', '', k.cil('', R12[0], -H - 2, 0., R12[1]), teto), k.cil('', R12[0], -H - 2, -42., R12[1]))
    lig = k.boole('DIFFERENCE', 'Ligação com a cava (original)', lig, cava)
    # adaptada: um só perfil de alto a baixo. Parede no plano tangente ao furo da porca, a corda que esse mesmo furo arredonda, e a cava
    pt = S[1] + I['Porca T8: furo do corpo (mm)'] * .5
    curva = [(R12[0][0] + R12[1] * math.cos(a), R12[0][1] + R12[1] * math.sin(a)) for a in (math.radians(30. - q * 18.75 / 8) for q in range(9))]
    rf = I['Porca T8: furo do corpo (mm)'] * .5; py = rf - I[PAR]; D2 = S[0] ** 2 + py * py      # ponto onde a parede, vinda da face de dentro, toca no círculo
    rq = k.n('ShaderNodeMath', 'Comprimento da tangente', operation='SQRT'); k.put(D2 - rf * rf, rq.inputs[0]); rl = rf * X(k, rq.outputs[0])
    toque = ((rl * py - rf * rf * S[0]) / D2 + S[0], (rf * rf * py + rl * S[0]) / D2 + S[1])
    lig = k.liga(ad, k.planta('Perfil da coluna (adaptada)', [(0., 0.), (0., pt - I[PAR]), toque] + curva + [(18.2, -17.2), (30., -17.), (30., 0.)], -H, 0.), lig)
    k.secao('Abas do aperto (Bear)')
    hull = lambda lab, L: k.casco(lab, [ap(*p) for p in L])
    cab = [(4, 0, -27.1), (4, 0, -H), (10.9, 0, -H), (19.15, 0, -49.75), (19.15, 0, -42.25), (4, 5.2, -27.1), (4, 5.2, -H), (10.9, 5.2, -H), (19.15, 5.2, -49.75), (19.15, 5.2, -42.25), (4, 7, -29.22), (4, 7, -H), (8.77, 7, -H), (17.64, 7, -49.13), (17.64, 7, -42.87)]
    por = [(4, 0, -27.1), (4, 0, -H), (10.9, 0, -H), (19.15, 0, -49.75), (19.15, 0, -42.25), (19.15, -5.45, -49.75), (19.15, -5.45, -42.25), (18.3, -6, -50.59), (18.3, -6, -41.4), (4, -6, -27.1), (4, -6, -H), (10.9, -6, -H), (4, -7, -28.51), (4, -7, -H), (9.49, -7, -H), (16.77, -7, -50.72), (16.77, -7, -41.28)]
    def raiz(s1, c, r, tl, z0, sg, fim):        # parte da aba que acompanha a cava; canto de 1 mm a seguir a curva. z = z0 - sg*s nos lados a 45°
        L = [(4, t, z0 - sg * 4) for t in (0, tl)] + [(s1, t, z0 - sg * s1) for t in (0, tl)]
        L += [(s, t, z) for t in (0, tl) for s, z in fim]
        g = hull('Raiz da aba', L); cen = ap(*c); cortes = [k.cil('Curva da cava', cen, -H - 2, 2., r)]
        lados = [(z0, sg)] + ([(-68.9, -1)] if sg == 1 else [])
        for zz, q in lados:
            m = q * 1.41421; pts = []
            for rr, o in ((r, 1.), (r + 2., -1.)):
                for a in range(SEG): x, y = c[0] + rr * math.cos(a * 2 * math.pi / SEG), c[1] + rr * math.sin(a * 2 * math.pi / SEG); pts.append((x, y, zz - q * x - o * m))
            cortes.append(hull('Canto de 1 mm ao longo da curva', pts))
        return k.boole('DIFFERENCE', 'Raiz da aba', g, *cortes)
    bx = [(4., -H), (10.9, -H), (12.18, -56.72)]
    # de baixo, e a de cima nas adaptadas, que é o espelho dela
    rb = raiz(12.18, (12.18, -15.0), 8., -11.97, -23.1, 1, bx)
    def espelho(g): q = k.n('GeometryNodeFlipFaces'); k.L.new(k.tr(g, (0., 0., -H), sc=(1., 1., -1.)), q.inputs[0]); return q.outputs[0]
    cb = hull('Aba de baixo, lado da cabeça', cab); pb = hull('Aba de baixo, lado da porca', por)
    cc = hull('Aba de cima, lado da cabeça', esp(cab))
    topo = [(4, 0, 0), (4, -8, 0), (10.65, 0, 0), (17.2, -6.61, 0), (17.2, -7, 0), (19.15, -6.61, -1.95)]
    po = hull('Aba de cima, lado da porca (original)', topo + [(18.84, -7, -2.2), (19.15, 0, -8.5), (19.15, 0, -15.75), (19.15, -5.45, -15.75), (19.15, -6.64, -13.5), (18.84, -7, -13.5), (18.3, -6, -16.6), (17.91, -7, -15.57), (4, 0, -30.9), (4, -6, -30.9), (4, -7, -29.49)])
    ro = raiz(10.08, (10.08, -11.), 4., -8.25, -34.9, -1, [(4., 0.), (10.08, 0.)])
    pa = k.boole('UNION', 'Aba de cima, lado da porca (adaptada)', espelho(pb), espelho(rb))
    cima = k.liga(ad, pa, k.boole('UNION', '', po, ro))
    k.secao('Casa da porca do Z (Bear)')
    casa = k.cil('Casa da porca', S, -alt, 0., 12.5)
    bico = k.casco('Ressalto da porca M3 (original)', [(.49, -20.88, -13.5), (.49, -23.06, -13.5), (3.46, -26.03, -13.5), (5.64, -26.03, -13.5), (.49, -23.06, -10.5), (3.46, -26.03, -10.5), (.49, -20.88, -7.83), (5.64, -26.03, -7.83)])
    def disco(lab, z0, z1, r): return k.casco(lab, [(0., -8., z) for z in (z0, z1)], k.cil('', S, z0, z1, r))      # anel que sai da face de dentro em tangente
    casa = k.boole('DIFFERENCE', 'Casa furada', k.liga(ad, disco('Casa da porca (adaptada)', -alt, 0., 12.5), k.boole('UNION', '', casa, bico)), k.cil('', S, -20., 1., k_r(k, f, I)))
    abas = k.casco('Parede da porca M3 (original)', [(u, v, z) for (u, v), zs in (((9.29, -21.37), (-13.5, -10.16)), ((8.98, -20.24), (-13.5, -10.5)), ((6.29, -17.54), (-13.5, -10.5)), ((5.15, -17.23), (-13.5, -10.16)), ((6., -20.5), (-13.5, -9.5))) for z in zs])
    k.saida('Soma', k.boole('UNION', 'Coluna', manga, fora, lig, cb, pb, rb, cc, cima))
    # apoio de revolução à volta do fuso, desenhado por Ricardo: começa atrás e acaba à frente num chanfro que sobe até ao anel
    ha = I['Apoio da porca T8: altura (mm)']; gr = math.pi / 180.; ini = I['Apoio da porca T8: início (°)'] * gr; fim = ini + I['Apoio da porca T8: ângulo (°)'] * gr
    tg = k.n('ShaderNodeMath', 'Tangente da inclinação', operation='TANGENT'); k.put(I['Apoio da porca T8: inclinação do chanfro (°)'] * gr, tg.inputs[0]); ct = X(k, 1.) / X(k, tg.outputs[0])
    def em(pts, ang): return k.tr(k.casco('', pts), (*S, 0.), (0., 0., ang))
    meia = [(u, v, z) for u in (-20., 20.) for v in (0., 20.) for z in (-60., 1.)]         # tudo o que fica para lá de um plano que passa no eixo
    canto = [(u, v, z) for u in (-20., 20.) for v, z in ((ct, 1. - alt), (-(ha + 1.) * ct, -alt - ha - 1.), (20., 1. - alt), (20., -alt - ha - 1.))]
    apoio = k.boole('DIFFERENCE', 'Apoio de revolução (adaptada)', disco('Revolução completa', -alt - ha, .01 - alt, I['Apoio da porca T8: raio (mm)']), em(meia, fim), em(meia, ini + math.pi), em(canto, fim))
    k.saida('Casa', k.liga(ad, k.boole('UNION', '', casa, apoio), k.boole('UNION', '', casa, abas, k.caixa('Encosto da casa à face de dentro (original)', (0., 3.), (-10.157, -8.), (-alt, 0.)))))
    k.secao('Furo do rolamento'); r = I['Rolamento: diâmetro do furo (mm)'] / 2
    fr = k.cil('Furo do rolamento', B, -H - 1, 1., r)
    bat = k.boole('DIFFERENCE', 'Batentes entre os dois LM8UU (original)', fr, k.tr(k.caixa('', (6.0, 12.), (-8., 8.), (-33.8, -24.7)), (*B, 0.), (0., 0., math.radians(35))), k.caixa('', (B[0] - 12., B[0] - 6.003), (-23., -7.), (-33.8, -24.7)))
    bd = k.cil('Furo do rolamento até ao batente', B, I['Batente: altura (mm)'] - H, 1., r)
    C = [k.cone('Entrada de cima', B, -2.5, .01, r, r + .313), k.cone('Chanfro de cima', B, -.25, .01, r + .25, r + .51)]
    ent2 = [k.cone('Entrada de baixo', B, -H - .01, 2.5 - H, r + .313, r), k.cone('Chanfro de baixo', B, -H - .01, .25 - H, r + .51, r + .25)]
    C.append(k.liga(ad, k.boole('UNION', '', bd, k.cil('Batente: passa o varão', B, -H - 1, -40., I['Batente: diâmetro interior (mm)'] / 2)), k.boole('UNION', '', bat, *ent2)))
    k.secao('Rasgo do aperto (Bear)')
    def faixa(L): return k.casco('Rasgo', [ap(s, sg * t, z) for s, t, z in L for sg in (1, -1)])
    C += [faixa([(s, .25, z) for s in (3., 21.) for z in (-H - 1, 1.)]), faixa([(s, t, z) for s, t in ((3., .5), (8.92, .5), (9.17, .25)) for z in (-H - 1, 1.)]),
          faixa([(s, t, z) for s in (3., 21.) for t, z in ((.5, 1.), (.5, -4.), (.25, -4.25))]), faixa([(s, t, z) for s in (3., 21.) for t, z in ((.5, -H - 1), (.5, -54.), (.25, -53.75))]),
          faixa([(s, t, z) for s in (3., 21.) for t, z in ((.25, -19.75), (.5, -20.), (.5, -38.), (.25, -38.25))])]
    zb = f * (I['Batente: altura (mm)'] + 1.) - H - 1.
    sc = math.sqrt(8.565 ** 2 - 1.5 ** 2); q = 7.565 / 8.565
    for sg in (1, -1): C.append(k.boole('DIFFERENCE', 'Canto arredondado do rasgo', k.casco('', prisma([ap(sc, sg * .45), ap(sc, sg * .5), ap(sc * q, sg * 1.5 * q), ap(sc * q - .1, sg * 1.5 * q - sg * .1), ap(7.3, sg * .45)], (zb, 1.))), k.cil('', ap(sc, sg * 1.5), -H - 2, 2., 1.)))
    k.secao('Porca do Z: original, porca da Prusa com M3')
    hx = [(1.76, -22.53), (3.99, -24.76), (7.04, -23.94), (7.85, -20.9), (5.62, -18.67), (2.58, -19.49)]; c1 = (4.807, -21.718); c2 = (18.243, -8.282)
    hg = [(c1[0] + (u - c1[0]) * 1.073, c1[1] + (v - c1[1]) * 1.073) for u, v in hx]; h2 = [(13.38, -8.51), (18.02, -13.14), (19.05, -11.33), (21.28, -9.1), (20.46, -6.06), (17.42, -5.24), (15.19, -7.47)]
    orig = [k.cil('Parafuso M3', c1, -12., 1., 1.65), k.casco('Cavidade da porca', prisma(hx, (-13.6, -11.))), k.casco('Entrada', [(*p, -13.3) for p in hx] + [(*p, -13.5) for p in hg] + [(*p, -13.6) for p in hg]),
            k.cil('Parafuso M3', c2, -15.5, 1., 1.65), k.casco('Cavidade da porca, aberta para o fuso', prisma(h2, (-13., -10.2))), k.casco('Degrau de impressão', prisma([(19.02, -11.39), (21.24, -8.95), (17.57, -5.28), (15.13, -7.51)], (-13.2, -12.9))), k.casco('Degrau de impressão', prisma([(c2[0] + a, c2[1] + b) for a, b in ((2.335, 0), (-2.335, 0), (0, 2.335), (0, -2.335))], (-13.4, -12.9))),
            k.cil('Furo da porca do Z', S, -13.2, 1., 6.75), k.cone('Chanfro', S, -.5, .01, 6.75, 7.26)]
    k.secao('Porca do Z: adaptada, T8 da Ender 3 com Bossard'); rb_ = I['Porca T8: furo do corpo (mm)'] / 2; dd = I['Porca T8: entre parafusos (mm)'] / 2 * math.sqrt(.5); f2 = I['Porca T8: furo da rosca (mm)']
    nova = [k.cil('Furo da porca T8 e do fuso', S, -H - 1, 1., rb_), k.cone('Chanfro', S, -.5, .01, rb_, rb_ + .51)]
    for sg in (1, -1):
        cu, cv = S[0] + dd * sg, S[1] + dd * sg; nova += [k.cil('Furo Bossard', (cu, cv), -I['Porca T8: fundo do furo (mm)'], 1., f2 / 2), k.grupo(bib, 'Filete da entrada', **{'Entrada (mm)': (cu, cv, 0.), 'Direção': (0., 0., -1.), 'Filete (mm)': I['Filete na boca dos furos Bossard (mm)'], 'Furo (mm)': f2, 'Material': mat}).outputs[0]]
    C.append(k.liga(ad, k.boole('UNION', '', *nova), k.boole('UNION', '', *orig)))
    k.secao('Parafusos do aperto, M3 com porca (Bear)')
    def parte(g, z): return k.tr(g, ap(11.545, 0., z), (0., 0., math.atan2(eV, eU)))
    def hexa(t, R): return [(t, R * math.sin(a * math.pi / 3), R * math.cos(a * math.pi / 3)) for a in range(6)]
    rp = f * (I['Aperto: porca M3 entre faces, com folga (mm)'] / math.sqrt(3)) + (1. - f) * 3.1
    for z in (-12., -46.):
        C += [parte(k.gota('Cabeça do parafuso', (0., 0.), 3.9, 14., 2.9, 3.1, 'U'), z), parte(k.gota('Passagem do M3', (0., 0.), -5., 4., 1.625, 1.82, 'U'), z),
              parte(k.casco('Cavidade da porca M3', hexa(-3.9, rp) + hexa(-6.2, rp)), z), parte(k.casco('Entrada da porca M3', hexa(-6.19, rp) + hexa(-12., 4.53 - .54 * f)), z)]
    k.saida('Corta', k.boole('UNION', 'Tudo o que se tira', C[0], *C[1:]))
    k.arruma(); return k.g
def k_r(k, f, I): return f * (I['Porca T8: furo do corpo (mm)'] / 2) + (1. - f) * 6.75

AD = ('Adaptada à P3Steel', True, 'Ligado: peça adaptada. Desligado: cópia da peça original da Bear')
MED_COL = [
 ('Rolamento: diâmetro do furo (mm)', 15.13, 'O da Bear. Na adaptada leva um LM8LUU; na original, dois LM8UU'), ('Batente: altura (mm)', 6.42, 'Só na adaptada: fundo onde o rolamento comprido encosta'), ('Batente: diâmetro interior (mm)', 11.0, 'Só na adaptada'),
 ('Porca T8: altura da casa (mm)', 8.0, 'Só na adaptada: plástico que agarra os Bossard 3x10. Na Bear são 13,5'), ('Porca T8: furo do corpo (mm)', 10.5, 'Só na adaptada: passam o corpo da porca T8 e o fuso'),
 ('Porca T8: entre parafusos (mm)', 18.0, 'Só na adaptada: porca da Ender 3'), ('Porca T8: furo da rosca (mm)', 2.0, 'Só na adaptada: Bossard BN 2043 de 3 mm, direto no plástico'), ('Porca T8: fundo do furo (mm)', 9.0, 'Só na adaptada'), ('Filete na boca dos furos Bossard (mm)', 1.0, 'Só na adaptada')]
PAR = 'Parede do fuso: mais grossa na face de dentro (mm)'; PAR_IDLER = 1.675      # no x_end_idler a parede de fora guarda os 3,3 mm da Bear à volta do encaixe do esticador
MED_COL += [(PAR, 0.0, 'Só na adaptada: inclina a parede, que continua tangente ao furo da porca'), ('Apoio da porca T8: início (°)', 90.0, 'Só na adaptada: onde a revolução começa, atrás do fuso. 90 é para trás, 180 é para a face de dentro'), ('Apoio da porca T8: ângulo (°)', 125.0, 'Só na adaptada: quanto roda à volta do fuso, para a frente'), ('Apoio da porca T8: altura (mm)', 8.3, 'Só na adaptada: altura do perfil por baixo do anel'), ('Apoio da porca T8: raio (mm)', 12.5, 'Só na adaptada: raio de fora; o de dentro é o furo da porca'), ('Apoio da porca T8: inclinação do chanfro (°)', 45.0, 'Só na adaptada: o chanfro vai da face de baixo do apoio até ao anel; 90 tira-o')]
MED_COL.append(('Aperto: porca M3 entre faces, com folga (mm)', 5.7, 'Só na adaptada. Na Bear são 5,37, e a porca entra à força'))
MED_VAR = [('Varões: diâmetro do furo (mm)', 8.154, ''), ('Varões: entre centros (mm)', 45.0, ''), ('Varões: fundo do furo na adaptada (mm)', None, 'Os varões desta máquina são mais compridos do que os da Prusa'), ('Fendas de reforço', True, 'Fendas de 0,1 mm da Bear, por dentro, que obrigam o programa de corte a pôr mais paredes; não se veem')]

def comum(k, col, fundo, extra):
    I = {AD[0]: k.ent(AD[0], AD[1], 'NodeSocketBool', AD[2])}
    def entra(t, L):
        k.novo_painel(t)
        for nome, v, d in L: v = fundo if v is None else v; I[nome] = k.ent(nome, v, 'NodeSocketBool' if isinstance(v, bool) else 'NodeSocketFloat', d)
    entra('Rolamento e porca do Z', [(n, PAR_IDLER if n == PAR and k.g.name.startswith('x_end_idler') else v, t) for n, v, t in MED_COL]); entra('Varões do X', MED_VAR)
    for t, L in extra: entra(t, L)
    k.novo_painel('Material'); I['mat'] = k.ent('Material', None, 'NodeSocketMaterial'); k.painel = None
    k.secao('Coluna do Z (igual nas duas pontas)'); c = k.grupo(col, 'Coluna do Z', **{n: I[n] for n, *_ in [AD] + MED_COL}, Material=I['mat'])
    ad = I[AD[0]]; f = X(k, ad); I['d'] = f * (13.5 - I['Porca T8: altura da casa (mm)']); return I, ad, f, c.outputs['Soma'], c.outputs['Casa'], c.outputs['Corta']

def varoes(k, I, ad, u0):               # u0: onde o furo abre para 10 mm, com 3 mm de fundo
    k.secao('Furos dos varões (Bear)'); r = I['Varões: diâmetro do furo (mm)'] / 2; C = []
    for z in (-6.0, -6.0 - I['Varões: entre centros (mm)']):
        C += [k.gota('Furo do varão', (0., z), -2., u0, r, 4.477, 'U'), k.cone('Entrada do varão', (0., z), -.01, .5, r + .307, r, 'U'), k.cone('Alargamento', (0., z), u0 - 1.6, u0, r, 5., 'U'), k.cil('Alargamento', (0., z), u0 - .01, u0 + 3., 5., 'U'),
              k.liga(ad, k.gota('Furo mais fundo (adaptada)', (0., z), u0, I['Varões: fundo do furo na adaptada (mm)'], r, 4.477, 'U'))]
    return C + [k.caixa('Janela de cima', (u0, u0 + 3.), (-1.5, 1.5), (-6., 1.)), k.caixa('Janela de baixo', (u0, u0 + 3.), (-1.5, 1.5), (-H - 1., -51.))]

def fecha(k, I, soma, casa, corta, pos, esp_):
    k.secao('Juntar, furar e pôr no lugar'); g = k.boole('DIFFERENCE', 'Peça', k.boole('UNION', 'Tudo o que se soma', soma[0], casa, *soma[1:]), *corta)
    g = k.tr(g, pos, sc=(-1., 1., 1.) if esp_ else (1., 1., 1.), lab='Para as coordenadas da máquina')
    if esp_: q = k.n('GeometryNodeFlipFaces', 'O espelho vira as faces'); k.L.new(g, q.inputs[0]); g = q.outputs[0]
    s1 = k.n('GeometryNodeSetShadeSmooth', 'Curvas lisas', domain='FACE'); k.L.new(g, s1.inputs[0]); a = k.n('GeometryNodeInputMeshEdgeAngle'); c = k.n('FunctionNodeCompare', 'Arestas vivas acima de 25°', operation='GREATER_THAN'); k.L.new(a.outputs[0], c.inputs[0]); c.inputs[1].default_value = math.radians(25)
    s2 = k.n('GeometryNodeSetShadeSmooth', 'Arestas vivas', domain='EDGE'); k.L.new(s1.outputs[0], s2.inputs[0]); k.L.new(c.outputs[0], s2.inputs['Selection']); s2.inputs['Shade Smooth'].default_value = False
    m = k.n('GeometryNodeSetMaterial'); k.L.new(s2.outputs[0], m.inputs[0]); k.L.new(I['mat'], m.inputs['Material']); k.saida('Peça', m.outputs[0]); k.arruma()
def fenda(k, s, t, z0, z1): return k.casco('Fenda', prisma([ap(a, b) for a in (s, s + .1) for b in (t, t + .1)], (z0, z1)))
FEN = [(16.11, -3.64, -48.9, -43.1), (16.11, 3.61, -48.9, -43.1), (16.11, 3.61, -14.9, -9.1), (16.11, -3.64, -14.9, -9.1)]

def motor(col):
    k = K('x_end_motor'); I, ad, f, soma, casa, corta = comum(k, col, 39.825, [])
    d = I['d']; A, C = [soma], [corta]; V = lambda L, v: [(u, v, z) for u, z in L]; k.secao('Corpo (Bear)')
    A.append(k.caixa('Bloco dos varões', (0, 39.433), (-8.5, 7.5), (-H, 0)))
    A.append(k.liga(ad, None, k.casco('Parede de trás (original)', V([(6.985, -56), (39.433, -56), (6.985, 0), (39.433, 0)], -9.5) + V([(5.985, -57), (39.433, -57), (5.985, 0), (39.433, 0)], -8.5))))
    apoio = [k.casco('Parede por baixo da casa da porca', [(u, v, d + z if z else 0.) for u, v, z in ((1.5, -9.5, -16.5), (6.985, -9.5, -21.985), (8, -9.5, -21.985), (8, -9.5, 0), (1.5, -9.5, 0), (1.08, -8.5, -17.5), (5.985, -8.5, -22.405), (8, -8.5, -22.405), (8, -8.5, 0), (1.08, -8.5, 0))]),
             k.casco('Apoio a 45° da casa da porca', [(u, v, d + z) for u, v, z, _, _ in ((0, -8.5, -16.09, 0, 1), (.3, -8.5, -16.8, 0, 1), (1, -8.5, -17.5, 0, 1), (7.6, -8.5, -17.5, 0, 1), (0, -11.09, -13.5, 1, 0), (.3, -11.8, -13.5, 1, 0), (1, -12.5, -13.5, 1, 0), (7.6, -12.5, -13.5, 1, 0), (0, -8.5, -13.4, 0, 0), (7.6, -8.5, -13.4, 0, 0))])]
    A.append(k.liga(ad, None, k.boole('DIFFERENCE', 'Apoio da casa da porca (original)', k.boole('UNION', '', *apoio), k.boole('DIFFERENCE', '', k.cil('', S, -30., 1., k_r(k, f, I)), k.caixa('', (-5., 30.), (-9.5, 5.), (-40., 2.))))))
    A.append(k.casco('Frente', V([(0, 0), (34.5, 0), (34.5, -56), (0, -56)], 9.5) + V([(0, 0), (36.5, 0), (36.5, -H), (0, -H)], 7.5) + V([(0, 0), (36.5, -H)], 0)))
    A.append(k.casco('Frente, faixa de cima', V([(0, 0), (68.97, 0), (71.87, -2.9), (0, -2.9)], 9.5) + V([(0, 0), (71.8, 0), (76.69, -4.9), (0, -4.9)], 7.5) + V([(0, 0), (71.8, 0), (76.69, -4.9), (0, -4.9)], 6.)))
    A.append(k.casco('Canto de cima', V([(30, -2), (39.47, -2.9), (34.5, -7.88), (30, -7.88)], 9.5) + V([(30, -2), (40.3, -4.9), (41.5, -3.7), (36.5, -8.71), (30, -8.71)], 7.5)))
    A.append(k.casco('Canto de baixo', V([(30, -45.92), (34.5, -45.92), (39.433, -50.855), (39.433, -56), (30, -56)], 9.5) + V([(30, -45.09), (36.5, -45.09), (39.433, -48.03), (39.433, -H), (30, -H)], 7.5)))
    A.append(k.casco('Canto de baixo, junto ao braço', V([(30, -45.92), (34.5, -45.92), (39.58, -51.), (30, -51.)], 9.5) + V([(30, -45.09), (36.5, -45.09), (42.41, -51.), (30, -51.)], 7.5)))
    k.secao('Braço do motor (Bear)')
    fora = [(30, 0), (71.79, 0), (80, -8.21), (80, -16), (78, -18), (70, -18), (68.6, -16.61), (66.53, -13, 3.)]
    tras = fora + [(50.475, -13, 3.), (42.445, -26.9, 4.), (50.5, -40.85), (50.5, -47.9), (47.4, -51), (30, -51)]
    frente = fora + [(53.83, -13), (45.8, -26.9, 4.), (50.5, -35.04), (50.5, -47.9), (47.4, -51), (30, -51)]
    A.append(k.contorno('Chapa de trás', tras, -10., -4.5, 0., .8)); A.append(k.contorno('Meio', tras, -4.6, 4.6)); A.append(k.contorno('Chapa da frente', frente, 4.5, 7.5, .8, .8))
    ref = [k.casco('Reforço de ' + t, V([(39, a), (50.5, a), (50.5, b), (39, b)], -9.99) + [(39.433, -13.7, c), (39.433, -13.7, e), (38, -13.7, c), (38, -13.7, e)]) for t, a, b, c, e in (('cima', 0, -20., -4.9, -15.1), ('baixo', -33.8, -51, -38.7, -46.1))]
    A.append(k.boole('INTERSECT', 'Reforços sem tapar a polia', k.boole('UNION', '', *ref), k.contorno('Contorno do braço', tras, -15., -9.)))
    A.append(k.liga(ad, None, k.casco('Pé do fim de curso (original)', V([(0, -62), (14.99, -62), (16.99, -60), (16.99, -59), (0, -59)], 11.5) + V([(0, -56), (16.99, -56), (0, -62), (14.99, -62), (16.99, -60)], 9.5) + V([(0, -62), (14.99, -62), (16.99, -60), (16.99, -56), (0, -56)], -8.5))))
    C += varoes(k, I, ad, 30.3)
    k.secao('Passagem da correia e da polia (Bear)')
    oc = [(5, -38.1), (5, -18.9), (2.1, -16), (-2.1, -16), (-5, -18.9), (-5, -38.1), (-2.1, -41), (2.1, -41)]
    C.append(k.casco('Passagem da correia', [(u, v, z) for u in (-2, 24.995) for v, z in oc]))
    C.append(k.casco('Alargamento', [(24.9, v, z) for v, z in ((5, -37.4), (5, -18.9), (2.1, -16), (-2.1, -16), (-5, -18.9), (-5, -37.4))] + [(24.995, v, z) for v, z in ((5, -37.4), (5, -18.9), (2.1, -16), (-2.1, -16), (-5, -18.9), (-5, -37.4))] + [(27., v, z) for v in (4.5, -4.5) for z in (-35.4, -18.4)] + [(27.4, v, -18.4) for v in (4.5, -4.5)]))
    C.append(k.caixa('Espaço da polia', (26.9, 62.), (-4.5, 4.5), (-35.4, -18.4)))
    k.secao('Motor do X: parafusos e rebaixo (Bear)'); mu, mz = 58.5, -26.9; m = 15.5
    for su, sz in ((1, 1), (-1, 1), (-1, -1)):
        c = (mu + m * su, mz + m * sz); C += [k.gota('Parafuso do motor', c, -9., 9., 1.625, 1.83, 'V'), k.gota('Cabeça do parafuso', c, -16., -7., 2.9, 3.1, 'V')]
    k.secao('Pé do fim de curso: furos e marca (original)'); pe = []
    for v in (6.5, -3.0): pe += [k.cil('Furo do pé', (7.525, v), -63., -55.5, .85), k.cone('Entrada', (7.525, v), -62.01, -59., 1.15, .85)]
    pe.append(k.casco('Marca do pé', [(-.5, -1, -60.62), (-.5, .74, -62), (-.5, -2.74, -62), (1.75, -1, -62), (-.5, .74, -63), (-.5, -2.74, -63), (1.75, -1, -63)])); C.append(k.liga(ad, None, k.boole('UNION', 'Furos e marca do pé', *pe)))
    k.secao('Fendas de reforço (Bear)'); fe = [fenda(k, *q) for q in FEN] + [k.caixa('Fenda', (76.94, 77.06), (-3.66, 4.16), (-13.05, -9.75)), k.caixa('Fenda', (36.59, 61.8), (.3, .4), (-4., -2.))]
    C.append(k.liga(I['Fendas de reforço'], k.junta(*fe))); fecha(k, I, A, casa, C, (-153.775, -15.804, 247.1846), True); return k.g

def orla(L, e):                         # afasta um contorno convexo (V, Z) para fora
    n = len(L); R = []; ar = sum(L[i][0] * L[(i + 1) % n][1] - L[(i + 1) % n][0] * L[i][1] for i in range(n)); sg = 1 if ar > 0 else -1
    for i in range(n):
        a, b, c = L[i - 1], L[i], L[(i + 1) % n]
        def nn(p, q): x, y = q[0] - p[0], q[1] - p[1]; l = math.hypot(x, y); return sg * y / l, -sg * x / l
        n1, n2 = nn(a, b), nn(b, c); w = 1 + n1[0] * n2[0] + n1[1] * n2[1]; R.append((b[0] + e * (n1[0] + n2[0]) / w, b[1] + e * (n1[1] + n2[1]) / w))
    return R

def idler(col):
    k = K('x_end_idler'); I, ad, f, soma, casa, corta = comum(k, col, 41.0, [('Esticador da correia, na adaptada', [('Face da frente puxada para fora (mm)', 1.8, 'O nosso esticador é mais largo. Na Bear é zero')])])
    d = I['d']; x = f * I['Face da frente puxada para fora (mm)']; y = f * (I['Face da frente puxada para fora (mm)'] + .3); A, C = [soma], [corta]; k.secao('Corpo (Bear)')
    A.append(k.casco('Bloco', [(0, 9.5, 0), (31.44, 9.5, 0), (37.44, 9.5, -7.35), (37.44, 9.5, -50.65), (33.07, 9.5, -56), (0, 9.5, -56), (0, 7.5, -H), (33.44, 7.5, -H), (39.433, 7.5, -7.35), (39.433, 7.5, -50.65), (39.433, 1.5, 0), (39.433, 1.5, -H), (0, -5, 0), (0, -5, -H), (39.433, -5, 0), (39.433, -5, -H)]))
    A.append(k.liga(ad, None, k.casco('Parede de trás (original)', [(u, v, z) for u in (0, 39.433) for v, z in ((-4, 0), (-9.5, 0), (-9.5, -56), (-7.5, -H), (-4, -H))])))
    # original: parede mais grossa ao lado do fuso, com o alívio redondo à volta dele. Na adaptada a parede vem toda do perfil da coluna
    faixa = k.casco('Parede mais grossa', [(0, -9, -47.6), (0, -9.5, -47.6), (16, -9.5, -47.6), (1.925, -11.425, -44.27), (16, -11.425, -44.27), (0, -9, d - 13.6 + .8 * f), (0, -9.5, d - 13.6 + .8 * f), (1.925, -11.425, d - 13.6 + .8 * f), (16, -11.425, d - 13.6 + .8 * f), (16, -9, d - 13.6 + .8 * f), (16, -9, -47.6)])
    remate = k.casco('Apoio a 45° da casa da porca', [(u, v, d + z) for u, v, z, _, _ in ((0, -9.5, -15.09, 0, 1), (.3, -9.8, -15.5, 0, 1), (1., -10.5, -15.5, 0, 1), (1.925, -11.425, -14.58, 0, 1), (9, -11.425, -14.58, 0, 1), (0, -11.09, -13.5, 1, 0), (.3, -11.8, -13.5, 1, 0), (1., -12.5, -13.5, 1, 0), (9, -12.5, -13.5, 1, 0), (0, -9, -13.4, 0, 0), (9, -9, -13.4, 0, 0))])
    al = [k.cil('Alívio do fuso', S, -50., 1., 5.0), k.casco('Alívio do fuso', [(11.525, -16, z) for z in (-50., 1.)] + [(11.525 + 6 * math.cos(a), -16 + 6 * math.sin(a), z) for a in (math.radians(q * 5.625) for q in range(17)) for z in (-50., 1.)]),
          k.boole('DIFFERENCE', 'Canto de 1,5 mm', k.casco('', prisma(((8.029, -11.425), (7.464, -11.425), (8.405, -11.094), (7.464, -11.6), (8.5, -11.6)), (-50., 1.))), k.cil('', (7.464, -9.925), -51., 2., 1.5))]
    remate = k.boole('DIFFERENCE', 'Apoio com o furo da porca', remate, k.cil('', S, -30., 1., k_r(k, f, I)))
    A.append(k.liga(ad, None, k.boole('DIFFERENCE', 'Parede com o alívio do fuso (original)', k.boole('UNION', '', faixa, remate), *al))); A[0] = k.liga(ad, soma, k.boole('DIFFERENCE', 'Coluna com o alívio do fuso (original)', A[0], k.boole('INTERSECT', '', al[1], k.caixa('', (11., 14.5), (-12., -9.5), (-47.6, d + (-14.))))))
    vb, vt = 9.5, 11.425 + x; zz = (1.925 + x) * 1.7295
    A.append(k.casco('Painel da frente', [(0, 9.3, -9.2), (0, 9.3, -47.6), (24.6, vb, -9.2), (24.6, vb, -47.6), (0, vb, -9.2), (0, vb, -47.6), (0, vb + x, -9.2 - x * 1.7295), (0, vb + x, -47.6 + x * 1.7295), (1.925, vt, -9.2 - zz), (1.925, vt, -47.6 + zz), (24.6 - zz, vt, -9.2 - zz), (24.6 - zz, vt, -47.6 + zz)]))
    C += varoes(k, I, ad, 27.25); k.secao('Ponta dos varões (Bear)'); pf = []
    for z in (-6., -51.): pf += [k.gota('Furo para empurrar o varão', (0., z), 30., 41., 1.325, 1.525, 'U'), k.cone('Saída', (0., z), 39.433 - 1., 39.45, 1.325, 1.732, 'U'), k.cone('', (0., z), 30.2, 30.55, 2.3, 1.65, 'U'), k.cone('', (0., z), 30.5, 31.25, 1.65, 1.325, 'U')]
    C.append(k.liga(ad, None, k.boole('UNION', '', *pf)))
    k.secao('Encaixe do esticador (Bear)')
    def oct8(e): return [(a, b) for a, b in orla([(-8.125, -38.13), (-8.125, -18.21), (-4.115, -14.2), (4.115, -14.2), (8.125, -18.21), (8.125, -38.13), (3.655, -42.6), (-3.655, -42.6)], e)]
    mais = lambda v: v + y if v > 6 else v           # só a face da frente se afasta
    enc = k.casco('Encaixe', [(-2, mais(v), z) for v, z in oct8(0.)] + [(u, mais(v), z) for s in (1, -1) for u, v, z in ((16.53, 8.125 * s, -38.13), (21.275, 8.125 * s, -33.38), (21.275, 8.125 * s, -22.96), (16.53, 8.125 * s, -18.21), (17.64, 5.44 * s, -40.81), (23.965, 5.44 * s, -34.49), (23.965, 5.44 * s, -21.85), (17.64, 5.44 * s, -15.53), (18.0, 5 * s, -41.25), (24.4, 5 * s, -34.7), (24.4, 5 * s, -21.66), (18.0, 5 * s, -15.09), (18., 3.655 * s, -42.6), (18., 4.115 * s, -14.2))])
    bump = k.casco('Encosto do meio', [(u, v, z) for v in (-6, 6) for u, z in ((31, -33.77), (31, -22.57), (30.5, -33.27), (27, -29.77), (27, -26.57), (30.5, -23.07))])
    fun = k.casco('Fundo do encaixe', [(u, v, z) for u in (10, 30.5) for v, z in ((5, -41.25), (3.655, -42.6), (-3.655, -42.6), (-5, -41.25), (-5, -15.09), (-4.115, -14.2), (4.115, -14.2), (5, -15.09))])
    C.append(k.boole('DIFFERENCE', 'Encaixe com o encosto', k.boole('UNION', '', enc, fun), bump)); NB = 8
    an = [(1 - math.sin(q * math.pi / 2 / NB), 1 - math.cos(q * math.pi / 2 / NB)) for q in range(NB + 1)]      # (U, afastamento) da boca arredondada de 1 mm
    C += [k.casco('Boca arredondada', [(u, mais(v), z) for u, e in an[q:q + 2] for v, z in oct8(e)]) for q in range(NB)]
    for z in (-17.82, -38.52): C += [k.gota('Parafuso do esticador', (0., z), 28., 41., 1.65, 1.85, 'U'), k.gota('Cabeça', (0., z), 36.733, 41., 2.9, 3.1, 'U')]
    k.secao('Fendas de reforço (Bear)'); fe = [fenda(k, *q) for q in FEN] + [k.caixa('Fenda', (33.7, 33.8), (a, a + .1), z) for a in (-4.2, 4.1) for z in ((-40.17, -36.87), (-19.47, -16.17))]
    C.append(k.liga(I['Fendas de reforço'], k.junta(*fe))); fecha(k, I, A, casa, C, (153.96, -15.725, 247.1846), False); return k.g

def novo(repo):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(repo + '/biblioteca.blend', link=True) as (a, b): b.node_groups = ['Filete de entrada Bossard']; b.materials = ['PEÇAS IMPRESSAS']
    return bpy.data.node_groups['Filete de entrada Bossard'], bpy.data.materials['PEÇAS IMPRESSAS']
def peca(nome, g, mat):
    me = bpy.data.meshes.new(nome); o = bpy.data.objects.new(nome, me); m = o.modifiers.new(nome, 'NODES'); m.node_group = g; bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    for i in g.interface.items_tree:
        if i.item_type == 'SOCKET' and i.in_out == 'INPUT': getattr(m.properties.inputs, i.identifier).value = mat if i.name == 'Material' else i.default_value
    o.update_tag(); bpy.context.view_layer.update(); return o
NOTA = {'x_end_motor': '- Parede ao lado do fuso lisa e tangente ao furo da porca T8, que continua a direito de alto a baixo. Parede e cava são um só perfil; na Bear há um degrau de 1 mm.\n- Sem o pé de 4 mm com os dois furos do fim de curso, que não se usa; a face de baixo fica a 58 mm do topo.\n- Furos dos varões do X 6,5 mm mais fundos.\n', 'x_end_idler': '- Parede ao lado do fuso num só plano, tangente ao furo da porca T8, que continua a direito de alto a baixo. Parede e cava são um só perfil.\n- Face da frente e encaixe do esticador 1,8 mm e 2,1 mm mais para fora, para o nosso esticador.\n- Furos dos varões do X abertos até à face de fora.\n'}
def limites(g):         # até onde se pode arrastar cada medida do apoio
    for i in g.interface.items_tree:
        if i.item_type == 'SOCKET' and i.name.startswith('Apoio da porca T8'): i.min_value = 5. if 'inclinação' in i.name else .1; i.max_value = 90. if 'inclinação' in i.name else 179. if '°' in i.name else 30.
def anexo(n): return f"""{n}, copiado da Bear e adaptado à P3Steel (1 de janeiro de 2027)

Peça do eixo X. Ligar a coleção "{n}", com o Empty na origem: está em coordenadas da máquina.
Um só modificador, "{n}". A entrada "Adaptada à P3Steel" ligada dá a nossa peça; desligada dá a cópia da peça original da Bear. Não há malhas importadas nem moldes.
Imprimir com a face da porca T8 na mesa.

Origem: x_end da BearExxa, versão MK2.5S, de Grégoire Saunier (github.com/gregsaun/bear_extruder_and_x_axis, ficheiro source/bear_extruder_x_axis_mk2.5s.step), GPL 3.0. Este desenho segue essas medidas e mantém a licença GPL 3.0.

O que muda na adaptada:
- Casa da porca do Z com 8 mm em vez de 13,5; furo de 10,5 mm e dois Bossard BN 2043 3x10 para a porca T8 da Ender 3, em vez da porca da Prusa com M3.
- Apoio por baixo da casa da porca, em revolução à volta do fuso (desenho de Ricardo): começa atrás do fuso, acaba à frente num chanfro que sobe até ao anel, e deixa livres os furos dos varões. Início, ângulo, altura, raio e inclinação do chanfro são entradas.
- Aba de cima do aperto igual à de baixo, porque a casa da porca ficou mais baixa.
- Cavidade das porcas M3 do aperto com 5,7 mm entre faces em vez de 5,37, para a porca entrar sem forçar.
- Um rolamento LM8LUU com batente em baixo, em vez de dois LM8UU com batentes a meio.
{NOTA[n]}Ferragens por ponta: dois Bossard 3x10 e dois M3x12 com porca M3, a 12 e 46 mm do topo.
Feito por scripts/pontas_x_da_bear.py.
"""
if __name__ == '__main__':
    import os; repo, saida = sys.argv[1:3]
    for n, f in (('x_end_motor', motor), ('x_end_idler', idler)):
        bib, mat = novo(repo); s = bpy.context.scene; s.unit_settings.system = 'METRIC'; s.unit_settings.length_unit = 'MILLIMETERS'; s.unit_settings.scale_length = .001
        cb = coluna(bib); gr = f(cb); limites(cb); limites(gr); o = peca(n, gr, mat); o['direcao_impressao'] = [0., 0., -1.]; o.data.materials.append(mat)
        c = bpy.data.collections.new(n); s.collection.children.link(c); s.collection.objects.unlink(o); c.objects.link(o); c['peca_tipo'] = 'Imprimir'
        for a in (a for sc in bpy.data.screens for a in sc.areas if a.type == 'VIEW_3D'): a.spaces[0].lens = 50.; a.spaces[0].clip_start = 100.; a.spaces[0].clip_end = 1e6
        t = bpy.data.texts.new('Anexo'); t.use_fake_user = True; t.write(anexo(n))
        d = f'{saida}/pecas/eixo_x'; os.makedirs(d, exist_ok=True)
        for l in bpy.data.libraries: l.filepath = '//../../biblioteca.blend'
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=f'{d}/{n}.blend', compress=True, relative_remap=False)
