"""Separa eixo_x_extrusor.blend: um ficheiro por peça em pecas/eixo_x e pecas/extrusor, e o eixo_x_extrusor.blend passa a submontagem (só instâncias e ferragens).
Uso: python separar_eixo_x.py <pasta blender>. Lê o eixo_x_extrusor.blend antigo e escreve por cima. pecas/comuns e as duas pontas desenhadas de raiz (pecas/eixo_x/x_end_motor.blend e x_end_idler.blend) têm de existir."""
import bpy, sys, os, math
from mathutils import Matrix, Vector
P = os.path.abspath(sys.argv[-1]) + '/'; ORI = P + 'eixo_x_extrusor.blend'; D = bpy.data
X, E = 'pecas/eixo_x/', 'pecas/extrusor/'; CFG = 'CONFIG - Porca e rolamento'
I, C, G = 'Imprimir', 'Comprar', 'Ignorar'
# ficheiro: (nome da coleção, tipo, objeto de origem, moldes, [sítios] ou None)
# sítios: (nome do Empty, objeto de onde vem a posição). None: peça única, em coordenadas da máquina.
PECAS = {
 X + 'config_porca_e_rolamento': (CFG, G, CFG, [], None),
 X + 'x_end_motor_anterior': ('x_end_motor (anterior)', I, 'x_end_motor', [], None),
 X + 'x_end_idler_anterior': ('x_end_idler (anterior)', I, 'x_end_idler', [], None),
 X + 'x_end_idler_tensioner': ('x_end_idler_tensioner', I, 'x_end_idler_tensioner', [], None),
 X + 'guia_x_8mm': ('Guia X - 8 mm', C, 'Guia X superior - 8 mm', [], [('Guia X - 8 mm | superior', 'Guia X superior - 8 mm'), ('Guia X - 8 mm | inferior', 'Guia X inferior - 8 mm')]),
 X + 'porca_t8': ('Porca T8 de latão', C, 'Porca T8 Z esquerda', [], [('Porca T8 de latão | Z esquerda', 'Porca T8 Z esquerda'), ('Porca T8 de latão | Z direita', 'Porca T8 Z direita')]),
 X + 'rolamento_z': ('Rolamento do Z', C, 'Rolamento Z esquerda', [], [('Rolamento do Z | esquerda', 'Rolamento Z esquerda'), ('Rolamento do Z | direita', 'Rolamento Z direita')]),
 E + 'ventoinha_40x40x20': ('Ventoinha 40x40x20 do hotend', C, 'Ventoinha 40x40x20 do hotend', [], None),
 E + 'nema17_bondtech_25mm': ('NEMA 17 Bondtech 25 mm - Extrusor', C, 'NEMA 17 Bondtech 25 mm - Extrusor', [], None),
 E + 'moldes_hotend': ('Moldes do hotend', G, 'Corte - Espaço do hotend', [], 'molde'),
 E + 'dissed_corpo': ('DissEd - Corpo do extrusor', I, 'DissEd - Corpo do extrusor', ['Klicky - Canal do fio + (extrusor)', 'Klicky - Canal do fio - (extrusor)', 'Corte - Corpo DissEd', 'Corte - Espaço do hotend (lados)'], None),
 E + 'dissed_tampa': ('DissEd - Tampa do extrusor', I, 'DissEd - Tampa do extrusor', [], None),
 E + 'dissed_suporte_ventoinha': ('DissEd - Suporte da ventoinha', I, 'DissEd - Suporte da ventoinha', [], None),
 E + 'dissed_carro_x': ('DissEd - Carro X', I, 'DissEd - Carro X', [], None),
 E + 'dissed_alavanca_sensor_ir': ('DissEd - Alavanca do sensor IR', I, 'DissEd - Alavanca do sensor IR', [], None),
 E + 'prusa_conduta_ventoinha': ('Prusa - Conduta da ventoinha', I, 'Prusa - Conduta da ventoinha', [], None),
 E + 'prusa_traseira_carro_x': ('Prusa - Traseira do carro X', I, 'Prusa - Traseira do carro X', [], None),
 E + 'bmg_caixa_traseira': ('BMG - Caixa traseira (rh_back)', C, 'BMG - Caixa traseira (rh_back)', [], None),
 E + 'bmg_caixa_frontal': ('BMG - Caixa frontal (rh_front 1-4 BSP)', C, 'BMG - Caixa frontal (rh_front 1-4 BSP)', [], None),
 E + 'bmg_cilindro_hotend': ('BMG - Cilindro do hotend', C, 'BMG - Cilindro do hotend', ['Corte - Corpo do extrusor com folga'], None),
 E + 'hotend': ('Hotend - Conjunto', C, 'Hotend - Conjunto', [], None),
 E + 'turbina_50x50x15': ('BQ Hephestos - Turbina 50x50x15', C, 'BQ Hephestos - Turbina 50x50x15', [], None),
 E + 'bear_carro_x': ('Bear - Carro X', I, 'Bear - Carro X', [], None),
 E + 'bear_guia_cabos_a': ('Bear - Guia de cabos A', I, 'Bear - Guia de cabos A', [], None),
 E + 'bear_guia_cabos_b': ('Bear - Guia de cabos B', I, 'Bear - Guia de cabos B', [], None),
}
# as traseiras da Bear são duas peças impressas em cada malha
for f, o in (('bear_traseira_canal_largo', 'Bear - Traseira do carro X (canal largo)'), ('bear_traseira', 'Bear - Traseira do carro X')):
    for lado in ('cima', 'baixo'): PECAS[E + f + '_' + lado] = (o + ' - ' + lado, I, o, [], None)
