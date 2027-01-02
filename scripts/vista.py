"""A mesma vista em todos os .blend (Ricardo, 2027-01-02, 10:16): focal 50 mm, Clip Start 10 mm, End 1000000 mm.
Só grava os ficheiros em que alguma coisa muda. Uso: blender -b --factory-startup --python vista.py -- PASTA   (ou python vista.py PASTA, com bpy)"""
import bpy, sys, os
n = m = 0
for p, _, F in sorted(os.walk(sys.argv[-1])):
    if 'copias_de_seguranca' in p: continue
    for f in sorted(F):
        if not f.endswith('.blend'): continue
        f = os.path.join(p, f); bpy.ops.wm.open_mainfile(filepath=f, load_ui=True); bpy.context.preferences.filepaths.save_version = 0; n += 1; k = 0
        V = [s for c in bpy.data.screens for a in c.areas for s in a.spaces if s.type == 'VIEW_3D']
        for s in V:
            if (round(s.clip_start, 3), round(s.clip_end), round(s.lens, 3)) != (10, 1000000, 50): s.clip_start, s.clip_end, s.lens = 10, 1000000, 50; k += 1
        for c in bpy.data.cameras:
            if not c.library and abs(c.clip_start - 100) < .01: c.clip_start = 10; k += 1
        for s in bpy.data.scenes:
            if not s.library and s.unit_settings.length_unit != 'MILLIMETERS': print('# atenção, unidades:', f, s.name, s.unit_settings.length_unit)
        if k: bpy.ops.wm.save_as_mainfile(filepath=f, compress=True, relative_remap=False); m += 1
        if not V: print('# sem vista:', f)
print('#vistos', n, 'mudados', m, flush=True)
