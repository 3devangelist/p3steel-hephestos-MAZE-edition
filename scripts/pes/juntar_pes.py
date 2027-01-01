# Junta os pés ao repositório. uso: python3 juntar_pes.py <pasta blender> [passos...]; passos: biblioteca pes fins montagem (todos se faltar)
# Parte sempre dos ficheiros que estão na pasta. Repetir não duplica. Os passos "fins" e "montagem" também se podem fazer por MCP na janela (ver as funções).
import bpy,sys,os,math
B=os.path.abspath(sys.argv[1]);passos=sys.argv[2:] or ['biblioteca','pes','fins','montagem']
bpy.context.preferences.filepaths.save_version=0
abrir=lambda f:bpy.ops.wm.open_mainfile(filepath=f'{B}/{f}.blend')
gravar=lambda f:bpy.ops.wm.save_as_mainfile(filepath=f'{B}/{f}.blend',compress=True,relative_remap=False)
CURTO='Parafuso M3x10 embeber DIN 7991'
def biblioteca():
    abrir('biblioteca')
    if CURTO in bpy.data.objects:return
    a=bpy.data.objects['Parafuso M3x16 embeber DIN 7991'];n=a.copy();n.data=a.data.copy();n.name=CURTO;n.data.name=CURTO
    for c in a.users_collection:c.objects.link(n)
    n.location.y-=12;n.modifiers[0].properties.inputs.Socket_2.value=10.0
    gravar('biblioteca')
def pes():
    abrir('estrutura')
    molde=bpy.data.objects['Estrutura - Parafuso M3x12'];g=molde.modifiers[0].node_group;g.use_fake_user=True
    for o in list(bpy.data.objects):
        if not o.library:bpy.data.objects.remove(o)
    for c in list(bpy.data.collections):
        if not c.library:bpy.data.collections.remove(c)
    for l in list(bpy.data.libraries):
        if '/pecas/' in l.filepath:bpy.data.libraries.remove(l)
    raiz=bpy.data.collections.new('PÉS');bpy.context.scene.collection.children.link(raiz)
    def liga(f,tipo,nomes):
        with bpy.data.libraries.load(f'{B}/{f}',link=True,relative=True) as (a,b):setattr(b,tipo,nomes)
        return getattr(b,tipo)
    canto,=liga('pecas/pes/pe_canto_tpu.blend','collections',['Pé do canto (TPU)'])
    port,=liga('pecas/pes/pe_portico_tpu.blend','collections',['Pé do pórtico (TPU)'])
    def inst(c,sitio,loc,esc):
        e=bpy.data.objects.new(f'{c.name} | {sitio}',None);e.instance_type='COLLECTION';e.instance_collection=c;e.location=loc;e.scale=esc;e.empty_display_size=5;raiz.objects.link(e)
    for s,l in((1,'direita'),(-1,'esquerda')):
        inst(canto,f'trás, {l}',(66*s,129.5,-2),(s,1,1));inst(canto,f'frente, {l}',(66*s,-211.5,-2),(s,-1,1));inst(port,l,(165*s,-1.5,-2),(s,-1,1))
    H=math.pi/2;TR,FR=(-H,0,0),(H,0,0) # haste: TR cabeça para +Y, FR cabeça para -Y
    def dist(peca,pts):
        o_,=liga('biblioteca.blend','objects',[peca]);me=bpy.data.meshes.new('Pés - '+peca);me.from_pydata([p for p,_ in pts],[],[])
        a=me.attributes.new('rot','FLOAT_VECTOR','POINT')
        for d,(_,r) in zip(a.data,pts):d.vector=r
        o=bpy.data.objects.new('Pés - '+peca,me);raiz.objects.link(o);m=o.modifiers.new('Distribuir fixação','NODES');m.node_group=g;m.properties.inputs.Socket_2.value=o_
    yt,yf=132,-214  # face do TPU debaixo da anilha
    fr=[(66,yf,13),(-66,yf,13)];tr=[(66,yt,13),(-66,yt,13)]
    dist('Anilha M3',[(p,FR) for p in fr]+[(p,TR) for p in tr])
    dist('Parafuso M3x12',[((x,yf-.5,z),FR) for x,_,z in fr]+[((-66,yt+.5,13),TR)])
    dist('Porca de freio M3',[((x,-208.5,13),FR) for x in(66,-66)]+[((-66,126.5,13),TR)])
    dist('Parafuso Bossard 3x15',[((66,yt+.5+1.15,13),TR)])
    dist('Fuso do rasgo',[((x,1.5,10),(H,H,0)) for x in(165,-165)])
    dist(CURTO,[((x,2.4,10),TR) for x in(165,-165)])
    dist('Porca de freio M3',[((x,-3.6,10),TR) for x in(165,-165)])
    t=bpy.data.texts.get('Anexo') or bpy.data.texts.new('Anexo');t.clear()
    t.write('PÉS EM TPU (1 de janeiro de 2027)\nSeis por máquina, sem furos novos: quatro nos cantos e dois no pórtico. Peças em pecas/pes/.\nCantos: M3x12, anilha e porca de freio. Atrás, à direita, um Bossard 3x15 com anilha prende o pé e o suporte do fim de curso Y.\nPórtico: fuso do rasgo, M3x10 de embeber e porca de freio metida no pé. À direita, montar antes da tampa dos 230 V.\nA estrutura sobe 8 mm.\n')
    bpy.data.orphans_purge(do_recursive=True);g.use_fake_user=False
    gravar('pes')
def tira_3x12():
    o=next(x for x in bpy.data.objects if x.name=='Fim de curso Y - Bossard 3x12' );import bmesh
    b=bmesh.new();b.from_mesh(o.data);v=[v for v in b.verts if abs(v.co.x-66)<1 and abs(v.co.z-13)<1]
    if v:bmesh.ops.delete(b,geom=v,context='VERTS');b.to_mesh(o.data)
    b.free();return len(v)
def fins():
    abrir('fins_de_curso')
    if tira_3x12():
        bpy.data.texts['Anexo'].write('\n\nPÉS EM TPU (1 de janeiro de 2027)\nO parafuso de baixo do suporte do fim de curso Y (X 66, Z 13) passou a Bossard 3x15 e está em pes.blend, porque prende também o pé.\n')
        gravar('fins_de_curso')
def por_na_montagem():
    c=bpy.data.collections.get('PÉS')
    if not c:
        with bpy.data.libraries.load(bpy.path.abspath('//pes.blend'),link=True,relative=True) as (a,b):b.collections=['PÉS']
        c=b.collections[0]
    for ref,n in(('FIM DE CURSO Y','PÉS'),('FIM DE CURSO Y (preta)','PÉS (preta)')):
        if n in bpy.data.objects:continue
        r=bpy.data.objects[ref];e=bpy.data.objects.new(n,None);e.instance_type='COLLECTION';e.instance_collection=c;e.empty_display_size=r.empty_display_size
        r.users_collection[0].objects.link(e);e.parent=r.parent;e.matrix_parent_inverse=r.matrix_parent_inverse.copy()
def montagem():
    abrir('P3Steel_montagem');por_na_montagem();gravar('P3Steel_montagem')
if __name__=='__main__':
    for p in passos:globals()[p]()