for f, o in (('tampa_extrusor', 'Tampa do extrusor'), ('clip_hotend', 'Clip do hotend'), ('traseira_carro_x', 'Traseira do carro X'), ('tampa_sensor_filamento', 'Tampa do sensor de filamento'), ('alavanca_sensor_filamento', 'Alavanca do sensor de filamento'), ('guia_cabos_a', 'Guia de cabos A'), ('guia_cabos_b', 'Guia de cabos B')):
    if f == 'traseira_carro_x':
        for lado in ('cima', 'baixo'): PECAS[E + 'bearexxa_' + f + '_' + lado] = ('BearExxa - ' + o + ' - ' + lado, I, 'BearExxa - ' + o, [], None)
    else: PECAS[E + 'bearexxa_' + f] = ('BearExxa - ' + o, I, 'BearExxa - ' + o, [], None)
# as pontas desenhadas de raiz (pontas_x_de_raiz.py) entram no lugar das anteriores, que ficam escondidas
NOVAS = [(X + 'x_end_motor', 'x_end_motor'), (X + 'x_end_idler', 'x_end_idler')]
# peças de pecas/comuns: objeto antigo -> (ficheiro, coleção, nome do Empty)
_K = 'pecas/comuns/'
COMUNS = {
 'NEMA 17 42BYGHW811 - X': (_K + 'nema17_42bygh.blend', 'NEMA 17 42BYGHW811 48 mm', 'NEMA 17 42BYGHW811 48 mm | X'),
 'Klicky - Íman do extrusor +': (_K + 'iman_6x3.blend', 'Íman 6x3 (polo N à vista)', 'Íman 6x3 | extrusor +'),
 'Klicky - Íman do extrusor -': (_K + 'iman_6x3.blend', 'Íman 6x3 (polo S à vista)', 'Íman 6x3 | extrusor -'),
 'Rolamento LM8UU - X cima esquerda': (_K + 'lm8uu.blend', 'LM8UU', 'LM8UU | X cima esquerda'),
 'Rolamento LM8UU - X cima direita': (_K + 'lm8uu.blend', 'LM8UU', 'LM8UU | X cima direita'),
 'Rolamento LM8UU - X baixo': (_K + 'lm8uu.blend', 'LM8UU', 'LM8UU | X baixo'),
}

