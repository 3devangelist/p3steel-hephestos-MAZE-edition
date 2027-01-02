# Junta os pés ao repositório (versão 3, zonas verdes de Ricardo, 2 de janeiro de 2027). Precisa das três peças em pecas/pes/.
# uso: python3 juntar_pes.py <pasta blender> [passos...]; passos: pes fins tampa cabo montagem (todos se faltar)
# Parte sempre dos ficheiros que estão na pasta. Repetir não duplica. Os passos "fins" e "montagem" também se podem fazer por MCP na janela (ver as funções).
import bpy,sys,os,math
B=os.path.abspath(sys.argv[1]);passos=sys.argv[2:] or ['pes','fins','tampa','cabo','montagem']
bpy.context.preferences.filepaths.save_version=0
abrir=lambda f:bpy.ops.wm.open_mainfile(filepath=f'{B}/{f}.blend')
gravar=lambda f:bpy.ops.wm.save_as_mainfile(filepath=f'{B}/{f}.blend',compress=True,relative_remap=False)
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
    fr,=liga('pecas/pes/pe_frente_tpu.blend','collections',['Pé da frente (TPU)'])
    po,=liga('pecas/pes/pe_rasgo_tpu.blend','collections',['Pé do rasgo (TPU)'])
    af,=liga('pecas/pes/aperto_pe_frente_pet.blend','collections',['Aperto do pé da frente (PET)'])
    ar,=liga('pecas/pes/aperto_pe_rasgo_pet.blend','collections',['Aperto do pé do rasgo (PET)'])
    def inst(c,sitio,loc,rz):
        e=bpy.data.objects.new(f'{c.name} | {sitio}',None);e.instance_type='COLLECTION';e.instance_collection=c;e.location=loc;e.rotation_euler=(0,0,rz);e.empty_display_size=5;raiz.objects.link(e)
    H=math.pi/2
    for s,l in((1,'direita'),(-1,'esquerda')):
        for a,b in((fr,po),(af,ar)):
            inst(a,l,(50.5*s,-208.5,4.4),0);inst(b,'pórtico, '+l,(105*s,1.5,0),0);inst(b,'lateral, '+l,(118.5*s,100.5,0),H*s)
    fa,=liga('pecas/pes/fuso_do_rasgo_aparado.blend','collections',['Fuso do rasgo aparado'])
    inst(fa,'esquerda, por fora',(-121.5,100.5,10),0);raiz.objects['Fuso do rasgo aparado | esquerda, por fora'].rotation_euler=(0,H,0)
    # rotações: o +Z da peça (cabeça do parafuso) fica para -Y (FR) ou -X (EX)
    FR,EX=(H,0,0),(0,-H,0)
    def dist(peca,pts):
        o_,=liga('biblioteca.blend','objects',[peca]);me=bpy.data.meshes.new('Pés - '+peca);me.from_pydata([p for p,_ in pts],[],[])
        a=me.attributes.new('rot','FLOAT_VECTOR','POINT')
        for d,(_,r) in zip(a.data,pts):d.vector=r
        o=bpy.data.objects.new('Pés - '+peca,me);raiz.objects.link(o);m=o.modifiers.new('Distribuir fixação','NODES');m.node_group=g;m.properties.inputs.Socket_2.value=o_
    TR,DX=(-H,0,0),(0,H,0);y=100.5;e=6.8  # e: face de dentro do PET, a contar da chapa
    dist('Inserto M3x4 Voron',[((x,-208.5+e,13),TR) for x in(35,66,-35,-66)]+[((x,1.5+e,10),TR) for x in(105,-105)]+[((-118.5+e,y,10),DX)])
    dist('Parafuso M3x12 abaulado',[((x,-211.5,13),FR) for x in(35,66,-35,-66)])
    dist('Parafuso M3x10 embeber DIN 7991',[((x,-2.4,10),FR) for x in(105,-105)]+[((-122.4,y,10),EX)])
    dist('Anilha M3',[((118.5-e,y,10),EX)]);dist('Parafuso Bossard 3x20',[((118.5-e-.5-1.15,y,10),EX)]);dist('Fuso do rasgo',[((x,-1.5,10),(-H,H,0)) for x in(105,-105)])
    t=bpy.data.texts.get('Anexo') or bpy.data.texts.new('Anexo');t.clear()
    t.write('PÉS EM TPU (2 de janeiro de 2027, nos sítios marcados a verde por Ricardo)\nSeis por máquina, simétricos e sem furos novos: dois à frente (X 35 e 66), dois no pórtico (X 105, por trás) e dois atrás, por dentro das laterais (Y 100,5). Peças em pecas/pes/, as mesmas dos dois lados.\nPés por dentro das chapas. Por fora só se vêem as cabeças: M3x12 abaulado à frente; fuso do rasgo e M3x10 de embeber nos rasgos (na lateral esquerda o fuso aparado, com o corte para cima, por causa da caixa da MKS). Por dentro, cada pé é apertado por uma peça em PET com insertos M3x4 Voron. Atrás, à direita, um Bossard 3x20 com anilha prende o pé e a tampa dos 230 V (com a tampa da fonte Anet, usar 3x15: o furo dela é 2,6 mm mais curto).\nA estrutura sobe 1 mm. O cabo do fim de curso Y passou para o rasgo do meio da lateral esquerda.\n')
    bpy.data.orphans_purge(do_recursive=True);g.use_fake_user=False
    gravar('pes')
