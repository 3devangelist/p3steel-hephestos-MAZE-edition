"""Montagem aberta: a serigrafia da SKR passa a V1.1 sem recarregar nada. Liga a imagem nova da skr_e3_dip_v1.1.blend do disco (nome novo) e põe-na no material já ligado.
Correr depois de copiar a skr_e3_dip_v1.1.blend corrigida. Pode correr duas vezes."""
import bpy
NOME = 'SKR V1.1 - serigrafia'; D = bpy.data; n = 0
im = next((i for i in D.images if i.name == NOME and i.library), None)
if not im:
    with D.libraries.load(bpy.path.abspath('//eletronica/skr_e3_dip_v1.1.blend'), link=True, relative=True) as (de, para):
        assert NOME in de.images, 'a skr_e3_dip_v1.1.blend do disco ainda é a antiga'
        para.images = [NOME]
    im = para.images[0]
for m in D.materials:
    if m.library == im.library and m.node_tree:
        for x in m.node_tree.nodes:
            if x.type == 'TEX_IMAGE' and x.image != im: x.image = im; n += 1
        m.update_tag()
result = {'imagens_trocadas': n, 'imagem': [x.image.name for m in D.materials if m.library == im.library and m.node_tree for x in m.node_tree.nodes if x.type == 'TEX_IMAGE']}; print(result)
