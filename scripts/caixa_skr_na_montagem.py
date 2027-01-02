"""Põe a caixa da SKR (caixa_skr.blend) na máquina preta. Correr com a P3Steel_montagem.blend aberta; não grava.
Pode correr-se outra vez: não duplica."""
import bpy, os
from mathutils import Matrix
D = bpy.data; R = os.path.dirname(D.filepath); MQ = D.objects['MÁQUINA 2 - PRETA']; skr = D.objects['SKR E3-DIP V1.1']
bpy.context.view_layer.update()
# a SKR fica onde Ricardo a pôs (Y e Z), 3,57 mm mais longe da chapa
M = Matrix(((0, 0, -1, 425.9), (1, 0, 0, 16.89), (0, -1, 0, 110.2297), (0, 0, 0, 1))); M.translation.x += MQ.matrix_world.translation.x-560
skr.matrix_world = M
# MOSFET da preta: preso à máquina, no sítio onde Ricardo o pôs
mos = D.objects.get('MOSFET da cama (preta)') or D.objects.get('MOSFET da cama.001')
if mos is None:
    mos = D.objects.new('MOSFET da cama (preta)', None); mos.instance_type = 'COLLECTION'; mos.instance_collection = D.objects['MOSFET da cama'].instance_collection
    skr.users_collection[0].objects.link(mos)
mos.name = 'MOSFET da cama (preta)'; mos.parent = MQ; mos.matrix_parent_inverse = Matrix()
M = Matrix(((0, 0, -1, 428.7614), (-1, 0, 0, 61.748), (0, 1, 0, 125.2487), (0, 0, 0, 1))); M.translation.x += MQ.matrix_world.translation.x-560
bpy.context.view_layer.update(); mos.matrix_world = M
for n in ('Caixa SKR - Base', 'Caixa SKR - Tampa'):
    if n in D.objects: continue
    with D.libraries.load(os.path.join(R, 'caixa_skr.blend'), link=True, relative=True) as (a, b): b.collections = [n]
    o = D.objects.new(n, None); o.instance_type = 'COLLECTION'; o.instance_collection = b.collections[0]; o.empty_display_size = 20
    skr.users_collection[0].objects.link(o); o.parent = MQ
bpy.context.view_layer.update()
result = {o.name: [round(x, 3) for x in o.matrix_world.translation] for o in (skr, mos, D.objects['Caixa SKR - Base'], D.objects['Caixa SKR - Tampa'])}
print(result)
