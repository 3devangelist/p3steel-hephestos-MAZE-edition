# correias.blend, correia_x_16t.blend, correia_y_16t.blend: correias do X e do Y para a polia de 16 dentes da Anet (máquina preta)
exec(open('/tmp/w/m4a.py').read().split('# ---- biblioteca')[0].replace('/z1/','/s1/'))
sys.path.insert(0,'/tmp/w');import cg16 as cg
from mathutils import Matrix
CF=dict(X=dict(c=cg.X,peca='correia_x',obj='Correia X GT2 6 mm',grupo='Correia X - acompanha o carro',seg='Seguir o carro',ob='Carro',d1='Ligado, lê a posição X do objeto Carro. Desligado, usa a posição à mão',d2='O EXTRUSOR, que anda no X',d3='Posição X do extrusor, em mm',esp='RELATIVE',cmp='X'),
 Y=dict(c=cg.Y,peca='correia_y',obj='Correia Y GT2 6 mm',grupo='Correia Y - acompanha a mesa',seg='Seguir a mesa',ob='Mesa',d1='Ligado, lê a posição Y do objeto Mesa. Desligado, usa a posição à mão',d2='Objeto que anda no Y',d3='Posição Y da mesa, em mm. Curso de -126,5 a 108,5',esp='ORIGINAL',cmp='Y'))