def abre():
    """Abre o antigo e mostra as coleções escondidas: sem isso o Blender não calcula a posição dos objetos delas. Devolve o que é preciso para as voltar a esconder."""
    bpy.ops.wm.open_mainfile(filepath=ORI + '.antigo'); R = []
    def r(l):
        c = l.collection; R.append((c.name, l.hide_viewport, c.hide_viewport)); l.hide_viewport = False
        if c != bpy.context.scene.collection: c.hide_viewport = False
        for x in l.children: r(x)
    r(bpy.context.view_layer.layer_collection); H = {o: o.hide_viewport for o in D.objects if not o.library}
    for o in H: o.hide_viewport = False
    bpy.context.view_layer.update(); bpy.context.evaluated_depsgraph_get()
    for o, h in H.items(): o['_w'] = [x for l in o.matrix_world for x in l]; o.hide_viewport = h
    return R
def mundo(o): w = list(o['_w']); return Matrix([w[k:k + 4] for k in (0, 4, 8, 12)])
def lib(f, tipo, nome, link=True):
    with D.libraries.load(P + f, link=link, relative=True) as (a, b):
        assert nome in getattr(a, tipo), (f, nome); setattr(b, tipo, [nome])
    return getattr(b, tipo)[0]
def vistas():
    for s in D.screens:
        for a in s.areas:
            for v in a.spaces:
                if v.type == 'VIEW_3D': v.clip_start, v.clip_end, v.lens = 100, 1e6, 50
def grava(f):
    for o in D.objects:
        if '_w' in o.keys() and not o.library: del o['_w']
    vistas(); bpy.ops.outliner.orphans_purge(do_recursive=True)
    os.makedirs(os.path.dirname(P + f), exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=P + f, compress=True, relative_remap=True)
def limpa_coleccoes():
    for c in [c for c in D.collections if not c.library]: D.collections.remove(c)
def metade(ob, lado):
    """Cada traseira tem duas peças na mesma malha. A de y mais alto fica por baixo na máquina."""
    import bmesh
    limite = 31 if 'BearExxa' in ob.name else -2.7
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co.y > limite) != (lado == 'baixo')], context='VERTS'); bm.to_mesh(ob.data); bm.free()

def faz(f, col, tipo, nome, moldes, sitios):
    abre(); ob = D.objects[nome]
    M = {n: mundo(D.objects[n]) for n in [nome] + moldes}
    for n in M: D.objects[n].parent = None
    if col.endswith((' - cima', ' - baixo')):
        metade(ob, col.split(' - ')[-1])
        if 'BearExxa' in col and col.endswith('cima'): ob.modifiers['Aliviar malha'].ratio = 1   # tem poucos vértices, aliviada perdia a forma
        ob.name = ob.data.name = col
    if nome in ('Prusa - Conduta da ventoinha', 'BMG - Caixa frontal (rh_front 1-4 BSP)'): ob.modifiers.remove(ob.modifiers['Aliviar malha'])   # cortava as curvas
    limpa_coleccoes(); sc = bpy.context.scene
    c = D.collections.new(col); sc.collection.children.link(c); c['peca_tipo'] = tipo; c.objects.link(ob)
    ob.matrix_world = Matrix() if isinstance(sitios, list) else M[nome]
    ob.hide_render = ob.hide_viewport = False
    if tipo == G and nome != CFG: ob.hide_render = True
    # moldes partilhados: o espaço do hotend serve o corpo e a tampa
    part = None
    if f in (E + 'dissed_corpo', E + 'dissed_tampa'): part = lib(E + 'moldes_hotend.blend', 'objects', 'Corte - Espaço do hotend')
    velhos = {'Corte - Espaço do hotend': part}
    # CONFIG numa só peça: as guias (drivers) apontam para o ficheiro dela
    if ob.animation_data and nome != CFG: velhos[CFG] = lib(X + 'config_porca_e_rolamento.blend', 'objects', CFG)
    for n, nv in velhos.items():
        a = next((o for o in D.objects if o.name == n and not o.library), None)
        if a and nv and a != ob: a.user_remap(nv); D.objects.remove(a)
    mo = None
    if moldes or part or CFG in velhos:
        mo = D.collections.new('Moldes'); sc.collection.children.link(mo); mo['peca_tipo'] = G; mo.hide_render = True
        for n in moldes: mo.objects.link(D.objects[n]); D.objects[n].matrix_world = M[n]; D.objects[n].hide_viewport = False
        for o in (part, velhos.get(CFG)):
            if o: mo.objects.link(o)
    fica = {ob.name} | set(moldes) if not col.endswith((' - cima', ' - baixo')) else {ob.name}
    for o in [o for o in D.objects if not o.library and o.name not in fica]: D.objects.remove(o)
    txt = D.texts['Anexo']; L = txt.as_string(); txt.clear()
    pr = [k + ': ' + str(ob[k]) for k in ('nome_original', 'origem', 'autor', 'licenca', 'fonte') if k in ob.keys()]
    txt.write(col + '\nPeça do eixo_x_extrusor.blend, separada em 2026-12-31.\n' + '\n'.join(pr) + '\nAs notas do conjunto estão no Anexo de eixo_x_extrusor.blend.\n'); txt.use_fake_user = True
    if mo:
        bpy.context.view_layer.update()
        lc = bpy.context.view_layer.layer_collection.children.get('Moldes')
        if lc: lc.hide_viewport = True
    grava(f + '.blend')

