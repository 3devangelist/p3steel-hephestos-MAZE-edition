"""Separa fins_de_curso.blend: um ficheiro por peça em pecas/fins_de_curso/, e o ficheiro antigo passa a submontagem só com instâncias (Ricardo, 2026-12-31).
Uso: python separar_fins_de_curso.py <pasta blender>. Precisa de pecas/comuns/placa_fim_de_curso_reprap.blend. Corre uma vez, sobre a versão com o suporte do Y de aplicar_chanfro_filetes_y.py."""
import bpy, sys, os
P = os.path.abspath(sys.argv[-1]).rstrip('/') + '/'; D = bpy.data; F = 'fins_de_curso.blend'; G = 'pecas/fins_de_curso/'
PLACA = ('pecas/comuns/placa_fim_de_curso_reprap.blend', os.environ.get('PLACA', 'Placa de fim de curso RepRap'))
X, Y, X2, Y2 = 'FIM DE CURSO X', 'FIM DE CURSO Y', 'Fim de curso X - proposta 2 (opção)', 'Fim de curso Y - proposta 2 (opção)'
OP = 'Opção antiga, substituída pela proposta 3. Fica guardada e escondida na submontagem.'
# ficheiro: (coleção da peça, tipo, objetos, coleção da submontagem, nota)
PECAS = {
 'clipe_fim_de_curso_x': ('Clipe do fim de curso X', 'Imprimir', ['Clipe do fim de curso X'], X, 'Entra pela frente, entre os dois varões do X, e encosta ao x_end_motor. Segura a placa vermelha com um Bossard 3x8 por trás. Para a placa não rodar, a aresta dela encosta à face do x_end_motor.'),
 'suporte_fim_de_curso_y': ('Suporte do fim de curso Y (lado direito)', 'Imprimir', ['Suporte do fim de curso Y (lado direito)'], Y, None),
 'cabo_fim_de_curso_y': ('Cabo do fim de curso Y (lado direito)', 'Ignorar', ['Cabo do fim de curso Y (lado direito)'], Y, 'Só para ver o caminho: passa por baixo do motor para o lado esquerdo.'),
 'suporte_fim_de_curso_x_proposta_2': ('Suporte do fim de curso X', 'Imprimir', ['Suporte do fim de curso X'], X2, OP),
 'calha_cabo_fim_de_curso_x_proposta_2': ('Calha do cabo do fim de curso X', 'Imprimir', ['Calha do cabo do fim de curso X'], X2, OP),
 'cabo_fim_de_curso_x_proposta_2': ('Cabo do fim de curso X', 'Ignorar', ['Cabo do fim de curso X'], X2, OP),
 'cabo_motor_x_proposta_2': ('Cabo do motor X (sítio provável)', 'Ignorar', ['Cabo do motor X (sítio provável)'], X2, OP),
 'fitas_fim_de_curso_x_proposta_2': ('Fitas do fim de curso X', 'Ignorar', ['Fita X 44', 'Fita X 51', 'Fita dos dois cabos'], X2, OP),
 'suporte_fim_de_curso_y_proposta_2': ('Suporte do fim de curso Y', 'Imprimir', ['Suporte do fim de curso Y'], Y2, OP),
 'cabo_fim_de_curso_y_proposta_2': ('Cabo do fim de curso Y', 'Ignorar', ['Cabo do fim de curso Y'], Y2, OP),
 'fitas_fim_de_curso_y_proposta_2': ('Fitas do fim de curso Y', 'Ignorar', ['Fita Y 6', 'Fita Y 34'], Y2, OP)}
PLACAS = {'Fim de curso X - placa': ('Placa de fim de curso RepRap | X', X), 'Fim de curso Y - placa': ('Placa de fim de curso RepRap | Y', Y)}
def abre(): bpy.ops.wm.open_mainfile(filepath=P + F)
def grava(f):
    D.texts['Anexo'].use_fake_user = True
    for _ in range(4): D.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    for l in list(D.libraries):
        if not l.users_id: D.libraries.remove(l)
    os.makedirs(os.path.dirname(P + f), exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=P + f, compress=True, relative_remap=True)
