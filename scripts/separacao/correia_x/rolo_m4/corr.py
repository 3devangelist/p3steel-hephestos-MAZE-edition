# correias.blend, correia_x.blend, correia_y.blend: correias pelo rolo liso de 18 mm, para as duas direções
exec(open('/tmp/w/m4a.py').read().split('# ---- biblioteca')[0])
sys.path.insert(0,'/tmp/w');import cg
from mathutils import Matrix
CF=dict(X=dict(c=cg.X,peca='correia_x',obj='Correia X GT2 6 mm',grupo='Correia X - acompanha o carro',seg='Seguir o carro',ob='Carro',d1='Ligado, lê a posição X do objeto Carro. Desligado, usa a posição à mão',d2='O EXTRUSOR, que anda no X',d3='Posição X do extrusor, em mm',esp='RELATIVE',cmp='X'),
 Y=dict(c=cg.Y,peca='correia_y',obj='Correia Y GT2 6 mm',grupo='Correia Y - acompanha a mesa',seg='Seguir a mesa',ob='Mesa',d1='Ligado, lê a posição Y do objeto Mesa. Desligado, usa a posição à mão',d2='Objeto que anda no Y',d3='Posição Y da mesa, em mm. Curso de -126,5 a 108,5',esp='ORIGINAL',cmp='Y'))
