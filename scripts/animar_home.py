"""P3Steel_montagem.blend: anima o home completo da máquina, com a sonda apanhada na doca, a medir a mesa e a ser largada. Correr com a montagem aberta. Não grava. Pode repetir-se.
Cada conjunto só anda no seu eixo. As correias e os fusos não se mexem na animação.
Para tirar a animação: definir TIRAR = True antes de correr; tudo volta à posição de acoplar."""
import bpy
TIRAR = globals().get('TIRAR', False)
FPS, NOME = 25, 'Home'
s = bpy.context.scene; ob = bpy.data.objects
BX, BZ, MY = 111.6, -2.0, 107.5             # posição de acoplar, igual à do por_na_montagem.py
DESCE = 2.45                                 # quanto a sonda desce quando fica pousada na doca
TOPO = 206.85                                # bico acima do vidro quando dispara o fim de curso do Z
SX, SY, SZ = 16.03, 3.48, 10.7               # switch da sonda em relação ao bico: direita, trás, baixo
XH, YH = -111.0, 108.0                       # onde disparam os fins de curso do X e do Y
XC, YC = .29 - SX, -10.75                      # bico e mesa com o switch por cima do centro do vidro
# (segundos, bico X, bico acima do vidro, mesa Y, marca, sonda): None fica igual
PASSOS = [
 (.0, 20, 45, 20, 'Início', 'doca'), (.6, None, None, None, None, 'doca'),
 (2.6, None, TOPO, None, 'Z: topo', 'doca'), (.3, None, TOPO - 5, None, None, 'doca'), (.8, None, TOPO, None, None, 'doca'), (.3, None, None, None, None, 'doca'),
 (1.8, XH, None, None, 'X: home', 'doca'), (.3, XH + 5, None, None, None, 'doca'), (.8, XH, None, None, None, 'doca'), (.3, None, None, None, None, 'doca'),
 (1.4, None, None, YH, 'Y: home', 'doca'), (.3, None, None, YH - 5, None, 'doca'), (.8, None, None, YH, None, 'doca'), (.3, None, None, MY, None, 'doca'),
 (2.4, BX, None, None, 'Vai à doca', 'doca'), (2.8, None, 20, None, None, 'doca'),
 (1.6, None, BZ, None, 'Apanha a sonda', 'salta'), (.6, None, None, None, None, 'cabeça'),
 (1.4, None, 30, None, None, 'cabeça'), (1.8, XC, None, None, None, 'cabeça'), (1.4, None, None, YC, 'Mede a mesa', 'cabeça'),
 (1.6, None, SZ, None, None, 'cabeça'), (.3, None, None, None, None, 'cabeça'), (.5, None, SZ + 4, None, None, 'cabeça'),
 (1.0, None, SZ, None, 'Z zero', 'cabeça'), (.5, None, None, None, None, 'cabeça'), (1.2, None, 30, None, None, 'cabeça'),
 (1.4, None, None, MY, None, 'cabeça'), (1.8, BX, None, None, 'Volta à doca', 'cabeça'), (1.6, None, BZ, None, None, 'cabeça'),
 (.4, None, None, None, None, 'cabeça'), (.8, BX - 5, None, None, 'Larga para o lado', 'larga'), (.4, None, None, None, None, 'doca'),
 (1.6, None, 30, None, None, 'doca'), (2.0, 0, None, 0, 'Pronta', 'doca'), (1.0, None, None, None, None, 'doca')]
X0, Z0 = BX - 2.67, 71.3 + BZ - 173.02
def limpa(o):
    d = o.animation_data; a = d and d.action
    if a and a.name.startswith((NOME + ' - ', 'Sonda - apanhar e largar')):
        o.animation_data_clear()
        if not a.users: bpy.data.actions.remove(a)
def curvas(o): return [c for l in o.animation_data.action.layers for st in l.strips for b in st.channelbags for c in b.fcurves]
def anima(o, k):                              # k: {eixo: [(fotograma, valor, interpolação)]}
    for e, pts in k.items():
        for f, v, i in pts: o.location[e] = v; o.keyframe_insert('location', index=e, frame=f)
    o.animation_data.action.name = NOME + ' - ' + o.name
    for c in curvas(o):
        tipo = {round(f): i for f, v, i in k.get(c.array_index, [])}
        for p in c.keyframe_points: p.handle_left_type = p.handle_right_type = 'AUTO_CLAMPED'; p.interpolation = tipo.get(round(p.co.x), 'BEZIER')
