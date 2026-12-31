"""Separa estrutura.blend, suporte_fonte_*.blend e tampa_230v.blend em peças (pecas/<grupo>/<peca>.blend). Os ficheiros de origem ficam como submontagens, só com instâncias. Corrido uma vez.
Uso: python separar_pecas.py <pasta blender>"""
import bpy, sys, os
from mathutils import Matrix, Vector
P = sys.argv[-1].rstrip('/') + '/'; D = bpy.data; VA = 'Versões anteriores (não apagar)'
FA = {'biblioteca.blend'}
# ficheiro: [(ficheiro da peça, nome da peça, tipo, objeto que a define, [objetos repetidos dela], [o que vai escondido com ela], repetida?)]
E = 'estrutura.blend'; A = 'suporte_fonte_anet.blend'; L = 'suporte_fonte_lrs350.blend'; T = 'tampa_230v.blend'
SO, SD = 'Fusos', 'Bossard'
PECAS = {
 E: [('estrutura/chapa_principal', 'Chapa principal', 'Chapa', 'PRINCIPAL_curve_.002', [], [], 0),
     ('estrutura/chapa_lateral', 'Chapa lateral', 'Chapa', 'PRINCIPAL_ARC.002', [], [], 1),
     ('estrutura/chapa_frente_tras', 'Chapa da frente e de trás', 'Chapa', 'frente_', ['PRINCIPAL_curve_.001'], [], 1),
     ('estrutura/chapa_motor_y', 'Chapa do motor Y', 'Chapa', 'PRINCIPAL_curve_.006', ['PRINCIPAL_curve_.007'], [], 1),
     ('estrutura/chapa_motor_z', 'Chapa do motor Z', 'Chapa', 'PRINCIPAL_curve_.011', [], [], 1),
     ('estrutura/chapa_topo_z', 'Chapa do topo do Z', 'Chapa', 'PRINCIPAL_curve_.014', [], [], 1),
     ('estrutura/esquadro_motor_z', 'Esquadro do motor Z', 'Chapa', 'PRINCIPAL_curve_.017', [], [], 1),
     ('estrutura/esquadro_diagonal', 'Esquadro diagonal', 'Chapa', 'P3Steel - Esquadro diagonal direito', ['P3Steel - Esquadro diagonal esquerdo'], [], 1)],
 A: [('fontes/suporte_fonte_anet', 'Suporte da fonte Anet A8 (peça)', 'Imprimir', 'P3STEEL-Frame_Fonte', [], ['frame_fonte_fusos', 'Suporte da fonte - Parafuso para plástico 3x12'], 0)],
 L: [('fontes/suporte_fonte_lrs350_chapa', 'Suporte da fonte LRS-350 em chapa', 'Imprimir', 'Suporte da fonte LRS-350', [], ['Suporte da fonte - Parafuso para plástico 3x12', 'Calço do rasgo - Suporte LRS-350', 'Suporte LRS-350 - Calços repetidos', 'Fuso do rasgo - Suporte LRS-350', 'Suporte LRS-350 - Fusos repetidos', 'Suporte LRS-350 - Anilha M3', 'Suporte LRS-350 - Inserto M3 Voron', 'Suporte LRS-350 - Parafuso M3x12 (antes)'], 0),
     ('fontes/suporte_fonte_lrs350_moldura', 'Suporte da fonte LRS-350 em moldura', 'Imprimir', 'Suporte da fonte LRS-350 (moldura)', [], [], 0)],
 T: [('fontes/tampa_230v_anet', 'Tampa 230 V da fonte Anet A8', 'Imprimir', 'Tampa 230 V - Anet A8 (peça)', [], ['Corte - Hexágonos Anet A8'] + ['Anet A8 - ' + x for x in ('Fuso do rasgo 1', 'Fuso do rasgo 2', 'Parafuso para plástico 3x12 1', 'Parafuso para plástico 3x12 2')], 0),
     ('fontes/tampa_230v_lrs350', 'Tampa 230 V da fonte LRS-350', 'Imprimir', 'Tampa 230 V - LRS-350 (peça)', [], ['Corte - Hexágonos LRS-350'] + ['LRS-350 - ' + x for x in ('Fuso do rasgo 1', 'Fuso do rasgo 2', 'Parafuso para plástico 3x12 1', 'Parafuso para plástico 3x12 2')], 0),
     ('fontes/passa_fios_230v', 'Passa-fios da tampa 230 V', 'Imprimir', 'Anet A8 - Passa-fios', ['LRS-350 - Passa-fios'], [], 0)]}
def abre(f): bpy.ops.wm.open_mainfile(filepath=P + f)
def limpa():
    for g in D.node_groups: g.use_fake_user = g.use_fake_user and g.users > 1
    for _ in range(4): D.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    for l in list(D.libraries):
        if not l.users_id: D.libraries.remove(l)
def grava(f): os.makedirs(os.path.dirname(P + f), exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=P + f, compress=True, relative_remap=True)
def visivel():
    for c in D.collections:
        if not c.library: c.hide_viewport = False
    def r(l): l.exclude = False; l.hide_viewport = False; [r(x) for x in l.children]
    r(bpy.context.view_layer.layer_collection)
    for o in bpy.context.view_layer.objects: o.hide_set(False); o.hide_viewport = False
    bpy.context.view_layer.update()
def sitios(o):
    """matrizes de cada cópia no mundo: as do espelho em nós, ou a do próprio objeto"""
    R = []
    for i in bpy.context.evaluated_depsgraph_get().object_instances:
        if i.is_instance and i.parent and i.parent.original == o and i.object.type == 'MESH' and len(i.object.data.vertices):
            M = i.matrix_world.copy()
            if not any(max(abs(M[a][b] - Q[a][b]) for a in range(4) for b in range(4)) < 1e-4 for Q in R): R.append(M)
    return R or [o.matrix_world.copy()]
