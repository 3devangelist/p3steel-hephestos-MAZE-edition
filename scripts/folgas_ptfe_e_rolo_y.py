"""Folgas de encaixe (Ricardo, 2027-01-01, 22:33), a completar folgas_encaixes.py: furo do tubo de PTFE da pinça da cama a 4,4 mm (0,2 por lado) e rolo do Y centrado no suporte (0,19 de cada lado).
Uso: python folgas_ptfe_e_rolo_y.py PASTA_BLENDER"""
import bpy, sys, os
R = os.path.abspath(sys.argv[1]) + '/'
def grava(f): bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f, compress=True, relative_remap=False)
f = R + 'pecas/eixo_y/pinca_cama_base.blend'; bpy.ops.wm.open_mainfile(filepath=f); m = bpy.data.objects['Pinça do cabo da cama - Base'].modifiers[0]
i = next(i for i in m.node_group.interface.items_tree if i.name == 'Furo do tubo de PTFE (mm)'); i.default_value = 4.4; getattr(m.properties.inputs, i.identifier).value = 4.4; grava(f)
f = R + 'correias.blend'; bpy.ops.wm.open_mainfile(filepath=f)
for o in bpy.data.objects:
    if o.library is None and o.name.startswith('Rolo tensor Y - liso'): o.location.x = 0; print('#rolo', o.name)
grava(f)