import bmesh
def pontos(nome,fora=None,dentro=None):
    o=bpy.data.objects[nome];a=[(tuple(v.co),tuple(o.data.attributes['rot'].data[i].vector)) for i,v in enumerate(o.data.vertices)]
    b=[x for x in a if not(fora and fora(x[0]))]
    if dentro and not any(all(abs(p-q)<.5 for p,q in zip(x[0],dentro[0])) for x in b):b.append(dentro)
    if b==a:return 0
    o.data.clear_geometry();o.data.from_pydata([x[0] for x in b],[],[])
    t=o.data.attributes.get('rot') or o.data.attributes.new('rot','FLOAT_VECTOR','POINT')
    for d,x in zip(t.data,b):d.vector=x[1]
    return 1
def fins():  # volta o Bossard 3x12 que a versão dos cantos tinha tirado
    abrir('fins_de_curso')
    if pontos('Fim de curso Y - Bossard 3x12',dentro=((66,130.65,13),(math.pi/2,0,-math.pi))):
        t=bpy.data.texts['Anexo'];k=t.as_string().split('\n\nPÉS EM TPU')[0];t.clear();t.write(k);gravar('fins_de_curso')
def tampa():  # o parafuso de trás (Y 100,5) passa a estar em pes.blend
    abrir('tampa_230v');n=0
    for o in('LRS-350 - Bossard 3x10','LRS-350 - Fusos do rasgo','Anet A8 - Bossard 3x10','Anet A8 - Fusos do rasgo'):n+=pontos(o,fora=lambda p:abs(p[1]-100.5)<1)
    if n:
        bpy.data.texts['Anexo'].write('\n\nPÉS EM TPU (2 de janeiro de 2027)\nO aperto de trás da tampa (Y 100,5, Z 10) está em pes.blend: Bossard 3x12, que prende também o pé da lateral direita.\n');gravar('tampa_230v')
def cabo():  # sai pelo rasgo do meio da lateral esquerda, porque o de trás leva o pé
    f='pecas/fins_de_curso/cabo_fim_de_curso_y';abrir(f)
    s=bpy.data.objects['Cabo do fim de curso Y (lado direito)'].data.splines[0];p=s.bezier_points or s.points
    if abs(p[len(p)-1].co[1]-100)>1:return
    for i,c in zip(range(-4,0),((-62,112,1.2),(-88,92,3),(-108,66,8.5),(-128,60.5,10))):
        q=p[len(p)+i];d=[c[k]-q.co[k] for k in range(3)]
        if hasattr(q,'handle_left'):
            for h in('handle_left','handle_right'):
                w=getattr(q,h);setattr(q,h,[w[k]+d[k] for k in range(3)])
            q.co=c
        else:q.co=(*c,q.co[3])
    gravar(f)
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
