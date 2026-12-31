# Separa caixa_mks, cama_mk2b e ecra_e_caixa: um ficheiro por peca + submontagens com ligacoes
import bpy,os,sys
from mathutils import Matrix,Vector
R=(sys.argv[1] if len(sys.argv)>1 else '/home/user/w/sep/novo/blender')+'/'
D=bpy.data
def abre(f):bpy.ops.wm.open_mainfile(filepath=R+f)
def entradas(m):
    for i in m.node_group.interface.items_tree:
        if i.item_type=='SOCKET' and i.in_out=='INPUT':
            p=getattr(m.properties.inputs,i.identifier,None)
            if p is not None and hasattr(p,'value'):yield i.name,p
def limpa():
    for g in D.node_groups:
        if not g.library:g.use_fake_user=False
    D.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    for l in list(D.libraries):
        if not any(x.library==l for k in('objects','collections','meshes','materials','node_groups') for x in getattr(D,k)):D.libraries.remove(l)
def peca(src,dst,nome,tipo,objs,moldes=(),nota='',prep=None):
    abre(src);S=bpy.context.scene
    if prep:prep()
    keep=[D.objects[n] for n in objs];mo=[D.objects[n] for n in moldes]
    hr={o.name:o.hide_render for o in keep}
    for c in list(D.collections):
        if not c.library:D.collections.remove(c)
    c=D.collections.new(nome);S.collection.children.link(c);c['peca_tipo']=tipo
    for o in keep:c.objects.link(o)
    if mo:
        k=D.collections.new('Moldes');S.collection.children.link(k)
        for o in mo:k.objects.link(o)
        k.hide_render=k.hide_viewport=True
    for o in list(D.objects):
        if not o.library and o not in keep and o not in mo:D.objects.remove(o)
    for x in list(D.texts):D.texts.remove(x)
    t=D.texts.new('Anexo');t.write(f'{nome}\n\nPeça de blender/{src}, que é a submontagem: as posições, as ferragens e as notas completas estão lá.\nLigar a coleção "{nome}".\n'+nota)
    limpa();p=R+'pecas/'+dst;os.makedirs(os.path.dirname(p),exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=p,compress=True,relative_remap=True)
    print('PECA',dst,[l.filepath for l in D.libraries],[o.name for o in D.objects if not o.library])
def liga(dst,col=None,obj=None):
    with D.libraries.load(R+'pecas/'+dst if not dst.startswith('*') else R+dst[1:],link=True,relative=True) as(a,b):
        if col:assert col in a.collections;b.collections=[col]
        if obj:assert obj in a.objects,(obj,a.objects);b.objects=[obj]
    return b.collections[0] if col else b.objects[0]
def vazio(nome,c,destino,mat=None,hr=False):
    e=D.objects.new(nome,None);e.instance_type='COLLECTION';e.instance_collection=c;e.empty_display_size=1
    if mat is not None:e.matrix_basis=mat
    e.hide_render=hr;destino.objects.link(e);return e
def tira(*n):
    for x in n:D.objects.remove(D.objects[x])
def grava(f):
    limpa();bpy.ops.wm.save_as_mainfile(filepath=R+f,compress=True,relative_remap=True)
    if os.path.exists(R+f+'1'):os.remove(R+f+'1')
    print('SUB',f,[l.filepath for l in D.libraries],[g.name for g in D.node_groups if not g.library])
# ---------- caixa da MKS
F='caixa_mks.blend';P='caixa_mks/'
L=[('base.blend','Caixa MKS - Base','Imprimir de costas na mesa, rodada uns 43 graus (209 x 209 mm). Furos e versão são entradas do modificador.\n'),('tampa.blend','Caixa MKS - Tampa','Imprimir com a face de fora na mesa.\n'),('tapa_entrada_cabos.blend','Caixa MKS - Tapa da entrada dos cabos',''),('tapa_saida_cama.blend','Caixa MKS - Tapa da saída da cama','O furo do cabo tem de ser igual ao da Base.\n')]
for d,n,t in L:peca(F,P+d,n,'Imprimir',[n],nota=t)
def pa():
    o=D.objects['Aperto à chapa 1'];o.matrix_basis=Matrix();o.name='Aperto à chapa (antigo)'
peca(F,P+'aperto_a_chapa_antigo.blend','Aperto à chapa (antigo)','Ignorar',['Aperto à chapa (antigo)'],nota='Versão anterior, guardada. Foi trocada pelo "Fuso do rasgo" da biblioteca.\n',prep=pa)
abre(F);cb,ct,cv=[D.collections[x] for x in('Caixa MKS - Base','Caixa MKS - Tampa','Versões anteriores (não apagar)')]
ap=[(o.name,o.matrix_basis.copy(),o.hide_render) for o in cv.objects]
for d,n,t in L:
    tira(n);vazio(n,liga(P+d,col=n),ct if 'Tampa' in n else cb)
