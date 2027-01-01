"""P3Steel_montagem.blend: anima o home completo da máquina, com a sonda em berço apanhada na doca em bloco (encostar à direita), a medir a mesa e a ser largada (subir o Z). Correr com a montagem aberta. Não grava. Pode repetir-se.
Cada conjunto só anda no seu eixo. As correias e os fusos não se mexem na animação.
Com duas máquinas na montagem, anima as duas: a segunda são os mesmos nomes com " (preta)".
Para tirar a animação: definir TIRAR = True antes de correr; tudo volta à posição de acoplar."""
import bpy
TIRAR = globals().get('TIRAR', False)
FPS, NOME = 25, 'Home'
s = bpy.context.scene; ob = bpy.data.objects
BX, BZ, MY = 111.5, 12.7, 107.5              # posição de acoplar (bico); a da mesa (MY) não conta para encaixar
LARGA = 13                                   # quanto o Z sobe para a cabeça sair do berço
TOPO = 206.85                                # bico acima do vidro quando dispara o fim de curso do Z
SX, SY, SZ = 31.4, 4.08, 4.6               # switch da sonda em relação ao bico: direita, trás, baixo
XH, YH = -111.0, 108.0                       # onde disparam os fins de curso do X e do Y
XC, YC = .29 - SX, -14.23 + SY                    # bico e mesa com o switch por cima do centro do vidro
# (segundos, bico X, bico acima do vidro, mesa Y, marca, sonda): None fica igual
PASSOS = [
 (.0, 20, 45, 20, 'Início', 'doca'), (.6, None, None, None, None, 'doca'),
 (2.6, None, TOPO, None, 'Z: topo', 'doca'), (.3, None, TOPO - 5, None, None, 'doca'), (.8, None, TOPO, None, None, 'doca'), (.3, None, None, None, None, 'doca'),
 (1.8, XH, None, None, 'X: home', 'doca'), (.3, XH + 5, None, None, None, 'doca'), (.8, XH, None, None, None, 'doca'), (.3, None, None, None, None, 'doca'),
 (1.4, None, None, YH, 'Y: home', 'doca'), (.3, None, None, YH - 5, None, 'doca'), (.8, None, None, YH, None, 'doca'), (.3, None, None, MY, None, 'doca'),
 (1.4, 60, None, None, 'Vai à doca', 'doca'), (2.8, None, BZ, None, None, 'doca'), (.3, None, None, None, None, 'doca'),
 (1.8, BX, None, None, 'Apanha a sonda', 'doca'), (.6, None, None, None, None, 'doca'),
 (1.8, 60, None, None, None, 'cabeça'), (.8, None, 30, None, None, 'cabeça'), (1.4, XC, None, None, None, 'cabeça'), (1.4, None, None, YC, 'Mede a mesa', 'cabeça'),
 (1.6, None, SZ, None, None, 'cabeça'), (.3, None, None, None, None, 'cabeça'), (.5, None, SZ + 4, None, None, 'cabeça'),
 (1.0, None, SZ, None, 'Z zero', 'cabeça'), (.5, None, None, None, None, 'cabeça'), (1.0, None, BZ, None, None, 'cabeça'), (.3, None, None, None, None, 'cabeça'),
 (2.4, BX, None, None, 'Volta à doca', 'cabeça'), (.6, None, None, None, None, 'cabeça'),
 (1.4, None, BZ + LARGA, None, 'Larga a subir o Z', 'doca'), (.3, None, None, None, None, 'doca'),
 (2.0, 0, None, 0, 'Pronta', 'doca'), (1.0, None, None, None, None, 'doca')]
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
MARCAS = {p[4] for p in PASSOS} | {'Apanhar', 'Acoplada', 'Largar', 'Solta', 'Larga para o lado'}
for m in [m for m in s.timeline_markers if m.name in MARCAS]: s.timeline_markers.remove(m)
def maquina(suf):
    G = {n: ob[n + suf] for n in ('EXTRUSOR', 'EIXO X', 'CORREIA X', 'FIM DE CURSO X', 'KLICKY - Sonda', 'EIXO Y - MESA (anda no Y)', 'CAMA MK2B', 'ÁREA REAL DO BICO')}
    cab, sonda = G['EXTRUSOR'], G['KLICKY - Sonda']
    no_z = [G[n] for n in ('EIXO X', 'CORREIA X', 'FIM DE CURSO X')]; no_y = {G['EIXO Y - MESA (anda no Y)']: 0, G['CAMA MK2B']: -31.99, G['ÁREA REAL DO BICO']: -31.99}
    no_y = {o: b for o, b in no_y.items() if o.parent != G['EIXO Y - MESA (anda no Y)']}      # o que está preso à mesa já anda com ela
    for o in G.values():
        if o.parent != G['EIXO Y - MESA (anda no Y)']: limpa(o)
    cab.location.x = X0; sonda.location = (X0, 0, Z0)
    for o in no_z:                                # o que está preso ao EIXO X já anda com ele: fica parado em relação a ele
        o.location.z = Z0 if o.parent != G['EIXO X'] else -o.matrix_parent_inverse.translation.z
    no_z = [o for o in no_z if o.parent != G['EIXO X']]
    for o, b in no_y.items(): o.location.y = b + MY
    acoplada = 1
    if not TIRAR:
        kx, kz, ky, sx, sz = [], [], [], [], []; t, x, z, y = 1.0, None, None, None; xo, zo, yo = PASSOS[0][1:4]
        for dur, x, z, y, marca, so in PASSOS:
            f0 = round(t); t += dur * FPS; f = round(t); x, z, y = (xo if x is None else x), (zo if z is None else z), (yo if y is None else y)
            kx.append((f, x - 2.67, 'BEZIER')); kz.append((f, 71.3 + z - 173.02, 'BEZIER')); ky.append((f, y, 'BEZIER'))
            if so == 'doca': sx.append((f, X0, 'BEZIER')); sz.append((f, Z0, 'BEZIER'))
            else: sx.append(kx[-1]); sz.append(kz[-1])
            if marca == 'Apanha a sonda': acoplada = f + 5
            if marca and not suf: s.timeline_markers.new(marca, frame=f0 if dur else f)
            xo, zo, yo = x, z, y
        s.render.fps = FPS; s.frame_start, s.frame_end = 1, round(t)
        anima(cab, {0: kx}); anima(sonda, {0: sx, 2: sz})
        for o in no_z: anima(o, {2: kz})
        for o, b in no_y.items(): anima(o, {1: [(f, b + v, i) for f, v, i in ky]})
    return acoplada, G
MAQ = [maquina(x) for x in ('', ' (preta)') if 'EXTRUSOR' + x in ob]
acoplada, G = MAQ[0]
s.frame_set(acoplada); bpy.context.view_layer.update()
result = {'animado': not TIRAR, 'fotogramas': s.frame_end if not TIRAR else 0, 'fotograma': s.frame_current, 'marcas': [[m.name, m.frame] for m in s.timeline_markers if m.name in MARCAS],
          'posicao': {n: [round(v, 2) for v in o.matrix_world.translation] for g in [m[1] for m in MAQ] for o in g.values() for n in [o.name]}}
print(result)
