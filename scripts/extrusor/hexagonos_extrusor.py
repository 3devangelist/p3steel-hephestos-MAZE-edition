"""Hexágonos em baixo relevo no carro do X e no corpo do extrusor (Ricardo, 2027-01-02, das 10:30 às 10:56).
Costas do carro, chanfro grande, topo e os dois lados, num só padrão desdobrado que dobra as arestas; 1 mm de fundo, paredes a 45 graus. Nada nas faces que assentam na mesa (Y -28,7).
Cada hexágono só se faz se a face existir toda à volta dele e se ficar parede por trás. Correr depois de insertos_extrusor.py. Uso: python hexagonos_extrusor.py PASTA_BLENDER"""
import bpy, sys, os, math
from mathutils.bvhtree import BVHTree
from mathutils import Matrix
from mathutils import Vector as V, Euler
R = os.path.abspath(sys.argv[-1]) + '/'; PE = R + 'pecas/extrusor/'
bpy.context.preferences.filepaths.save_version = 0
def abre(f): bpy.ops.wm.open_mainfile(filepath=f)
def grava(f, nota=''):
    if nota: next(t for t in bpy.data.texts if t.name.startswith('Anexo')).write('\n\nHEXÁGONOS (2027-01-02, pedido do Ricardo): ' + nota + '\n')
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
        w = s.gi.outputs['Peça']
        if s.mais: w = s.boo('UNION', w, s.local(s.mais), 'Encher')
        if s.menos: w = s.boo('DIFFERENCE', w, s.local(s.menos), 'Abrir')
        if s.depois: w = s.boo('UNION', w, s.local(s.depois), 'Encher no fim')
        sm = s.n('GeometryNodeSetMaterial'); s.K(w, sm.inputs[0]); sm.inputs['Material'].default_value = next(m for m in s.ob.data.materials if m and m.name.startswith('PEÇAS IMPRESSAS')) if any(m and m.name.startswith('PEÇAS IMPRESSAS') for m in s.ob.data.materials) else bpy.data.materials['PEÇAS IMPRESSAS']
        sw = s.n('GeometryNodeSwitch', input_type='GEOMETRY'); s.K(s.gi.outputs['Ligado'], sw.inputs[0]); s.K(s.gi.outputs['Peça'], sw.inputs[1]); s.K(sm.outputs[0], sw.inputs[2]); o = s.n('NodeGroupOutput'); s.K(sw.outputs[0], o.inputs[0])
        for i, n in enumerate(s.g.nodes): n.location = (i // 14 * 220, -(i % 14) * 170)
        x = s.ob.modifiers.new(s.nome, 'NODES'); x.node_group = s.g; x.show_expanded = False
        if indice is not None: s.ob.modifiers.move(len(s.ob.modifiers) - 1, indice)
X0, X1, YB, ZC, YR, ZR, ZT = -23.9, 28.1, -20.9, 264.65, -12.4, 256.2, 287.3          # lados, costas, início e fim do chanfro, topo
NOME = 'Hexágonos em baixo relevo'; PECAS = (('bear_carro_x', 'Bear - Carro X'), ('dissed_corpo', 'DissEd - Corpo do extrusor'))
HP = (X1 - X0) / 8; RI = (HP - .8) / 2; RH = RI * 2 / math.sqrt(3); PROF, FORA, BEIRA, PAREDE = 1., .35, .8, .85      # oito passos à largura: os hexágonos ficam a cavalo nas duas arestas
T = []
for f, n in PECAS:
    abre(PE + f + '.blend'); o = bpy.data.objects[n]
    if NOME in o.modifiers: sys.exit('Já está feito: ' + n)
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; T.append(BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [p.vertices for p in me.polygons]))
SL = math.hypot(YR - YB, ZC - ZR); t_ = V((0, (YR - YB) / SL, (ZR - ZC) / SL))
# face: (ponto de (u, v), normal, para onde vai v)
FACE = {'costas': (lambda u, v: V((u, YB, v)), V((0, 1, 0)), V((0, 0, 1))), 'chanfro': (lambda u, v: V((u, YB, ZC)) + t_ * (ZC - v), V((0, -t_.z, t_.y)), -t_), 'topo': (lambda u, v: V((u, YB - (v - ZT), ZT)), V((0, 0, 1)), V((0, -1, 0))),
        'esquerda': (lambda u, v: V((X0, YB - (X0 - u), v)), V((-1, 0, 0)), V((0, 0, 1))), 'direita': (lambda u, v: V((X1, YB - (u - X1), v)), V((1, 0, 0)), V((0, 0, 1)))}
