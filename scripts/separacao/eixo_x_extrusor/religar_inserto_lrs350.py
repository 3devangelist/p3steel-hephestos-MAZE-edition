"""O suporte da LRS-350 em chapa ligava o inserto ao eixo_x_extrusor.blend; passa a usar o da biblioteca.
Uso: python religar_inserto_lrs350.py <pasta blender>"""
import bpy, sys, os
P = os.path.abspath(sys.argv[-1]) + '/'; f = P + 'pecas/fontes/suporte_fonte_lrs350_chapa.blend'
bpy.ops.wm.open_mainfile(filepath=f); D = bpy.data
v = [o for o in D.objects if o.library and 'eixo_x_extrusor' in o.library.filepath]; print('# antes', [o.name for o in v])
with D.libraries.load(P + 'biblioteca.blend', link=True, relative=True) as (a, b): b.objects = ['Inserto M3x4 Voron']
for o in v:
    if o.name.startswith('Inserto M3 Voron'): o.user_remap(b.objects[0])
for l in [l for l in D.libraries if 'eixo_x_extrusor' in l.filepath]: D.libraries.remove(l)
D.orphans_purge(do_local_ids=False, do_linked_ids=True, do_recursive=True)
for o in D.objects:
    for m in o.modifiers:
        if m.type == 'NODES' and m.node_group:
            for i in m.node_group.interface.items_tree:
                if i.item_type == 'SOCKET' and i.in_out == 'INPUT' and i.socket_type == 'NodeSocketObject': print('#', o.name, m.name, i.name, getattr(m.properties.inputs, i.identifier).value)
print('# ligações', [l.filepath for l in D.libraries])
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f, compress=True, relative_remap=True)
