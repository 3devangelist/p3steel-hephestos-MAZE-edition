"""Clipe do fim de curso X sem o dente (Ricardo, 2026-12-31): a aresta de trás da placa encosta à face do x_end_motor, em toda a altura da placa, e é isso que a impede de rodar.
A placa e o parafuso andam 0,95 mm para -X e o clipe encurta o mesmo. Uso: python aplicar_clipe_x_sem_dente.py <fins_de_curso.blend> [saida.blend] (antes de separar_fins_de_curso.py). Corre uma vez."""
import bpy, sys, os
def aplicar():
    D = bpy.data; o = D.objects['Clipe do fim de curso X']; t = o.modifiers['Clipe do fim de curso X'].node_group.nodes; L = o.modifiers['Clipe do fim de curso X'].node_group.links; DX = .95
    if not any(n.label == 'Encosto da placa' for n in t): return print('Já está sem dente.')
    novo = {-136.8: -136.8 - DX, -135.8: -135.8 - DX, 16.95: 16.95 - DX, 18.95: 18.95 - DX, -145.275: -145.275 - DX / 2, -139.3: -139.3 - DX}; k = 0
    for n in t:
        for i in n.inputs:
            v = getattr(i, 'default_value', None)
            if not i.is_linked and isinstance(v, float):
                for a, b in novo.items():
                    if abs(v - a) < 1e-3: i.default_value = b; k += 1; break
    # o braço acaba na face onde a placa assenta; o corte do encosto (e o dente que sobrava dele) sai
    br = next(n for n in t if n.label == 'Braço entre as correias')
    for n in t:
        for i in n.inputs:
            if not i.is_linked and isinstance(getattr(i, 'default_value', None), float) and abs(i.default_value + 9.6) < 1e-3: i.default_value = -10.8; k += 1
    b = t['Mesh Boolean.004']; L.new(b.inputs['Mesh 1'].links[0].from_socket, t['Mesh Boolean.005'].inputs['Mesh 1']); fora = []
    def sobe(n):
        if n in fora or n.bl_idname == 'NodeGroupInput' or any(l.to_node not in fora for s in n.outputs for l in s.links): return
        fora.append(n); [sobe(l.from_node) for i in n.inputs for l in i.links]
    ax = b.inputs['Mesh 2'].links[0].from_node
    fora.append(b); sobe(ax)
    for _ in range(8):
        for n in list(fora): [sobe(l.from_node) for i in n.inputs for l in i.links if l.from_node != t.get('Mesh Boolean.003')]
    for n in fora: t.remove(n)
    next(n for n in t if n.label == 'Furo da rosca').inputs['Vertices'].default_value = 64
    m = o.modifiers['Filetes Bossard']; p = getattr(m.properties.inputs, next(i.identifier for i in m.node_group.interface.items_tree if i.name == 'Furo 1')); v = list(p.value); print('furo', v); v[0] -= DX; p.value = v
    for n in ('Fim de curso X - placa', 'Fim de curso X - parafuso 3x8 1'): D.objects[n].location.x -= DX
    x = D.texts['Anexo'].as_string().replace(' Um Bossard 3x8 por trás e um batente na aresta.', ' Um Bossard 3x8 por trás.').rstrip()
    x += '\n\n\nCLIPE DO X SEM DENTE (Ricardo, 31 de dezembro)\n  Saiu o dente fino que segurava a aresta da placa. A placa encosta à face do x_end_motor em toda a altura e por isso não roda.\n  Ao montar: clipe encostado ao x_end_motor, empurrar a placa contra essa face e só então apertar o Bossard 3x8.\n  A placa andou 0,95 mm para o lado do motor; o disparo do X anda o mesmo.\n'
    D.texts['Anexo'].clear(); D.texts['Anexo'].write(x); print('valores', k, 'nós fora', len(fora))
if __name__ == '__main__':
    a = [x for x in sys.argv if x.endswith('.blend')]; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0])); aplicar(); bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[-1]), compress=True, relative_remap=False)
