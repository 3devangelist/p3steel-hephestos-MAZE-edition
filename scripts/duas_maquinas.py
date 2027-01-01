"""P3Steel_montagem.blend aberta: duas máquinas lado a lado, em vez de opções escondidas. Corre por MCP na janela de Ricardo, à vista.
Não abre, não grava e não recarrega nada. Pode correr duas vezes: se a máquina preta já existir, não faz nada.
Máquina 1, dourada: MKS Gen V1.4 com caixa, fonte LRS-350-24, polias de 20 dentes. É a que já lá estava: nomes e posições iguais.
Máquina 2, preta: SKR E3-DIP V1.1, fonte da Anet com suporte e tampa de 230 V, polias de 16 dentes. Mesmas peças, em instâncias, presas ao vazio MÁQUINA 2 - PRETA."""
import bpy, os
from mathutils import Vector
DX = 560; SUF = ' (preta)'; OURO = (1., .62, .17, 1)
D = bpy.data; O = D.objects; C = D.collections
def metalic():
    """O METALIC lê a cor no objeto da montagem. A biblioteca.blend do disco já o traz; aqui muda-se na memória, para se ver sem recarregar."""
    m = next(x for x in D.materials if x.name == 'METALIC' and x.library and x.library.filepath.replace('\\', '/').endswith('biblioteca.blend')); t = m.node_tree; N = t.nodes; L = t.links.new
    if any(n.type == 'ATTRIBUTE' and n.attribute_name == 'cor_metalic' for n in N): return
    p = N['Principled BSDF']; b = p.inputs['Base Color']
    a = N.new('ShaderNodeAttribute'); a.attribute_type = 'INSTANCER'; a.attribute_name = 'cor_metalic'
    g = N.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .001
    x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; me = N.new('ShaderNodeMath'); me.operation = 'MULTIPLY'; me.inputs[1].default_value = .85
    A = [s for s in x.inputs if s.type == 'RGBA']; A[0].default_value = b.default_value[:]
    L(a.outputs['Fac' if 'Fac' in a.outputs else 'Factor'], g.inputs[0]); L(g.outputs[0], x.inputs[0]); L(a.outputs['Color'], A[1]); L(next(s for s in x.outputs if s.type == 'RGBA'), b)
    L(g.outputs[0], me.inputs[0]); L(me.outputs[0], p.inputs['Metallic']); m.update_tag()
def verifica():
    """Tudo o que é preciso tem de existir antes de se mexer em alguma coisa."""
    assert os.path.basename(D.filepath) == 'P3Steel_montagem.blend', D.filepath
    falta = [n for n in ('MONTAGEM', 'PLACAS', 'FONTES', 'DOCA DA SONDA (proposta)', 'CENA (câmara)', 'Placa SKR E3-DIP', 'Placa RAMPS 1.4', 'Fonte Anet A8 12 V + suporte', 'Fonte LRS-350-24 + suporte', 'Fontes 24 V de 60 W (para comparar)', 'Suporte LRS-350 - A, chapa', 'Suporte LRS-350 - B, moldura') if n not in C]
    falta += [n for n in ('ESTRUTURA', 'EXTRUSOR', 'EIXO X', 'EIXO Y - MESA (anda no Y)', 'ECRÃ E CAIXA', 'SKR E3-DIP V1.1', 'CORREIA X', 'CORREIA Y', 'CORREIA X (acompanha o carro)', 'CORREIA Y (acompanha a mesa)') if n not in O]
    for f, tipo, ns in LIGAR:
        c = bpy.path.abspath(f)
        if not os.path.isfile(c): falta.append(c); continue
        with D.libraries.load(c, link=True, relative=True) as (de, para): falta += [f + ': ' + n for n in ns if n not in getattr(de, tipo)]
    assert not falta, falta
LIGAR = [('//correias.blend', 'collections', ['CORREIA X - 16 dentes', 'CORREIA Y - 16 dentes']), ('//correias.blend', 'objects', ['Correia X GT2 6 mm (16 dentes)', 'Correia Y GT2 6 mm (16 dentes)']),
         ('//eletronica/skr_e3_dip_v1.1.blend', 'collections', ['SKR E3-DIP V1.1']), ('//ecra_e_caixa.blend', 'objects', ['Barra lateral 204 mm (por identificar) | direita', 'Barra lateral 204 mm (por identificar) | esquerda'])]
