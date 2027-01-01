"""Tampa dos 230 V: 0,2 mm de folga por lado (Ricardo, 2027-01-01, 22:23, "mete tudo .2").
Tomada Mauser 011-3635: recorte de 47,1 x 27,6 para 47,4 x 27,9 (corpo 47 x 27,5), nas duas tampas. Fonte LRS-350: de 0,3 para 0,2 de lado e atrás; por baixo já eram 0,2.
Uso: python tampa_folgas_02.py PASTA_BLENDER   (grava tampa_230v_lrs350.blend e tampa_230v_anet.blend)"""
import bpy, sys, os
R = os.path.abspath(sys.argv[1]) + '/pecas/fontes/'
NOTA = '\nFOLGAS DE 0,2 mm (2027-01-01, 22:23, pedido do Ricardo): recorte da tomada com 47,4 x 27,9 mm, 0,2 por lado do corpo de 47 x 27,5; as patilhas passam a agarrar 1,1 mm por lado (era 1,3). '
for f, Y1 in (('tampa_230v_lrs350', 124.2), ('tampa_230v_anet', 121.8)):
    bpy.ops.wm.open_mainfile(filepath=R + f + '.blend')
    o = next(o for o in bpy.data.objects if not o.library and o.name.startswith('Tampa 230 V')); V = o.data.vertices
    r = [v for v in V if v.co.y > Y1 - 9 and abs(v.co.x - 155.5) < 23.6 and abs(v.co.z - 20) < 13.85 and (abs(v.co.x - 155.5) > 22.9 or abs(v.co.z - 20) > 13.15)]
    if not r or max(v.co.x for v in r) > 179.1: sys.exit('Já está feito, ou o recorte mudou.')
    assert abs(max(v.co.x for v in r) - 179.05) < .01 and abs(max(v.co.z for v in r) - 33.8) < .01
    for v in r: v.co.x += .15 if v.co.x > 155.5 else -.15; v.co.z += .15 if v.co.z > 20 else -.15
    print(f, 'recorte', len(r), 'vértices')
    if 'lrs' in f:
        n = 0
        for v in V:
            if abs(v.co.x - 158.8) < .003: v.co.x -= .1; n += 1                                   # lado de fora
            if 119.3 < v.co.y < 120.81: v.co.y -= .1 * min(1, (v.co.y - 119.3) / 1.5); n += 1      # atrás, com o canto de 1,5
        print('fonte', n, 'vértices')
    bpy.data.texts[0].write(NOTA + ('Fonte LRS-350: 0,2 mm de lado, atrás e por baixo.\n' if 'lrs' in f else 'A folga à fonte da Anet não mudou.\n')); o.data.update()
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=R + f + '.blend', compress=True, relative_remap=False); print('ok', f)
