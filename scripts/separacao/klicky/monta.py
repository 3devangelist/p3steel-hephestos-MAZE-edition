import bpy,sys,os,json
exec(open('/root/w/sp/comum.py').read())
from mathutils import Matrix,Vector,Euler
REPO=SRC
R={os.path.splitext(f)[0]:np.load('ref/'+f) for f in os.listdir('ref')}
MAT={'Íman - polo N à vista':'Íman 6x3 (polo N à vista)','Íman - polo S à vista':'Íman 6x3 (polo S à vista)'}
# objeto de agora -> (peça, sítio)
A={
'eixo_y':{'Suporte da polia Y direita':('suporte_polia_y','direita'),'Suporte da polia Y esquerda':('suporte_polia_y','esquerda'),
 'Guia Y esquerda - 8 mm':('guia_y_8mm','esquerda'),'Guia Y direita - 8 mm':('guia_y_8mm','direita'),'NEMA 17 42BYGHW811 - Y':('nema17_42bygh','Y'),
 'Y_stoper':('batente_y',['1','2','3','4']),'Espaçador do motor Y - antigo':('espacador_motor_y_antigo',''),'Espaçador do motor Y':('espacador_motor_y',''),
 'Suporte impresso do rolo Y':('suporte_rolo_y',''),'WHITE_curve_.002':('carro_y',''),
 **{f'{p} {s}':(k,s) for p,k in(('Suporte LM8UU Y','suporte_lm8uu_y_chapa'),('LM8UU Y','lm8uu'),('Suporte plástico LM8UU Y','suporte_lm8uu_y_plastico')) for s in('direita','esquerda trás','esquerda frente')},
 'Y-axis_belt_tensioner_v1_0':('tensor_correia_y',''),'Tensor Y - Filamento 1,75 (ponte)':('filamento_175_tensor_y','ponte'),'Tensor Y - Filamento 1,75 (braço)':('filamento_175_tensor_y','braço')},
'eixo_z':{'Guia Z esquerda - 8 mm':('guia_z_8mm','esquerda'),'Guia Z direita - 8 mm':('guia_z_8mm','direita'),'Varão T8 Z esquerdo':('varao_t8_z','esquerdo'),'Varão T8 Z direito':('varao_t8_z','direito'),
 'NEMA 17 42BYGHW811 - Z esquerdo':('nema17_42bygh','Z esquerdo'),'NEMA 17 42BYGHW811 - Z direito':('nema17_42bygh','Z direito'),'P3Steel_Rod_Clamp':('aperto_varao_z',['1','2']),
 'Acoplador 5x8 - Z esquerdo':('acoplador_5x8','esquerdo'),'Acoplador 5x8 - Z direito':('acoplador_5x8','direito')},
'correias':{'Correia X GT2 6 mm':('correia_x',''),'Polia motor X - GT2 20T furo 5':('polia_gt2_20t','motor X'),'Rolo tensor X - GT2 20T furo 3':('rolo_tensor_gt2_20t','X'),
 'Correia Y GT2 6 mm (pontas a direito)':('correia_y_pontas_direitas','')},
'klicky_sonda':{'Klicky - Sonda':('sonda',''),'Switch':('microinterruptor_ss5',''),'Klicky - Íman da sonda +':('iman_6x3','sonda +'),'Klicky - Íman da sonda -':('iman_6x3','sonda -'),'Klicky - Íman da sonda para a doca':('iman_6x3','sonda, para a doca')},
'doca_klicky':{'Doca da sonda':('doca',''),'Doca - Íman':('iman_6x3','doca'),'Doca - Guia de PTFE 4x2':('tubo_ptfe_4x2','doca 1'),'Doca - Guia de PTFE 4x2.001':('tubo_ptfe_4x2','doca 2'),'Botão do Z - placa':('placa_fim_de_curso_reprap','botão do Z na doca')},
'fim_de_curso_z':{'Suporte do fim de curso Z':('suporte_fim_de_curso_z',''),'Aperto do fim de curso Z':('aperto_fim_de_curso_z',''),'Fim de curso Z - placa':('placa_fim_de_curso_reprap','Z')}}
JUNTO={'Switch':['Switch - Pino','Switch - Terminais'],'Klicky - Sonda':['Klicky - Canal do fio + (sonda)','Klicky - Canal do fio - (sonda)'],'Y_stoper':['Referência do espelho'],'P3Steel_Rod_Clamp':['Referência do espelho']}
# ferragens soltas -> pontos: nome novo, peça da biblioteca, objetos
F={'eixo_y':[('Y - Bossard 3x10 (suporte do rolo)','Parafuso Bossard 3x10',['Suporte do rolo Y - Parafuso 3x10 esquerda','Suporte do rolo Y - Parafuso 3x10 direita'])],
'eixo_z':[],
'correias':[('Rolo tensor Y - Parafuso M3x16','Parafuso M3x16',['Rolo tensor Y - Parafuso M3x16']),('Rolo tensor Y - Inserto M3x4 Voron','Inserto M3x4 Voron',['Rolo tensor Y - Inserto M3 Voron'])],
'klicky_sonda':[('Sonda - Parafuso M2x10','Parafuso M2x10',['Parafuso M2x10','Parafuso M2x10.001'])],
'doca_klicky':[('Doca - Parafuso M2x12','Parafuso M2x12',['Doca - Parafuso M2x12','Doca - Parafuso M2x12.001']),('Doca - Parafuso M3x10','Parafuso M3x10',['Doca - Parafuso M3x10','Doca - Parafuso M3x10.001']),
 ('Botão do Z - Bossard 3x5','Parafuso Bossard 3x5',['Botão do Z - Bossard 3x5','Botão do Z - Bossard 3x5.001'])],
'fim_de_curso_z':[('Fim de curso Z - Bossard 3x12 (aperto)','Parafuso Bossard 3x12',['Fim de curso Z - Bossard do aperto 3x12 1','Fim de curso Z - Bossard do aperto 3x12 2']),
 ('Fim de curso Z - Bossard 3x10 (placa)','Parafuso Bossard 3x10',['Fim de curso Z - Bossard da placa 3x10 1','Fim de curso Z - Bossard da placa 3x10 2'])]}