G = {n: ob[n] for n in ('EXTRUSOR', 'EIXO X', 'CORREIA X', 'FIM DE CURSO X', 'KLICKY - Sonda', 'EIXO Y - MESA (anda no Y)', 'CAMA MK2B', 'ÁREA REAL DO BICO')}
cab, sonda = G['EXTRUSOR'], G['KLICKY - Sonda']
no_z = [G[n] for n in ('EIXO X', 'CORREIA X', 'FIM DE CURSO X')]; no_y = {G['EIXO Y - MESA (anda no Y)']: 0, G['CAMA MK2B']: -31.99, G['ÁREA REAL DO BICO']: -31.99}
no_y = {o: b for o, b in no_y.items() if o.parent != G['EIXO Y - MESA (anda no Y)']}      # o que está preso à mesa já anda com ela
for o in G.values():
    if o.parent != G['EIXO Y - MESA (anda no Y)']: limpa(o)
cab.location.x = X0; sonda.location = (X0, 0, Z0)
for o in no_z: o.location.z = Z0
for o, b in no_y.items(): o.location.y = b + MY
MARCAS = {p[4] for p in PASSOS} | {'Apanhar', 'Acoplada', 'Largar', 'Solta'}
for m in [m for m in s.timeline_markers if m.name in MARCAS]: s.timeline_markers.remove(m)
acoplada = 1
if not TIRAR:
    kx, kz, ky, sx, sz = [], [], [], [], []; t, x, z, y = 1.0, None, None, None; xo, zo, yo = PASSOS[0][1:4]
    for dur, x, z, y, marca, so in PASSOS:
        f0 = round(t); t += dur * FPS; f = round(t); x, z, y = (xo if x is None else x), (zo if z is None else z), (yo if y is None else y)
        lin = 'LINEAR' if so == 'larga' else 'BEZIER'
        if so == 'larga': kx[-1] = (kx[-1][0], kx[-1][1], 'LINEAR')
        kx.append((f, x - 2.67, 'BEZIER')); kz.append((f, 71.3 + z - 173.02, 'BEZIER')); ky.append((f, y, 'BEZIER'))
        if so == 'doca': sx.append((f, X0, 'BEZIER')); sz.append((f, Z0 - DESCE, 'BEZIER'))
        elif so == 'cabeça': sx.append(kx[-1]); sz.append(kz[-1])
        elif so == 'salta': sx.append((f, X0, 'BEZIER')); sz += [(f - 2, Z0 - DESCE, 'LINEAR'), (f + 1, Z0, 'BEZIER')]; acoplada = f + 5
        elif so == 'larga':               # os V obrigam a sonda a descer tanto como a cabeça anda, até 1,7 mm
            n = f - f0; a = f0 + max(1, int(n * 1.7 / abs(x - xo))); sz[-1] = (f0, Z0, 'LINEAR'); sx.append((f, X0, 'BEZIER')); sz += [(a, Z0 - 1.7, 'LINEAR'), (a + 2, Z0 - DESCE, 'BEZIER'), (f, Z0 - DESCE, 'BEZIER')]
        if marca: s.timeline_markers.new(marca, frame=f0 if dur else f)
        xo, zo, yo = x, z, y
    s.render.fps = FPS; s.frame_start, s.frame_end = 1, round(t)
    anima(cab, {0: kx}); anima(sonda, {0: sx, 2: sz})
    for o in no_z: anima(o, {2: kz})
    for o, b in no_y.items(): anima(o, {1: [(f, b + v, i) for f, v, i in ky]})
s.frame_set(acoplada); bpy.context.view_layer.update()
result = {'animado': not TIRAR, 'fotogramas': s.frame_end if not TIRAR else 0, 'fotograma': s.frame_current, 'marcas': [[m.name, m.frame] for m in s.timeline_markers if m.name in MARCAS],
          'posicao': {n: [round(v, 2) for v in o.matrix_world.translation] for n, o in G.items()}}
print(result)