def grupo(g,cf,rodas,esp=False):
    """refaz os nós de um grupo que já existe, com as mesmas entradas"""
    c=cf['c'];N=g.nodes;L=g.links;N.clear();gi=N.new('NodeGroupInput');go=N.new('NodeGroupOutput')
    def lig(a,s):
        if isinstance(a,(int,float,np.floating)):s.default_value=float(a)
        else:L.new(a,s)
    def M(op,a,b=0.,r=None):
        n=N.new('ShaderNodeMath');n.operation=op;lig(a,n.inputs[0]);lig(b,n.inputs[1])
        if r:n.label=r
        return n.outputs[0]
    ad=lambda a,b:M('ADD',a,b);su=lambda a,b:M('SUBTRACT',a,b);mu=lambda a,b:M('MULTIPLY',a,b);dv=lambda a,b:M('DIVIDE',a,b);co=lambda a:M('COSINE',a);si=lambda a:M('SINE',a)
    def sw(k,f,t):
        n=N.new('GeometryNodeSwitch');n.input_type='FLOAT';L.new(k,n.inputs[0]);lig(f,n.inputs[1]);lig(t,n.inputs[2]);return n.outputs[0]
    def at(nome,tp='FLOAT'):n=N.new('GeometryNodeInputNamedAttribute');n.data_type=tp;n.inputs['Name'].default_value=nome;return n.outputs['Attribute']
    def lt(a,b):n=N.new('FunctionNodeCompare');n.data_type='FLOAT';n.operation='LESS_THAN';lig(a,n.inputs[0]);lig(b,n.inputs[1]);return n.outputs[0]
    def xyz(*v):
        n=N.new('ShaderNodeCombineXYZ');[lig(a,s) for a,s in zip(v,n.inputs)];return n.outputs[0]
    oi=N.new('GeometryNodeObjectInfo');oi.transform_space=cf['esp'];L.new(gi.outputs[cf['ob']],oi.inputs['Object']);sp=N.new('ShaderNodeSeparateXYZ');L.new(oi.outputs['Location'],sp.inputs[0]);d=sw(gi.outputs[cf['seg']],gi.outputs['Posição à mão'],sp.outputs[cf['cmp']])
    d0=d
    if esp:d=mu(d,-1.)
    u=at('circuito');af=at('afastamento');cx,cz=map(float,c.c1);ex,ez=map(float,c.c2);r1,r2,tb=float(c.r1),float(c.r2),float(c.tb)
    vx=ad(d,c.ax-cx);vz=c.Z-cz;D=M('SQRT',ad(mu(vx,vx),vz*vz),0.,'da roda da esquerda ao carro');th=ad(M('ARCTAN2',vz,vx),M('ARCCOSINE',dv(r1,D)));L1=M('SQRT',su(mu(D,D),r1*r1));A1=mu(su(tb+2*math.pi,th),r1)
    nx,nz=co(th),si(th);s1=ad(r1,af);q=dv(u,L1);ax=ad(d,c.ax);sec=[]
    sec.append((ad(ad(ax,mu(q,su(ad(mu(nx,r1),cx),ax))),mu(nx,af)),ad(ad(c.Z,mu(q,su(ad(mu(nz,r1),cz),c.Z))),mu(nz,af))))
    t=ad(th,dv(su(u,L1),r1));sec.append((ad(mu(co(t),s1),cx),ad(mu(si(t),s1),cz)))
    b=ad(L1,A1);w=su(u,b);nb=c.nb;sec.append((ad(ad(mu(w,c.d2[0]),c.B1[0]),mu(af,nb[0])),ad(ad(mu(w,c.d2[1]),c.B1[1]),mu(af,nb[1]))))
    t=ad(dv(su(w,c.L2),r2),tb);s2=ad(r2,af);sec.append((ad(mu(co(t),s2),ex),ad(mu(si(t),s2),ez)))
    X=su(ad(d,c.bx+c.UB(0)),u);Z=ad(af,c.Z);lim=[L1,b,ad(b,c.L2),ad(b,c.L2+c.A2)]
    for l,(x,z) in reversed(list(zip(lim,sec))):k=lt(u,l);X=sw(k,X,x);Z=sw(k,Z,z)
    if esp:X=mu(X,-1.)
    po=N.new('GeometryNodeInputPosition');se=N.new('ShaderNodeSeparateXYZ');L.new(po.outputs[0],se.inputs[0]);cor=at('corre','BOOLEAN')
    s_=N.new('GeometryNodeSetPosition');L.new(gi.outputs['Geometry'],s_.inputs['Geometry']);L.new(xyz(sw(cor,ad(se.outputs[0],d0),X),sw(cor,se.outputs[1],Z),se.outputs[2]),s_.inputs['Position']);jo=N.new('GeometryNodeJoinGeometry');L.new(s_.outputs[0],jo.inputs[0])
    for ob,ce,r,K in rodas:
        a=sw(gi.outputs['Rodar as polias'],0.,dv(mu(d,-1.),r));o=N.new('GeometryNodeObjectInfo');o.transform_space='ORIGINAL';o.inputs['Object'].default_value=ob;o.inputs['As Instance'].default_value=True
        t1=N.new('GeometryNodeTransform');L.new(o.outputs['Geometry'],t1.inputs['Geometry']);t1.inputs['Translation'].default_value=(0,0,K.translation.z);t1.inputs['Rotation'].default_value=K.to_euler()[:]
        t2=N.new('GeometryNodeTransform');L.new(t1.outputs[0],t2.inputs['Geometry']);L.new(xyz(0.,0.,a),t2.inputs['Rotation']);t2.inputs['Translation'].default_value=(float(ce[0]),float(ce[1]),0);L.new(t2.outputs[0],jo.inputs[0])
    L.new(jo.outputs[0],go.inputs[0])
    for i,n in enumerate(N):n.location=(i%12*190,-(i//12)*200)
    gi.location.x=-300;go.location=(2400,0)
S=' (16 dentes)';MA={};NV='Polia GT2 16T furo 5'
for k,cf in CF.items():
    m=MA[k]=cf['c'].malha();nome=cf['obj']+S;bpy.ops.wm.open_mainfile(filepath=B+f"pecas/correias/{cf['peca']}.blend");D=bpy.data;o=D.objects[cf['obj']];V=m['V'].copy()
    if k=='Y':V[:,0]*=-1
    me=D.meshes.new('n');me.from_pydata(V.tolist(),[],m['F'])
    for x in o.data.materials:me.materials.append(x)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);print(k,'abertas',sum(not e.is_manifold for e in bm.edges),'vol',round(bm.calc_volume(signed=True)))
    for e in bm.edges:e.smooth=bool(e.is_manifold and e.calc_face_angle()<.25)
    for f in bm.faces:f.smooth=True
    bm.to_mesh(me)
    for n,tp,v in(('circuito','FLOAT',m['u']),('afastamento','FLOAT',m['af']),('corre','BOOLEAN',m['corre'])):me.attributes.new(n,tp,'POINT').data.foreach_set('value',np.asarray(v).astype(bool if tp=='BOOLEAN' else np.float32))
    u=o.data;o.data=me;D.meshes.remove(u);me.name=nome
    for c in D.collections:
        if c.library is None and c.name==cf['obj']:c.name=nome
    o.name=nome;t=D.texts[0];t.name='Anexo '+nome;t.write('\n\nVersão para a máquina preta, com a polia da Anet no motor (2027-01-01): 16 dentes na polia, %d dentes na correia, %.0f mm. Desenhada com o eixo a zero.\n'%(m['n'],m['L']));bpy.ops.wm.save_as_mainfile(filepath=B+f"pecas/correias/{cf['peca']}_16t.blend",compress=True,relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=B+'correias.blend');D=bpy.data;SC=D.scenes[0].collection
def liga(f,n):
    with D.libraries.load('//'+f,link=True,relative=True) as(a,b):assert n in a.meshes,(f,a.meshes[:]);b.meshes=[n]
    return b.meshes[0]
PO=liga('pecas/comuns/polia_gt2_16t.blend',NV)
for k,cf in CF.items():
    c0=D.collections['CORREIA '+k];c1=D.collections.new('CORREIA '+k+' - 16 dentes');SC.children.link(c1);d0=D.collections['CORREIA '+k+' - peças que andam'];d1=D.collections.new('CORREIA '+k+' - 16 dentes - peças que andam');SC.children.link(d1);c=cf['c']
    o=D.objects[cf['obj']];MW=o.matrix_world.copy()
    for w in list(c0.objects):
        if w.type!='MESH':continue
        q=w.copy();c1.objects.link(q);q.name=w.name.replace('20T','16T') if 'Polia' in w.name else w.name+S
        if 'Polia' in w.name:
            q.data=PO;dent=MA[k]['dent'];ce=c.c1;v=dent-ce;i=np.where((abs(np.linalg.norm(v,axis=1)-cg.R16)<4e-3)&(abs(v[:,1])<4))[0];i=i[len(i)//2];e=v[i]/np.linalg.norm(v[i]);sg=-1 if k=='Y' else 1
            ez=w.matrix_world.to_3x3().col[2].normalized();ax=(MW.to_3x3()@Vector((sg*e[0],e[1],0))).normalized();m=Matrix((ax,ez.cross(ax),ez)).transposed().to_4x4();m.translation=w.matrix_world.translation;q.matrix_world=m;print(q.name,m.translation)
    b=o.copy();b.data=liga(f"pecas/correias/{cf['peca']}_16t.blend",cf['obj']+S);b.name=cf['obj']+S;d1.objects.link(b);mm=next(m for m in b.modifiers if m.type=='NODES');g=mm.node_group.copy();g.name=cf['grupo']+S;mm.node_group=g;mm.name=cf['grupo']+S;grupo(g,cf,[],k=='Y')
D.texts['Anexo'].write("""

CORREIAS PARA A MÁQUINA PRETA (2027-01-01): polias da Anet nos motores, 16 dentes, 100 passos/mm
Coleções "CORREIA X - 16 dentes" e "CORREIA Y - 16 dentes", com os mesmos rolos, parafuso e inserto. As correias que andam são "Correia X GT2 6 mm (16 dentes)", %d dentes, %.0f mm, e "Correia Y GT2 6 mm (16 dentes)", %d dentes, %.0f mm.
Desvio do lado do motor: 0,37 mm no X e 1,27 mm no Y; no rolo, zero. As peças impressas são as mesmas da máquina dourada.
No modificador, "Carro" é o EXTRUSOR da mesma máquina (lê a posição X em relação à correia) e "Mesa" é a mesa da mesma máquina (lê só a posição Y).
"""%(MA['X']['n'],MA['X']['L'],MA['Y']['n'],MA['Y']['L']));bpy.ops.wm.save_mainfile(compress=True)