def M4(a):return Matrix([list(map(float,r)) for r in a])
def leva(va,A_,vb,B_):
    """matriz E com E*A_*va = B_*vb"""
    if va.shape!=vb.shape:return None,f'{va.shape}/{vb.shape}'
    A_=np.array(A_);B_=np.array(B_)
    if np.abs(va-vb).max()<2e-4:return M4(B_)@M4(A_).inverted(),0
    wa=va@A_[:3,:3].T+A_[:3,3];wb=vb@B_[:3,:3].T+B_[:3,3];t=wb-wa
    if np.abs(t-t.mean(0)).max()<2e-3:return Matrix.Translation(t.mean(0).tolist()),1
    ca,cb=wa.mean(0),wb.mean(0);X=np.linalg.lstsq(wa-ca,wb-cb,rcond=None)[0].T
    X=np.round(X,9);e=np.abs((wa-ca)@X.T-(wb-cb)).max()
    if e<2e-3 and np.abs(X@X.T-np.eye(3)).max()<1e-3:
        U,_,Vt=np.linalg.svd(X);X=U@Vt;m=np.eye(4);m[:3,:3]=X;m[:3,3]=cb-X@ca;return M4(m),2
    return None,f'erro {e}'
def liga(fp,tipo,nome):
    with bpy.data.libraries.load(fp,link=True,relative=False) as(a,b):
        assert nome in getattr(a,tipo),(fp,nome,list(getattr(a,tipo)));setattr(b,tipo,[nome])
    return getattr(b,tipo)[0]
def distribuir():
    g=bpy.data.node_groups.get('Distribuir fixação')
    if g:return g
    with bpy.data.libraries.load(REPO+'eixo_z.blend',link=False) as(a,b):b.node_groups=['Distribuir fixação']
    g=b.node_groups[0]
    for o in list(bpy.data.objects):     # o valor por omissão do grupo pode trazer peças
        if not o.library and not o.users_collection:bpy.data.objects.remove(o)
    return g
def poe(m,ident,v):
    try:getattr(m.properties.inputs,ident).value=v
    except AttributeError:m[ident]=v