def anexo(s): t = D.texts.get('Anexo') or D.texts.new('Anexo'); t.clear(); t.write(s); t.use_fake_user = True
def rigida(o): return Matrix.Diagonal((*[abs(x) for x in o.matrix_world.to_scale()], 1))
for f, lista in PECAS.items():
    S = {}
    # onde está cada cópia, antes de mexer
    abre(f); notas = D.texts['Anexo'].as_string(); cols = {}
    vis = {o.name: not (o.hide_viewport or o.hide_get()) for o in bpy.context.view_layer.objects}
    for arq, nome, tipo, base, reps, junto, rep in lista:
        S[base] = [(n, M) for n in [base] + reps for M in sitios(D.objects[n])]
        for n in [base] + reps: cols[n] = [c.name for c in D.objects[n].users_collection]
    for arq, nome, tipo, base, reps, junto, rep in lista:
        abre(f); o = D.objects[base]; fica = {base, *junto}; esc = rigida(o); era = o.matrix_world.copy()
        for q in list(D.objects):
            if not q.library and q.name not in fica: D.objects.remove(q)
        for c in list(D.collections):
            if not c.library: D.collections.remove(c)
        c = D.collections.new(nome); bpy.context.scene.collection.children.link(c); c['peca_tipo'] = tipo; c.objects.link(o)
        if junto:
            v = D.collections.new('Moldes e versões anteriores'); v['peca_tipo'] = 'Ignorar'; bpy.context.scene.collection.children.link(v); v.hide_viewport = v.hide_render = True
            for n in junto: v.objects.link(D.objects[n])
        for m in [m for m in o.modifiers if m.name.startswith('Instância em espelho')]: o.modifiers.remove(m)
        o.hide_viewport = o.hide_render = False; o.hide_set(False)
        if rep: o.matrix_world = esc
        o.name = o.data.name = nome; o['nome_antigo'] = base
        anexo('%s. Peça de %s%s.\n%s' % (nome, f, ', repetida: está na origem e a submontagem põe-na em cada sítio' if rep else ', em coordenadas da máquina', ('\n' + notas) if tipo == 'Imprimir' else 'Nome antigo do objeto: %s.\n' % base))
        limpa(); grava('pecas/' + arq + '.blend')
    # a submontagem
    abre(f); tira = set(); [tira.update([b, *r, *j]) for _, _, _, b, r, j, _ in lista]
    esc = {b: rigida(D.objects[b]) for _, _, _, b, *_ in lista}; feitas = []
    for arq, nome, tipo, base, reps, junto, rep in lista:
        with D.libraries.load(P + 'pecas/' + arq + '.blend', link=True, relative=True) as (a, b): b.collections = [nome]
        c = b.collections[0]
        for k, (n, M) in enumerate(S[base]):
            e = D.objects.new(nome + (' | %d' % (k + 1) if len(S[base]) > 1 else ''), None); e.instance_type = 'COLLECTION'; e.instance_collection = c; e.empty_display_size = 5
            for q in cols[n]: D.collections[q].objects.link(e)
            e.matrix_world = M @ esc[base].inverted() if rep else Matrix(); feitas.append((e, vis.get(n, True)))
    for n in tira:
        if n in D.objects: D.objects.remove(D.objects[n])
    for n in (VA, 'Cortes (usados pelos modificadores, não apagar)'):
        c = D.collections.get(n)
        if c and not c.objects and not c.children: D.collections.remove(c)
    bpy.context.view_layer.update()
    for e, v in feitas: e.hide_viewport = not v
    if f == T:   # parafusos da fonte: a anilha estava metida na malha do parafuso
        g = D.node_groups['Distribuir fixação']; at = next(i.default_value for n in g.nodes if n.bl_idname == 'GeometryNodeInputNamedAttribute' for i in n.inputs if i.type == 'STRING')
        for n, paraf, anil, esp in (('Anet A8 - Parafuso M3x8 na fonte', 'Parafuso M3x8 abaulado', 'Anilha M3', .5), ('LRS-350 - Parafuso M4x8 na fonte', 'Parafuso M4x8 abaulado', 'Anilha M4', .8)):
            o = D.objects[n]; M = o.matrix_world.copy(); cc = list(o.users_collection); D.objects.remove(o); pre = n.split(' - ')[0]
            for p, alt in ((paraf, esp), (anil, 0.)):
                with D.libraries.load(P + 'biblioteca.blend', link=True, relative=True) as (a, b): b.objects = [p]
                me = D.meshes.new(pre + ' - ' + p + ' na fonte'); me.from_pydata([tuple(M @ Vector((0, 0, alt)))], [], []); me.attributes.new(at, 'FLOAT_VECTOR', 'POINT').data[0].vector = M.to_euler()
                x = D.objects.new(me.name, me); [q.objects.link(x) for q in cc]; m = x.modifiers.new('Distribuir fixação', 'NODES'); m.node_group = g
                getattr(m.properties.inputs, next(s.identifier for s in g.interface.items_tree if s.item_type == 'SOCKET' and s.name == 'Peça da biblioteca')).value = b.objects[0]
    anexo(notas.rstrip() + '\n\nSUBMONTAGEM (31 de dezembro): este ficheiro só junta as peças, que estão em pecas/, e as ferragens, que estão em biblioteca.blend. Para mudar uma peça, abre o ficheiro dela.\n')
    limpa(); grava(f); print('#', f, len(feitas), 'instâncias', [l.filepath for l in D.libraries])