def grupo(g,cf,rodas):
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
    u=at('circuito');af=at('afastamento');cx,cz=map(float,c.c1);ex,ez=map(float,c.c2);r1,r2,tb=float(c.r1),float(c.r2),float(c.tb)
    vx=ad(d,c.ax-cx);vz=c.Z-cz;D=M('SQRT',ad(mu(vx,vx),vz*vz),0.,'da roda da esquerda ao carro');th=ad(M('ARCTAN2',vz,vx),M('ARCCOSINE',dv(r1,D)));L1=M('SQRT',su(mu(D,D),r1*r1));A1=mu(su(tb+2*math.pi,th),r1)
    nx,nz=co(th),si(th);s1=ad(r1,af);q=dv(u,L1);ax=ad(d,c.ax);sec=[]
    sec.append((ad(ad(ax,mu(q,su(ad(mu(nx,r1),cx),ax))),mu(nx,af)),ad(ad(c.Z,mu(q,su(ad(mu(nz,r1),cz),c.Z))),mu(nz,af))))
    t=ad(th,dv(su(u,L1),r1));sec.append((ad(mu(co(t),s1),cx),ad(mu(si(t),s1),cz)))
    b=ad(L1,A1);w=su(u,b);nb=c.nb;sec.append((ad(ad(mu(w,c.d2[0]),c.B1[0]),mu(af,nb[0])),ad(ad(mu(w,c.d2[1]),c.B1[1]),mu(af,nb[1]))))
    t=ad(dv(su(w,c.L2),r2),tb);s2=ad(r2,af);sec.append((ad(mu(co(t),s2),ex),ad(mu(si(t),s2),ez)))
    X=su(ad(d,c.bx+c.UB(0)),u);Z=ad(af,c.Z);lim=[L1,b,ad(b,c.L2),ad(b,c.L2+c.A2)]
    for l,(x,z) in reversed(list(zip(lim,sec))):k=lt(u,l);X=sw(k,X,x);Z=sw(k,Z,z)
    po=N.new('GeometryNodeInputPosition');se=N.new('ShaderNodeSeparateXYZ');L.new(po.outputs[0],se.inputs[0]);cor=at('corre','BOOLEAN')
    s_=N.new('GeometryNodeSetPosition');L.new(gi.outputs['Geometry'],s_.inputs['Geometry']);L.new(xyz(sw(cor,ad(se.outputs[0],d),X),sw(cor,se.outputs[1],Z),se.outputs[2]),s_.inputs['Position']);jo=N.new('GeometryNodeJoinGeometry');L.new(s_.outputs[0],jo.inputs[0])
    for ob,ce,r,K in rodas:
        a=sw(gi.outputs['Rodar as polias'],0.,dv(mu(d,-1.),r));o=N.new('GeometryNodeObjectInfo');o.transform_space='ORIGINAL';o.inputs['Object'].default_value=ob;o.inputs['As Instance'].default_value=True
        t1=N.new('GeometryNodeTransform');L.new(o.outputs['Geometry'],t1.inputs['Geometry']);t1.inputs['Translation'].default_value=(0,0,K.translation.z);t1.inputs['Rotation'].default_value=K.to_euler()[:]
        t2=N.new('GeometryNodeTransform');L.new(t1.outputs[0],t2.inputs['Geometry']);L.new(xyz(0.,0.,a),t2.inputs['Rotation']);t2.inputs['Translation'].default_value=(float(ce[0]),float(ce[1]),0);L.new(t2.outputs[0],jo.inputs[0])
    L.new(jo.outputs[0],go.inputs[0])
    for i,n in enumerate(N):n.location=(i%12*190,-(i//12)*200)
    gi.location.x=-300;go.location=(2400,0)
MA={}
for k,cf in CF.items():
    m=MA[k]=cf['c'].malha();bpy.ops.wm.open_mainfile(filepath=B+f"pecas/correias/{cf['peca']}.blend");D=bpy.data;o=D.objects[cf['obj']];me=D.meshes.new('n');me.from_pydata(m['V'].tolist(),[],m['F'])
    for x in o.data.materials:me.materials.append(x)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);print(k,'abertas',sum(not e.is_manifold for e in bm.edges),'vol',round(bm.calc_volume(signed=True)))
    for e in bm.edges:e.smooth=bool(e.is_manifold and e.calc_face_angle()<.25)
    for f in bm.faces:f.smooth=True
    bm.to_mesh(me)
    for n,tp,v in(('circuito','FLOAT',m['u']),('afastamento','FLOAT',m['af']),('corre','BOOLEAN',m['corre'])):me.attributes.new(n,tp,'POINT').data.foreach_set('value',np.asarray(v).astype(bool if tp=='BOOLEAN' else np.float32))
    u=o.data;n=u.name;o.data=me;D.meshes.remove(u);me.name=n;D.texts[0].write('\nRefeita para o rolo liso de 18 mm de Ricardo (2027-01-01), com a polia do motor de 20 dentes: %d dentes, %.0f mm. Desenhada com o eixo a zero.\n'%(m['n'],m['L']));bpy.ops.wm.save_mainfile(compress=True)
bpy.ops.wm.open_mainfile(filepath=B+'correias.blend');D=bpy.data
with D.libraries.load('//pecas/comuns/rolo_tensor_liso_m4.blend',link=True,relative=True) as(a,b):b.meshes=list(a.meshes)
with D.libraries.load('//biblioteca.blend',link=True,relative=True) as(a,b2):b2.objects=['Parafuso M4x16','Inserto M4x4']
for k,cf in CF.items():
    o=D.objects[cf['obj']];MW=o.matrix_world.copy();c=cf['c'];ro=D.objects[f'Rolo tensor {k} - GT2 20T furo 3'];po=D.objects[f'Polia motor {k} - GT2 20T furo 5'];ro.data=b.meshes[0];ro.name=f'Rolo tensor {k} - liso 18x8,45 furo 4';dent=MA[k]['dent'];rod=[]
    for w,ce,r in((po,c.c1 if k=='X' else c.c2,cg.R20),(ro,c.c2 if k=='X' else c.c1,cg.RS)):
        q=dent-ce;i=np.where((abs(np.linalg.norm(q,axis=1)-r)<4e-3)&(abs(q[:,1])<5))[0];i=i[len(i)//2];e=q[i]/np.linalg.norm(q[i]);ez=w.matrix_world.to_3x3().col[2].normalized();tr=w.matrix_world.translation.copy()
        p=MW@Vector((ce[0],ce[1],0));ax=MW.to_3x3()@Vector((e[0],e[1],0))
        if k=='X':p.y=tr.y if w is po else -15.6
        else:p.x=tr.x if w is po else .15
        m=Matrix((ax,ez.cross(ax),ez)).transposed().to_4x4();m.translation=p;w.matrix_world=m;rod.append((w,ce,r,MW.inverted()@m));print(w.name,p)
    g=D.node_groups[cf['grupo']];grupo(g,cf,rod)
    for s in g.interface.items_tree:
        if s.name=='Posição à mão':s.default_value=0.
    sk(next(m for m in o.modifiers if m.type=='NODES'),'Posição à mão',0.)
for n,novo,peca,x in(('Rolo tensor Y - Parafuso M3x16','Rolo tensor Y - Parafuso M4x16',b2.objects[0],-6.),('Rolo tensor Y - Inserto M3x4 Voron','Rolo tensor Y - Inserto M4x4',b2.objects[1],10.)):
    w=D.objects[n];w.data.vertices[0].co=w.matrix_world.inverted()@Vector((x,-193.5,27.852));w.name=w.data.name=novo;sk(w.modifiers[0],'Peça da biblioteca',peca)
t=D.texts['Anexo'];s=t.as_string()
for a,bb in(('  Rolos tensores: 20 dentes, furo de 3 mm, 8,5 mm de largura, 16 mm de diâmetro (medidas assumidas).','  Rolos tensores: os de Ricardo, lisos, furo de 4 mm, 8,45 de largura, 18 de diâmetro, canal de 11,78 (medidos por ele, 2027-01-01).'),
 ('Polia e rolo têm o eixo a Z 220,22, por isso os dois ramos são paralelos aos varões. ','O ramo preso ao carro sai a direito para o rolo. Do lado do motor desvia 0,90 mm com a polia de 20 dentes da Hephestos (0,37 mm com a de 16 da Anet). ')):
    assert s.count(a)==1,a;s=s.replace(a,bb)
import re
s=re.sub(r'  Eixo do rolo X: .*\n','  Eixo do rolo X: M4x16 de embeber e inserto CNC Kitchen M4x4. Eixo do rolo Y: M4x16 e inserto M4x4, no suporte impresso (em eixo_y.blend).\n',s);s=re.sub(r'  Correia do Y paralela aos varões.*\n','  Correia do Y: o ramo preso à mesa é paralelo aos varões. Rolo com o eixo a Z 27,852 e polia do motor a Z 28,38.\n',s);s=re.sub(r'O comprimento é sempre o mesmo: \d+ dentes, \d+ mm','O comprimento é sempre o mesmo: %d dentes, %.0f mm'%(MA['X']['n'],MA['X']['L']),s)
t.clear();t.write(s);bpy.ops.wm.save_mainfile(compress=True)
