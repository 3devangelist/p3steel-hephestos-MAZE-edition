"""Tira os suportes das fontes de estrutura.blend para ficheiros próprios (Ricardo, 2026-12-31) e liga-os na montagem. Corrido uma vez, depois de suportes_e_fusos.py.
Uso: python separar_suportes.py <pasta blender>"""
import bpy, sys
P = sys.argv[-1].rstrip('/') + '/'; D = bpy.data; VA = 'Versões anteriores (não apagar)'
A, L, M = 'Suporte da fonte Anet A8', 'Suporte da fonte LRS-350-24', 'Suporte da fonte LRS-350-24 (moldura)'
NOVOS = {'suporte_fonte_anet.blend': (A,), 'suporte_fonte_lrs350.blend': (L, M)}
T_COM = """Três fusos nos rasgos da lateral direita, em (Y 60,5, Z 95), (Y 21,5, Z 155,1) e (Y 21,5, Z 215,1). O do canto de baixo (Y 20,5, Z 95) saiu, porque chocava com o extrusor (Ricardo, 31 de dezembro); volta a ligar-se em "Apoio do canto de baixo", no modificador.
O fuso é um só, "Fuso do rasgo" em biblioteca.blend: aba de 0,8 mm sem chanfro, repetido por instância. Parafusos Bossard ecosyn plast BN 2043 3x10 de embeber, a roscar direto no suporte: furo de 2 mm com filete de 1 mm.
As versões anteriores estão na coleção "%s".
""" % VA
TX = {'suporte_fonte_anet.blend': 'Suporte da fonte Anet A8.\n\n' + T_COM + """
A moldura calcula-se a partir dos quatro furos da fonte, no modificador "Suporte Anet - Moldura pelos furos": os cantos são sempre concêntricos com os furos. A parede de dentro anda 5 mm para fora ("Tirar por dentro"); ficam dentes à volta das roscas e arcos à volta dos quatro furos. Entre-eixos de 86 x 126 mm, lido de um STL: confirmar na fonte real.
""", 'suporte_fonte_lrs350.blend': 'Suporte da fonte Mean Well LRS-350-24, em duas versões: chapa e moldura. Falta escolher.\n\n' + T_COM}
def abre(f): bpy.ops.wm.open_mainfile(filepath=P + f)
def grava(f):
    for _ in range(4): D.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    for l in list(D.libraries):
        if not l.users_id: D.libraries.remove(l)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=P + f, compress=True)
def tira(cols, fica=()):
    """apaga coleções e o que só existe nelas, exceto os objetos em fica"""
    for n in cols:
        c = D.collections.get(n)
        if not c: continue
        for o in list(c.objects):
            if o in fica: continue
            c.objects.unlink(o)
            if not o.users_collection: D.objects.remove(o)
        if not c.objects: D.collections.remove(c)
def texto(s): t = D.texts['Anexo']; t.clear(); t.write(s); t.use_fake_user = True
for f, cs in NOVOS.items():
    abre('estrutura.blend'); va = D.collections[VA]; anet = f.endswith('anet.blend')
    fica = [o for o in va.objects if o.name.startswith('Suporte da fonte - Parafuso') or (o.name == 'frame_fonte_fusos') == anet]
    tira([VA], fica); tira([n for n in (A, L, M) if n not in cs]); tira(['Chapas', 'Fixação M3 - Estrutura'])
    if 'ESTRUTURA' in D.collections: D.collections.remove(D.collections['ESTRUTURA'])
    texto(TX[f]); grava(f)
abre('estrutura.blend'); tira([VA, A, L, M]); s = D.texts['Anexo'].as_string()
s = s.split('Suportes das fontes (Anet e LRS-350, versões A e B)')[0].replace('Estrutura: chapas P3Steel V2.0 (irobri), suporte da fonte e parafusos.', 'Estrutura: chapas P3Steel V2.0 (irobri) e parafusos. Os suportes das fontes estão em suporte_fonte_anet.blend e suporte_fonte_lrs350.blend.').rstrip() + '\n'
texto(s); grava('estrutura.blend')
abre('P3Steel_montagem.blend')
for f, cs in NOVOS.items():
    with D.libraries.load(P + f, link=True, relative=True) as (a, b): b.collections = list(cs)
    for n, c in zip(cs, b.collections):
        for o in bpy.context.scene.objects:
            if o.instance_collection and o.instance_collection.name == n: o.instance_collection = c
grava('P3Steel_montagem.blend')