def monta(f):
    import shutil;shutil.copy2(REPO+f+'.blend',OUT+f+'.blend')
    bpy.ops.wm.open_mainfile(filepath=OUT+f+'.blend');bpy.context.preferences.filepaths.save_version=0
    ocult={c.name:(c.hide_viewport,c.hide_render) for c in bpy.data.collections if not c.library}
    for c in bpy.data.collections:
        if not c.library:c.hide_viewport=False
    hid={o.name:(o.hide_viewport,o.hide_render,o.hide_get()) for o in bpy.context.scene.objects}
    for o in bpy.context.scene.objects:o.hide_viewport=False;o.hide_set(False)
    bpy.context.view_layer.update();plano=[];lig={}
    for n,(slug,sit) in A[f].items():
        o=bpy.data.objects[n];r=R[slug];cols=[str(c) for c in r['cols']];col=cols[0]
        if slug=='iman_6x3':
            mt=o.material_slots[0].material.name;col=MAT[mt]
        sits=sit if isinstance(sit,list) else [sit]
        if len(sits)>1:
            pt=[]
            for x in bpy.context.evaluated_depsgraph_get().object_instances:
                if (x.parent and x.parent.original==o) or (not x.is_instance and x.object.original==o):
                    if x.object.type=='MESH' and len(x.object.data.vertices):
                        q=np.empty(len(x.object.data.vertices)*3);x.object.data.vertices.foreach_get('co',q);pt.append((q.reshape(-1,3),x.matrix_world.copy()))
            assert len(pt)==len(sits),(n,len(pt))
        else:pt=[(malha(o),o.matrix_world.copy())]
        for i,s in enumerate(sits):
            E,tp=leva(r['v'],r['P'],*pt[i])
            if E is None:print('Q FALHA',f,n,slug,tp);continue
            nome=(col.split(' (polo')[0] if slug=='iman_6x3' else col)+(' | '+s if s else '')
            plano.append((n,nome,col,str(r['g'])+'/'+slug,E,hid[n],[c for c in o.users_collection],tp))
    for n in{p[0] for p in plano}:
        for q in[n]+JUNTO.get(n,[]):
            x=bpy.data.objects.get(q)
            if x:bpy.data.objects.remove(x)
    for n,nome,col,fp,E,h,cc,tp in plano:
        c=lig.get((fp,col)) or lig.setdefault((fp,col),liga(OUT+'pecas/'+fp+'.blend','collections',col))
        e=bpy.data.objects.new(nome,None);assert e.name==nome,(e.name,nome)
        e.instance_type='COLLECTION';e.instance_collection=c;e.empty_display_size=5
        for x in cc:x.objects.link(e)
        if E.determinant()<0:              # espelho: escala -1 e o resto rotação
            q=E@Matrix.Diagonal((-1,1,1,1));e.rotation_euler=q.to_euler();e.scale=(-1,1,1);e.location=E.translation
        else:
            e.matrix_world=E
            if max(abs(s-1) for s in e.scale)<1e-5:e.scale=(1,1,1)
        for i in range(3):
            if abs(e.rotation_euler[i])<1e-6:e.rotation_euler[i]=0
            if abs(e.location[i])<1e-6:e.location[i]=0
        e.hide_viewport,e.hide_render=h[:2]
        print('Q',f,nome,'<-',n,fp.split('/')[1],'tipo',tp,[round(x,3) for x in e.location],[round(x*57.29578,3) for x in e.rotation_euler],tuple(round(x,4) for x in e.scale),'escondida' if h[0] else '')
    for nome,bib,objs in F[f]:
        oo=[bpy.data.objects[x] for x in objs];mw=[o.matrix_world.copy() for o in oo];cc=list(oo[0].users_collection);h=hid[objs[0]];mats=[m.name for m in oo[0].data.materials if m]
        # malhas antigas com vértices já no sítio: a origem conta a partir da caixa
        cx=[malha(o) for o in oo]
        print('Q  ferr',f,nome,[(c.min(0).round(2).tolist(),c.max(0).round(2).tolist(),[round(x,3) for x in m.translation]) for c,m in zip(cx,mw)],mats)
        for o in oo:bpy.data.objects.remove(o)
        me=bpy.data.meshes.new(nome);me.from_pydata([m.translation for m in mw],[],[]);a=me.attributes.new('rot','FLOAT_VECTOR','POINT')
        if cx[0].max(0)[0]>9:mw=[m@Matrix.Rotation(-1.5707963267948966,4,'Y') for m in mw]   # desenhado com a haste em +X
        for i,m in enumerate(mw):a.data[i].vector=m.to_euler()
        o=bpy.data.objects.new(nome,me)
        for c in cc:c.objects.link(o)
        g=distribuir();m=o.modifiers.new('Distribuir fixação','NODES');m.node_group=g
        ident=[i.identifier for i in g.interface.items_tree if i.item_type=='SOCKET' and i.in_out=='INPUT' and i.name=='Peça da biblioteca'][0]
        poe(m,ident,liga(OUT+'biblioteca.blend','objects',bib));o.hide_viewport,o.hide_render=h[:2]
    if f=='eixo_y':
        o=bpy.data.objects['Y - Inserto M3 comprido'];m=o.modifiers[0];poe(m,'Socket_2',liga(OUT+'biblioteca.blend','objects','Inserto M3x5,7'));o.name='Y - Inserto M3x5,7';o.data.name=o.name
    if f=='correias':
        for n,slug in(('Correia Y GT2 6 mm','correias/correia_y'),('Rolo tensor Y - GT2 20T furo 3','comuns/rolo_tensor_gt2_20t'),('Polia motor Y - GT2 20T furo 5','comuns/polia_gt2_20t')):
            o=bpy.data.objects[n];r=R[slug.split('/')[1]];v=o.data.vertices;q=np.empty(len(v)*3);v.foreach_get('co',q);q=q.reshape(-1,3)
            col=liga(OUT+'pecas/'+slug+'.blend','collections',str(r['cols'][0]));d=col.objects[0].data
            print('Q  malha',n,'igual' if q.shape==r['v'].shape and np.abs(q-r['v']).max()<1e-5 else 'DIFERENTE',d.name,d.library.filepath)
            o.data=d;bpy.data.collections.remove(col) if False else None
            o['peca_tipo']='Comprar'
    for c in bpy.data.collections:
        if not c.library and c.name in ocult:c.hide_viewport,c.hide_render=ocult[c.name]
    for n,h in hid.items():
        o=bpy.data.objects.get(n)
        if o and not o.library and not o.instance_collection:o.hide_viewport,o.hide_render=h[:2];o.hide_set(h[2]) if not h[0] else None
    for g in bpy.data.node_groups:
        if not g.library and not g.name.startswith('Correia Y'):g.use_fake_user=False
    for k in('meshes','materials','collections'):
        for i in getattr(bpy.data,k):
            if not i.library:i.use_fake_user=False
    for _ in range(3):bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    for l in list(bpy.data.libraries):
        if not l.users_id:bpy.data.libraries.remove(l)
    t=bpy.data.texts['Anexo'];t.cursor_set(len(t.lines)-1,character=len(t.lines[-1].body));t.write('\n\nPEÇAS SEPARADAS (31 de dezembro): este ficheiro é a submontagem. Cada peça está no seu .blend, na pasta pecas, e entra aqui em instância; as ferragens vêm da biblioteca.blend. Para mudar uma peça, abrir o ficheiro dela.\n')
    for l in bpy.data.libraries:l.filepath=bpy.path.relpath(bpy.path.abspath(l.filepath))
    bpy.ops.wm.save_as_mainfile(filepath=OUT+f+'.blend',compress=True,relative_remap=True)
    print('Q ==',f,os.path.getsize(OUT+f+'.blend')//1024,'KB','locais:',[o.name for o in bpy.data.objects if not o.library and not o.instance_collection],'libs',[l.filepath for l in bpy.data.libraries],'malhas',[m.name for m in bpy.data.meshes if not m.library],'grupos',[g.name for g in bpy.data.node_groups if not g.library],[x for x in bpy.data.objects if x.library and x.library.filepath.startswith('/root')])
if __name__=='__main__':
    for f in sys.argv[1:]:monta(f)