def texto(s): t = D.texts['Anexo']; t.clear(); t.write(s.rstrip() + '\n')
def limpa(fica=()):
    for o in list(D.objects):
        if not o.library and o not in fica: D.objects.remove(o)
abre(); anexo = D.texts['Anexo'].as_string()
if D.objects.get('Clipe do fim de curso X') is None or D.objects['Clipe do fim de curso X'].type == 'EMPTY': sys.exit('Já está separado.')
iy = anexo.index('FIM DE CURSO Y, PROPOSTA 3'); par = {}
for f, (nome, tipo, objs, onde, nota) in PECAS.items():
    abre(); os_ = [D.objects[n] for n in objs]; limpa(os_)
    for c in list(D.collections):
        if not c.library: D.collections.remove(c)
    c = D.collections.new(nome); bpy.context.scene.collection.children.link(c); c['peca_tipo'] = tipo
    for o in os_: c.objects.link(o); o.hide_viewport = o.hide_render = False
    texto(nome + '\n\n' + (nota or anexo[iy:]) + '\n\nEm coordenadas da máquina. Monta-se em fins_de_curso.blend.'); grava(G + f + '.blend')
abre(); mundo = {n: D.objects[n].matrix_basis.copy() for n in PLACAS}; par = {}
for c in (X, Y, X2, Y2):
    for o in D.collections[c].objects:
        if 'parafuso' in o.name: par.setdefault((c, '3x12' if '3x12' in o.name else '3x8'), []).append((o.matrix_basis.to_translation(), tuple(o.matrix_basis.to_euler())))
def liga(f, tipo, nomes, link=True):
    with D.libraries.load(P + f, link=link, relative=link) as (a, b): setattr(b, tipo, nomes)
    r = getattr(b, tipo); assert None not in r, (f, nomes); return r
limpa()
def poe(nome, col, onde, m=None):
    e = D.objects.new(nome, None); e.instance_type = 'COLLECTION'; e.instance_collection = col; e.empty_display_size = 5; D.collections[onde].objects.link(e)
    if m: e.matrix_world = m
    e.hide_viewport = e.hide_render = onde in (X2, Y2)
for f, (nome, tipo, objs, onde, nota) in PECAS.items(): poe(nome, liga(G + f + '.blend', 'collections', [nome])[0], onde)
pl = liga(PLACA[0], 'collections', [PLACA[1]])[0]
for a, (n, onde) in PLACAS.items(): poe(n, pl, onde, mundo[a])
g = liga('estrutura.blend', 'node_groups', ['Distribuir fixação'], False)[0]; ferr = dict(zip(('3x8', '3x12'), liga('biblioteca.blend', 'objects', ['Parafuso Bossard 3x8', 'Parafuso Bossard 3x12'])))
for (c, t), pts in par.items():
    n = {X: 'Fim de curso X', Y: 'Fim de curso Y', X2: 'Fim de curso X, proposta 2', Y2: 'Fim de curso Y, proposta 2'}[c] + ' - Bossard ' + t
    me = D.meshes.new(n); me.from_pydata([tuple(p) for p, r in pts], [], []); a = me.attributes.new('rot', 'FLOAT_VECTOR', 'POINT')
    for i, (p, r) in enumerate(pts): a.data[i].vector = r
    o = D.objects.new(n, me); D.collections[c].objects.link(o); m = o.modifiers.new('Distribuir fixação', 'NODES'); m.node_group = g
    i = next(s.identifier for s in g.interface.items_tree if s.item_type == 'SOCKET' and s.name == 'Peça da biblioteca'); getattr(m.properties.inputs, i).value = ferr[t]
    o.hide_viewport = o.hide_render = c in (X2, Y2)
texto(anexo.rstrip() + '\n\n\nSEPARAÇÃO POR PEÇAS (31 de dezembro)\n  Este ficheiro é só a submontagem. Cada peça está em pecas/fins_de_curso/, e a placa vermelha, que se repete, em pecas/comuns/.\n  Para mudar uma peça, abrir o ficheiro dela. Os parafusos Bossard vêm da biblioteca, um ponto por parafuso.\n')
grava(F)
