"""eletronica/skr_e3_dip_v1.1.blend: dissipador azul 9x9x9 nos três TMC2208 V3.0 (X, Y e Z), a mesma malha do que já estava no Y.
Uso: python skr_dissipadores.py <skr_e3_dip_v1.1.blend>  (grava no mesmo ficheiro; pode correr duas vezes)"""
import bpy, sys
f = sys.argv[-1]; bpy.ops.wm.open_mainfile(filepath=f); O = bpy.data.objects
y, dy = O['Dissipador azul | driver Y'], O['Driver TMC2208 V3.0 | Y']; feito = []
for e in 'XZ':
    n = 'Dissipador azul | driver ' + e
    if n in O: continue
    o = y.copy(); o.name = n; o.location = O['Driver TMC2208 V3.0 | ' + e].location + (y.location - dy.location); y.users_collection[0].objects.link(o); feito.append(n)
if feito:
    for t in bpy.data.texts:
        if t.name.startswith('Anexo'): t.write("\n2027-01-01 (Ricardo, 16:29): dissipador azul também nos drivers X e Z; os três iguais. Script: scripts/skr_dissipadores.py\n"); print('RES Anexo', t.name)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f, compress=True)
print('RES', feito, [(o.name, tuple(round(v, 2) for v in o.location)) for o in O if 'azul' in o.name])