DOBRAS = (('esquerda', 0, X0, -1), ('direita', 0, X1, 1), ('chanfro', 1, ZC, -1), ('topo', 1, ZT, 1))      # (face, eixo do padrão, onde dobra, lado)
def hexa(cu, cv, r): return [(cu + r * math.sin(k * math.pi / 3), cv + r * math.cos(k * math.pi / 3)) for k in range(6)]
def corta(P, e, k, lado):
    L = []
    for a, b in zip(P, P[1:] + P[:1]):
        da, db = (a[e] - k) * lado, (b[e] - k) * lado
        if da >= 0: L.append(a)
        if da * db < 0: t = da / (da - db); c = [a[q] + t * (b[q] - a[q]) for q in (0, 1)]; c[e] = k; L.append(tuple(c))
    return L
def bom(face, u, v, fundo):
    """a superfície está lá e, onde se cava, fica parede por trás"""
    f, n, _ = FACE[face]; p = f(u, v); d = min((h[3] for h in (t.ray_cast(p + n * 3, -n, 9) for t in T) if h[0]), default=9)
    if abs(d - 3) > .03: return False
    if not fundo: return True
    for t in T:
        h = t.ray_cast(p + n * 3, -n, 9)
        if h[0] and abs(h[3] - 3) < .03:
            k = t.ray_cast(h[0] - n * .02, -n, PROF + PAREDE); return k[0] is None
    return False
def serve(pedacos):
    for face, e, k, lado, cu, cv in pedacos:
        for r, fundo in ((RH + BEIRA * .8, 0), (RH, 1), (RH * .55, 1), (.01, 1)):
            P = hexa(cu, cv, r); P = [((a[0] * (6 - q) + b[0] * q) / 6, (a[1] * (6 - q) + b[1] * q) / 6) for a, b in zip(P, P[1:] + P[:1]) for q in range(6)]
            for u, v in P:
                if e is not None and (((u, v)[e]) - k) * lado < .05: continue
                if e is None and (face in ('costas', 'topo') and not X0 < u < X1 or face == 'esquerda' and u > X0 and v > ZC or face == 'direita' and u < X1 and v > ZC or face == 'costas' and not ZC < v < ZT or face == 'chanfro' and v > ZC or face == 'topo' and v < ZT): continue      # a beira passa a aresta: o padrão segue na outra face
                if not bom(face, u, v, fundo): return False
    return True
def procura(z0, par, conta=False):
    """z0: altura de uma fila; devolve os hexágonos que servem"""
    L = []; dv = HP * math.sqrt(3) / 2
    for j in range(-12, 7):
        for i in range(-6, 15):
            cu, cv = X0 + (i + .5 * ((j + par) % 2)) * HP, z0 + j * dv; lados = []
            dentro = X0 + RI < cu < X1 - RI
            if cu < X0 - RI + .01 or cu > X1 + RI - .01: lados = [[('esquerda' if cu < X0 else 'direita', None, 0, 0, cu, cv)]]
            elif dentro:
                if ZC + RH <= cv <= ZT - RH: lados = [[('costas', None, 0, 0, cu, cv)]]
                elif abs(cv - ZC) < 1.7: lados = [[('costas', 1, ZC, 1, cu, cv), ('chanfro', 1, ZC, -1, cu, cv)]]
                elif abs(cv - ZT) < 1.7: lados = [[('costas', 1, ZT, -1, cu, cv), ('topo', 1, ZT, 1, cu, cv)]]
                elif cv < ZC - RH: lados = [[('chanfro', None, 0, 0, cu, cv)]]
            elif abs(cu - X0) < .01 and cv > ZC + RH: lados = [[('costas', 0, X0, 1, cu, cv), ('esquerda', 0, X0, -1, cu, cv)]]
            elif abs(cu - X1) < .01 and cv > ZC + RH: lados = [[('costas', 0, X1, -1, cu, cv), ('direita', 0, X1, 1, cu, cv)]]
            if cv < ZC + RH:            # abaixo da dobra os lados vão para trás das costas
                if cu <= X0 + 12 and not (lados and lados[0][0][0] == 'esquerda'): lados.append([('esquerda', None, 0, 0, cu, cv)])
                if cu >= X1 - 12 and not (lados and lados[0][0][0] == 'direita'): lados.append([('direita', None, 0, 0, cu, cv)])
            L += [p for p in lados if serve(p) and not (p[0][0] in ('esquerda', 'direita') and cv < 238 and X0 - 7.8 < cu < X1 + 7.8)]      # abaixo da janela do rolamento, só no corpo
    return L
