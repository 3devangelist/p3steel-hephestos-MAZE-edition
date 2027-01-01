"""Mesa do Y centrada nos varões: chapa, parafusos, anilhas, tensor e pinça andam 0,2865 mm em X. Antes os furos da chapa e os parafusos
estavam 0,3 mm ao lado dos furos dos suportes LM8UU. Ricardo, 2027-01-01, 16:06.
Uso: python centrar_mesa_y.py eixo_y.blend   (grava no mesmo ficheiro). Na montagem, a CAMA MK2B e a ÁREA REAL DO BICO levam o mesmo desvio."""
import bpy, sys, os
D = -.2865; f = os.path.abspath(sys.argv[1]); bpy.ops.wm.open_mainfile(filepath=f)
c = bpy.data.collections['EIXO Y - MESA (anda no Y)']; O = {o.name: o for o in c.objects}
if abs(O['Carro do Y'].location.x - D) < .01: sys.exit('Já está feito.')
for n, o in O.items():
    if o.type == 'EMPTY':
        if 'LM8UU' in n:
            if n.startswith('LM8UU'): o.location.y -= .004      # rolamento ao meio do suporte
        else: o.location.x += D
    else:
        for v in o.data.vertices:
            if n == 'Y - Inserto M3x5,7' and abs(v.co.x) > 60: continue   # insertos dos suportes: já estão no sítio
            v.co.x += D
bpy.data.texts['Anexo'].write('\n\nMESA DO Y CENTRADA NOS VARÕES (1 de janeiro de 2027)\n  A chapa do carro, os parafusos, o tensor e a pinça estavam 0,2865 mm para a direita dos varões; os furos da chapa não coincidiam com os dos suportes LM8UU. Andaram 0,2865 mm para a esquerda. A cama leva o mesmo desvio na montagem.\n  Suportes LM8UU: chanfro de 5 mm em vez de filete, 24 mm de comprimento, igual ao rolamento.\n')
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f, compress=True, relative_remap=False); print('ok')