def liga(k):
    f, tipo, ns = LIGAR[k]
    with D.libraries.load(bpy.path.abspath(f), link=True, relative=True) as (de, para): setattr(para, tipo, list(ns))
    return list(getattr(para, tipo))
def faz():
    s = D.scenes['Scene']
    mont = C['MONTAGEM']; m1 = C.new('MÁQUINA 1 - DOURADA (MKS, fonte LRS-350)'); m2 = C.new('MÁQUINA 2 - PRETA (SKR, peças da Anet)'); opc = C.new('OPÇÕES GUARDADAS (escondidas)')
    skr, anet = C['Placa SKR E3-DIP'], C['Fonte Anet A8 12 V + suporte']
    fora = [C['Placa RAMPS 1.4'], C['Fontes 24 V de 60 W (para comparar)']]
    # máquina 1: tudo o que estava na montagem, menos o que é da outra
    for o in list(mont.objects): mont.objects.unlink(o); m1.objects.link(o)
    for c in list(mont.children): mont.children.unlink(c); m1.children.link(c)
    doca = C['DOCA DA SONDA (proposta)']; s.collection.children.unlink(doca); m1.children.link(doca)
    for c in (m1, m2, opc): mont.children.link(c)
    for pai, c in ((C['PLACAS'], skr), (C['FONTES'], anet)): pai.children.unlink(c); m2.children.link(c)
    for pai, c in ((C['PLACAS'], fora[0]), (C['FONTES'], fora[1])): pai.children.unlink(c); opc.children.link(c)
    # máquina 2
    raiz = O.new('MÁQUINA 2 - PRETA', None); raiz.empty_display_size = 60; raiz.location.x = DX; m2.objects.link(raiz)
    def instala(o, n, d, c):                       # o de origem, destino na coleção c
        x = o.copy(); x.name = n; c.objects.link(x); d[o] = x; return x
    NAO = {'ECRÃ E CAIXA', 'MKS Gen V1.4', 'Caixa MKS - Base', 'Caixa MKS - Tampa', 'MOSFET da cama'}
    par = {}; novas = {}
    def percorre(c, destino):
        for o in c.objects:
            if o.name not in NAO: instala(o, o.name + SUF, par, destino)
        for k in c.children:
            if k.name in ('PLACAS', 'FONTES'): continue
            n = C.new(k.name.replace(' (grupo)', '').replace(' (proposta)', '') + SUF); destino.children.link(n); percorre(k, n)
    percorre(m1, m2)
    for o in list(skr.objects) + list(anet.objects): par.setdefault(o, o)
    for o, x in par.items():
        if o.parent in par: x.parent = par[o.parent]; x.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        elif not o.parent or o is x: x.parent = raiz; x.matrix_parent_inverse.identity()
        if x is not o and o.animation_data and o.animation_data.action:       # animação própria, com o mesmo movimento
            a = o.animation_data.action.copy(); a.name = o.animation_data.action.name + SUF; x.animation_data.action = a; x.animation_data.action_slot = a.slots[0]
        for m in x.modifiers if x is not o else []:                             # as correias seguem o carro e a mesa da sua máquina
            for i in m.node_group.interface.items_tree:
                if i.item_type == 'SOCKET' and i.in_out == 'INPUT' and i.socket_type == 'NodeSocketObject':
                    e = getattr(m.properties.inputs, i.identifier)
                    if e.value in par: e.value = par[e.value]
    # polias de 16 dentes da Anet e a SKR igual à da foto
    c16, o16, cskr, barras = liga(0), liga(1), liga(2), liga(3); dentes = 16
    for e, n, c, f in (('X', 'CORREIA X (acompanha o carro)', c16[0], o16[0]), ('Y', 'CORREIA Y (acompanha a mesa)', c16[1], o16[1])):
        O['CORREIA ' + e + SUF].instance_collection = c; O[n + SUF].data = f.data; O[n + SUF].modifiers[0].node_group = f.modifiers[0].node_group
    O['SKR E3-DIP V1.1'].instance_collection = cskr[0]
    # barras laterais (os três ecrãs ficam onde estão, na máquina 1, até Ricardo escolher)
    for b in barras:
        x = O.new(b.name.split('|')[1].strip().join(('Barra lateral ', SUF)), None); x.instance_type = 'COLLECTION'; x.instance_collection = b.instance_collection; x.matrix_basis = b.matrix_basis.copy(); x.parent = raiz; m2.objects.link(x)
    # cor: a propriedade fica no objeto e muda-se em Object Properties > Custom Properties
    for n in ('ESTRUTURA', 'EIXO Y - MESA (anda no Y)', 'ECRÃ E CAIXA'):
        O[n]['cor_metalic'] = OURO; O[n].update_tag(); O[n].id_properties_ui('cor_metalic').update(subtype='COLOR', min=0., max=1., soft_min=0., soft_max=1., description='Cor das chapas METALIC desta máquina')
        if n + SUF in O and 'cor_metalic' in O[n + SUF]: del O[n + SUF]['cor_metalic']
    # visibilidade: cada peça à vista na sua máquina, no ecrã e no render
    def lc(x, c):
        if x.collection == c: return x
        return next((r for r in (lc(k, c) for k in x.children) if r), None)
    vl = s.view_layers[0].layer_collection
    def mostra(c, v=True):
        c.hide_viewport = c.hide_render = not v; l = lc(vl, c); l.exclude = False; l.hide_viewport = False
        for o in c.objects: o.hide_viewport = o.hide_render = False
    for c in (skr, anet, C['Fonte LRS-350-24 + suporte'], C['Suporte LRS-350 - B, moldura']): mostra(c)
    mostra(C['Suporte LRS-350 - A, chapa'], False)           # duas versões no mesmo sítio: fica à vista a moldura
    opc.hide_viewport = opc.hide_render = True
    # câmara para as duas
    if 'Câmara - duas máquinas' not in O:
        k = D.cameras.new('Câmara - duas máquinas'); k.lens = 50; k.clip_start, k.clip_end = 100, 1000000
        o = O.new('Câmara - duas máquinas', k); o.location = (DX/2 + 420, -1900, 820); o.rotation_euler = (Vector((DX/2, -20, 165)) - o.location).to_track_quat('-Z', 'Y').to_euler(); C['CENA (câmara)'].objects.link(o)
    t = D.texts['Anexo']; t.use_fake_user = True
    t.write(f"""
DUAS MÁQUINAS LADO A LADO (pedido de Ricardo, 2027-01-01): a dourada tem a MKS Gen V1.4 e a fonte LRS-350-24; a preta tem a SKR E3-DIP V1.1, a fonte da Anet com suporte e tampa de 230 V, e polias de {dentes} dentes.
   As peças iguais são instâncias dos mesmos ficheiros: altera-se uma vez e muda nas duas. Os objetos da preta acabam em "(preta)" e estão presos a "MÁQUINA 2 - PRETA": mover esse vazio move a máquina toda.
   A cor das chapas é a propriedade "cor_metalic" de ESTRUTURA, EIXO Y - MESA e ECRÃ E CAIXA. Sem ela, o METALIC fica preto.
   Cada máquina tem os seus eixos e a sua animação do home. A RAMPS e as fontes de 60 W estão em "OPÇÕES GUARDADAS".
""")
    s.view_layers[0].update()
    return len(par)
if 'MÁQUINA 2 - PRETA' in O: result = {'feito': False, 'motivo': 'já tem as duas máquinas'}
else:
    verifica(); metalic(); n = faz(); s = D.scenes['Scene']
    result = {'feito': True, 'pecas_na_preta': n, 'objetos': len(s.objects), 'preta': [round(v, 1) for v in O['MÁQUINA 2 - PRETA'].matrix_world.translation], 'skr': O['SKR E3-DIP V1.1'].instance_collection.library.filepath}
print(result)