if os.environ.get('HEX'): z0, par = eval(os.environ['HEX']); R_ = [(0, z0, par, procura(z0, par))]
else:
    R_ = []
    for par in (0, 1):
        for k in range(0, 23): z = 262. + k * .25; L = procura(z, par); R_.append((sum({'costas': 1.2, 'chanfro': 1.2}.get(p[0][0], .6) + (len(p) > 1) * .8 for p in L), z, par, L))
    R_.sort(key=lambda a: -a[0]); print('#', [(round(a[0], 1), a[1], a[2], len(a[3])) for a in R_[:6]])
_, z0, par, L = R_[0]; print('#filas', z0, par, {k: sum(p[0][0] == k for p in L) for k in FACE}, 'dobrados', sum(len(p) > 1 for p in L))
def mete(q):
    for face, (f, n, w) in FACE.items():
        C = [p[0] for p in L if len(p) == 1 and p[0][0] == face]
        if not C: continue
        j = q.n('GeometryNodeJoinGeometry'); j.label = 'Centros: ' + face
        for c in C: a = q.n('GeometryNodePoints'); a.inputs['Count'].default_value = 1; a.inputs['Position'].default_value = f(c[4], c[5]) + n * (FORA - PROF) / 2; q.K(a.outputs[0], j.inputs[0])
        c = q.n('GeometryNodeMeshCone', fill_type='NGON'); c.label = 'Hexágono'; c.inputs['Vertices'].default_value = 6; c.inputs['Depth'].default_value = PROF + FORA; c.inputs['Radius Bottom'].default_value = RH - PROF * 2 / math.sqrt(3); c.inputs['Radius Top'].default_value = RH + FORA * 2 / math.sqrt(3)
        ce = q.n('GeometryNodeTransform'); q.K(c.outputs['Mesh'], ce.inputs[0]); ce.inputs['Translation'].default_value = (0, 0, -(PROF + FORA) / 2); i = q.n('GeometryNodeInstanceOnPoints'); q.K(j.outputs[0], i.inputs['Points']); q.K(ce.outputs[0], i.inputs['Instance'])
        i.inputs['Rotation'].default_value = Matrix((w, n.cross(w), n)).transposed().to_euler(); r = q.n('GeometryNodeRealizeInstances'); q.K(i.outputs[0], r.inputs[0]); q.menos.append(r.outputs[0])
    for p in L:
        if len(p) < 2: continue
        for (face, e, k, lado, cu, cv), (outra, *_r) in ((p[0], p[1]), (p[1], p[0])):
            f, n, _ = FACE[face]; nb = (n + FACE[outra][1]) / (1 + n.dot(FACE[outra][1])); pts = []
            for r, h in ((RH - PROF * 2 / math.sqrt(3), -PROF), (RH + FORA * 2 / math.sqrt(3), FORA)):
                pts += [f(u, v) + (nb if abs((u, v)[e] - k) < 1e-6 else n) * h for u, v in corta(hexa(cu, cv, r), e, k, lado)]
            q.menos.append(q.casco(pts, 'Hexágono dobrado'))
for f, n in PECAS:
    abre(PE + f + '.blend'); o = bpy.data.objects[n]; q = Nos(o, NOME); mete(q); m = o.modifiers.find('Material de impressão'); q.fecha(m if m >= 0 else None); grava(PE + f + '.blend', 'hexágonos de 1 mm de fundo nas costas, no chanfro, no topo e nos lados do carro e do corpo, seguidos de uma face para a outra. Desligam-se no modificador.')