c=liga(P+'aperto_a_chapa_antigo.blend',col='Aperto à chapa (antigo)')
for n,m,h in ap:tira(n);vazio('Aperto à chapa (antigo) | '+n[-1],c,cv,m,h)
BO={}
for o in D.objects:
    for m in o.modifiers:
        if m.type=='NODES' and m.node_group.name=='Distribuir fixação':
            for k,p in entradas(m):
                if k=='Peça da biblioteca' and 'para plástico' in p.value.name:
                    z='Parafuso Bossard '+p.value.name.split()[3];BO[z]=BO.get(z) or liga('*biblioteca.blend',obj=z);p.value=BO[z]
for o in list(D.objects):
    if not o.library and o.name.startswith('Parafuso para plástico'):D.objects.remove(o)
grava(F)
# ---------- cama
F='cama_mk2b.blend';P='cama_mk2b/'
PCB,VI,MO='Cama PCB MK2B - 214x214','Vidro 214x214 - cantos 20 mm','Mola de nivelamento'
peca(F,P+'pcb.blend',PCB,'Comprar',[PCB],['MK2B - serigrafia cima','MK2B - serigrafia baixo','MK2B - pistas baixo','MK2B - pads cima','MK2B - pads baixo'])
peca(F,P+'vidro.blend',VI,'Comprar',[VI])
peca(F,P+'mola_de_nivelamento.blend',MO,'Ferragem',[MO])
def pv():
    v=liga(P+'vidro.blend',obj=VI)
    for k,p in entradas(D.objects['Contorno do vidro'].modifiers[0]):
        if k=='Vidro':p.value=v
peca(F,P+'area_real_do_bico.blend','Área real do bico','Ignorar',['Área real do bico','Contorno do vidro'],nota='Referência, não é uma peça. O contorno segue o vidro de vidro.blend.\n',prep=pv)
abre(F);c=D.collections['CAMA MK2B'];a=D.collections['ÁREA REAL DO BICO']
for d,n in(('pcb.blend',PCB),('vidro.blend',VI)):tira(n);vazio(n,liga(P+d,col=n),c)
tira('Área real do bico','Contorno do vidro');vazio('Área real do bico',liga(P+'area_real_do_bico.blend',col='Área real do bico'),a)
mo=liga(P+'mola_de_nivelamento.blend',obj=MO)
for k,p in entradas(D.objects['Cama - Parafusos M3x20, molas e porcas'].modifiers[0]):
    if k=='Mola':p.value=mo
k=D.collections['Cama - Peças de origem']
for o in list(k.objects):D.objects.remove(o)
D.collections.remove(k);grava(F)
# ---------- ecra
F='ecra_e_caixa.blend';P='ecra_e_caixa/';T='Ecrã TFT35 E3 V3.0';BA='Barra lateral 204 mm (por identificar)'
def pt():D.objects['TFT35 E3 V3.0 Model'].name=T
peca(F,P+'ecra_tft35.blend',T,'Comprar',[T],prep=pt)
abre(F);o=D.objects['Plane.001'];W=[o.matrix_world@v.co for v in o.data.vertices];C=Vector([(min(w[i] for w in W)+max(w[i] for w in W))/2 for i in range(3)]);mx=o.matrix_world.translation.x
mm=[m for m in o.modifiers if m.type=='MIRROR'][0];print('MIRROR',list(mm.use_axis),mm.use_mirror_merge,o.matrix_world.to_euler(),o.matrix_world.to_scale(),C)
def pb():
    o=D.objects['Plane.001'];o.modifiers.clear();o.matrix_world=Matrix.Translation(-C)@o.matrix_world;o.name=BA;o.hide_render=False
peca(F,P+'barra_lateral_204.blend',BA,'Ignorar',[BA],nota='Nome e tipo provisórios. São duas barras de 204 mm, uma de cada lado, espelhadas. Era o objeto "Plane.001".\n',prep=pb)
abre(F);c=D.collections['ECRÃ E CAIXA'];tira('TFT35 E3 V3.0 Model','Plane.001')
vazio(T,liga(P+'ecra_tft35.blend',col=T),c);b=liga(P+'barra_lateral_204.blend',col=BA)
vazio(BA+' | direita' if C.x>0 else BA+' | esquerda',b,c,Matrix.Translation(C),True)
vazio(BA+' | esquerda' if C.x>0 else BA+' | direita',b,c,Matrix.Translation((2*mx-C.x,C.y,C.z))@Matrix.Scale(-1,4,(1,0,0)),True)
grava(F)
