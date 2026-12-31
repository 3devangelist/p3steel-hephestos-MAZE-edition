"""Suporte do fim de curso Y: tira o filete da aresta da face grande e deixa-a viva (Ricardo, 2026-12-31). A curva dos cantos no contorno e os filetes Bossard ficam.
Uso: python tirar_filete_aresta_y.py <pecas/fins_de_curso/suporte_fim_de_curso_y.blend> [saida.blend]"""
import bpy, sys, os
a = [os.path.abspath(x) for x in sys.argv if x.endswith('.blend')]; bpy.ops.wm.open_mainfile(filepath=a[0])
o = bpy.data.objects['Suporte do fim de curso Y (lado direito)']; g = o.modifiers[0].node_group; b = next((n for n in g.nodes if n.bl_idname == 'GeometryNodeMeshBevel'), None)
if not b: sys.exit('O filete já saiu.')
src = b.inputs[0].links[0].from_socket
for l in list(b.outputs[0].links): g.links.new(src, l.to_socket)
g.nodes.remove(b)
while True:                                                      # nós que só serviam o filete
    f = [n for n in g.nodes if n.bl_idname not in ('NodeGroupInput', 'NodeGroupOutput', 'NodeFrame') and not any(s.is_linked for s in n.outputs)]
    if not f: break
    for n in f: g.nodes.remove(n)
i = next(i for i in g.interface.items_tree if i.name == 'Filete da aresta de baixo (mm)'); g.interface.remove(i)
t = bpy.data.texts['Anexo']; x = t.as_string().replace(' Filetes de 3 mm nos cantos do contorno e na aresta de baixo do bloco.', ' Filetes de 3 mm nos cantos do contorno; a aresta da face grande fica viva (o filete saiu às 11:49).').replace('"Filete dos cantos (mm)", "Filete da aresta de baixo (mm)" e', '"Filete dos cantos (mm)" e'); t.clear(); t.write(x)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=a[-1], compress=True, relative_remap=False)
print('ok', [i.name for i in g.interface.items_tree], 'viva' in x)