def principal():
    R = abre(); sc = bpy.context.scene; nomes = []
    W = {o.name: mundo(o) for o in D.objects if not o.library}; VIS = {o.name: (o.hide_render, o.hide_viewport) for o in D.objects if not o.library}
    CO = {o.name: list(o.users_collection) for o in D.objects if not o.library}
    sai = set()
    def vazio(f, col, nome, cols, M, vis):
        e = D.objects.new(nome, None); e.instance_type = 'COLLECTION'; e.instance_collection = COL[(f, col)]; e.empty_display_size = 5; e.matrix_world = M; e.hide_render, e.hide_viewport = vis; nomes.append((e, nome))
        for c in cols: c.objects.link(e)
    COL = {}
    for f, (col, tipo, nome, mol, sit) in PECAS.items():
        sai |= {nome} | set(mol)
        if sit == 'molde': continue
        COL[(f, col)] = lib(f + '.blend', 'collections', col)
        for en, de in (sit if isinstance(sit, list) else [(col, None)]):
            sai.add(de or nome); vazio(f, col, en if en != nome else en, CO[de or nome], W[de] if de else Matrix(), VIS[de or nome])
    for f, col in NOVAS:
        COL[(f, col)] = lib(f + '.blend', 'collections', col); vazio(f, col, col, CO[col], Matrix(), (False, False))
        next(e for e, n in nomes if n == col + ' (anterior)').hide_viewport = True; next(e for e, n in nomes if n == col + ' (anterior)').hide_render = True
    for de, (f, col, en) in COMUNS.items():
        if (f, col) not in COL: COL[(f, col)] = lib(f, 'collections', col)
        sai.add(de); vazio(f, col, en, CO[de], W[de], VIS[de])
    # ferragens que estavam soltas ou em malhas locais
    md = D.objects['X - Parafuso M3x18'].modifiers[0].node_group; pi = next(i.identifier for i in md.interface.items_tree if i.name == 'Peça da biblioteca')
    def alvo(o, p): getattr(o.modifiers[0].properties.inputs, pi).value = p
    B = lambda n: next((o for o in D.objects if o.name == n and o.library), None) or lib('biblioteca.blend', 'objects', n)
    def pontos(nome, p, L, cols):
        me = D.meshes.new(nome); me.from_pydata([x[0] for x in L], [], []); a = me.attributes.new('rot', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', [c for x in L for c in x[1]])
        o = D.objects.new(nome, me); o.modifiers.new('Distribuir fixação', 'NODES').node_group = md; alvo(o, B(p)); [c.objects.link(o) for c in cols]; return o
    pose = lambda n, t=0: ((W[n] @ Vector((0, 0, t)))[:], W[n].to_euler()[:])
    bai, cim, vor, emb = 'Inserto M3 comprido - Esticador X baixo', 'Inserto M3 comprido - Esticador X cima', 'Inserto M3 Voron - Eixo do esticador X', 'Parafuso de embeber M3x16 - Eixo do esticador X'
    pontos('Esticador X - Inserto M3x5,7', 'Inserto M3x5,7', [pose(bai), pose(cim)], CO[bai]); pontos('Esticador X - Inserto M3x4 Voron', 'Inserto M3x4 Voron', [pose(vor)], CO[vor]); pontos('Esticador X - Parafuso M3x16 embeber', 'Parafuso M3x16 embeber DIN 7991', [pose(emb)], CO[emb])
    o = D.objects['X - Parafuso M3x35']; alvo(o, B('Parafuso M3x35')); o.data.name = o.name
    alvo(D.objects['X - Bossard 3x12 (aperto do rolamento)'], B('Parafuso Bossard 3x12')); alvo(D.objects['Carro Bear - Porca quadrada M3'], B('Porca quadrada M3'))
    from mathutils import Euler
    AN = .5; L = []      # a anilha estava na malha do parafuso; agora é da biblioteca e o parafuso sobe a espessura dela
    for v, a in zip(o.data.vertices, o.data.attributes['rot'].data):
        d = Euler(a.vector).to_matrix() @ Vector((0, 0, 1)); L.append((v.co[:], a.vector[:]))
        if SOBE35: v.co += d * AN
    pontos('X - Anilha M3 do esticador', 'Anilha M3', L, CO[o.name]); an = D.objects['X - Anilha M3 do esticador']; an.hide_viewport = an.hide_render = True
    sai |= {bai, cim, vor, emb, 'Parafuso M3x35', 'Porca quadrada M3'}
    for n in sai: D.objects.remove(D.objects[n])
    for e, n in nomes: e.name = n; assert e.name == n, n
    m = D.collections['Moldes e referências']; assert not [x.name for x in m.objects], [x.name for x in m.objects]; D.collections.remove(m)
    def r(l):
        for n, a, b in R:
            if l.collection.name == n and l.collection != sc.collection: l.hide_viewport, l.collection.hide_viewport = a, b
        for x in l.children: r(x)
    r(bpy.context.view_layer.layer_collection)
    for x in list(D.objects):
        if not x.library and not x.users_collection: D.objects.remove(x)
    t = D.texts['Anexo']; t.cursor_set(len(t.lines) - 1, character=len(t.lines[-1].body))
    t.write('\n\nUm ficheiro por peça (2026-12-31)\nEste ficheiro é a submontagem: só tem instâncias das peças e as ferragens da biblioteca. As peças estão em pecas/eixo_x, pecas/extrusor e pecas/comuns. Para mudar uma peça, abrir o ficheiro dela.\nA escolha da porca e do rolamento está em pecas/eixo_x/config_porca_e_rolamento.blend e vale para as porcas T8, os rolamentos do Z e as pontas anteriores (x_end_motor_anterior e x_end_idler_anterior, escondidas). As pontas desenhadas de raiz só têm a porca da Ender 3 e o rolamento comprido.\nOs M3x35 do esticador não levam anilha: não cabe no furo da cabeça (5,8 mm).\nAs duas metades de cada traseira da Bear são peças separadas.\n'); t.use_fake_user = True
    sobra = [o.name for o in D.objects if not o.library and o.type != 'EMPTY' and not any(k in o.name for k in ('Parafuso', 'Porca', 'Anilha', 'Bossard', 'Inserto'))]; assert not sobra, sobra
    grava('eixo_x_extrusor.blend')
SOBE35 = False   # a anilha de 7 mm não cabe no furo de 5,8 mm da cabeça: fica escondida e o parafuso assenta direto no plástico
if not os.path.exists(ORI + '.antigo'): os.rename(ORI, ORI + '.antigo')
if __name__ == '__main__':
    ordem = sorted(PECAS, key=lambda f: 0 if 'config' in f or 'moldes' in f else 1)
    for f in ordem: faz(f, *PECAS[f]); print('feito', f, flush=True)
    principal(); print('submontagem feita')
