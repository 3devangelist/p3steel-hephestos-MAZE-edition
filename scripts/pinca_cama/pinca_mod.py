import bpy,math,numpy as np,trimesh,pickle
s=open('pinca.py').read();s=s[:s.index("add('pinca','azul','Pinça baixo'")]
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
src0=open('parts.py').read().split("# 1 --- tampa")[0].replace("s=48):","s=128):").replace("quad_segs=8","quad_segs=24").replace("open('geo.pkl','rb')","open('geo3.pkl','rb')")
r("src=open('parts.py').read().split(\"# 1 --- tampa\")[0];exec(src)","exec(src0)")
r("baixo=D(baixo,C([XC,78+20,ZM],'y',RM,40),B([XC-RM,78,ZM],[XC+RM,118,ZC]))","")
r("baixo=D(baixo,C([XC,64+10,ZP],'y',2.1,20),co,C([-34,YP,ZS],'x',3.0,6),C([-45,YP,ZS],'x',1.0,17),","baixo=D(baixo,co,C([-34,YP,ZS],'x',3.0,6),")
r("ab=D(ab,C([XC,80,58.1],'y',3.5,60))","")
r("baixo=D(baixo,*[C([x,y,55],'z',1.0,9.6) for x,y in P1],*[C([x,y,55.4],'z',1.0,9.4) for x,y in P2])","")
exec(s)
RB='/tmp/w/mod3/blender/'
def abrir():
    bpy.ops.wm.open_mainfile(filepath=RB+'pecas/eixo_y/suporte_rolo_y.blend')
    c=bpy.data.collections['Suporte impresso do rolo Y'];print('props',dict(c.items()),[ (x.name,x.filepath) for x in bpy.data.libraries])
    for o in list(c.objects):bpy.data.objects.remove(o)
    for g in list(bpy.data.node_groups):
        if not g.library:bpy.data.node_groups.remove(g)
    return c
class N:
    def __init__(q,nome):
        q.t=bpy.data.node_groups.new(nome,'GeometryNodeTree');q.t.is_modifier=True;q.i=q.t.interface
        q.i.new_socket('Peça',in_out='INPUT',socket_type='NodeSocketGeometry');q.x=0
    def inp(q,n,d,desc,a,b):
        k=q.i.new_socket(n,in_out='INPUT',socket_type='NodeSocketFloat');k.default_value=d;k.min_value=a;k.max_value=b;k.description=desc
    def go(q):q.i.new_socket('Peça',in_out='OUTPUT',socket_type='NodeSocketGeometry');q.gi=q.n('NodeGroupInput');q.cortes=[]
    def n(q,ty,**k):
        m=q.t.nodes.new(ty);m.location=(q.x%1600,-(q.x//1600)*260);q.x+=200
        for a,b in k.items():setattr(m,a,b)
        return m
    def l(q,a,b):q.t.links.new(a,b)
    def ma(q,op,a,b):
        m=q.n('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)):m.inputs[i].default_value=v
            else:q.l(v,m.inputs[i])
        return m.outputs[0]
    def vec(q,x,y,z):
        m=q.n('ShaderNodeCombineXYZ')
        for i,v in enumerate((x,y,z)):
            if isinstance(v,(int,float)):m.inputs[i].default_value=v
            else:q.l(v,m.inputs[i])
        return m.outputs[0]
    def cil(q,raio,comp,pos,rot,lados=96):
        c=q.n('GeometryNodeMeshCylinder');c.inputs['Vertices'].default_value=lados;q.l(raio,c.inputs['Radius']);c.inputs['Depth'].default_value=comp
        t=q.n('GeometryNodeTransform');q.l(c.outputs['Mesh'],t.inputs['Geometry']);t.inputs['Rotation'].default_value=rot;q.l(pos,t.inputs['Translation']);q.cortes.append(t.outputs[0])
    def cubo(q,tam,pos):
        c=q.n('GeometryNodeMeshCube');q.l(tam,c.inputs['Size']);t=q.n('GeometryNodeTransform');q.l(c.outputs['Mesh'],t.inputs['Geometry']);q.l(pos,t.inputs['Translation']);q.cortes.append(t.outputs[0])
    def fim(q,mat):
        b=q.n('GeometryNodeMeshBoolean',operation='DIFFERENCE');b.solver='MANIFOLD';q.l(q.gi.outputs[0],b.inputs[0])
        for c in q.cortes:q.l(c,b.inputs[1])
        w=q.n('GeometryNodeMergeByDistance');q.l(b.outputs[0],w.inputs[0]);w.inputs['Distance'].default_value=.001;t=q.n('GeometryNodeTriangulate');q.l(w.outputs[0],t.inputs[0]);m=q.n('GeometryNodeSetMaterial');q.l(t.outputs[0],m.inputs[0]);m.inputs['Material'].default_value=mat;o=q.n('NodeGroupOutput');q.l(m.outputs[0],o.inputs[0])
def canal(g,ate=None):
    d=g.gi.outputs['Canal do molho (mm)'];ra=g.ma('DIVIDE',d,2.);zc=g.ma('ADD',ra,54.6)
    g.cil(ra,40.,g.vec(XC,98.,zc),(math.pi/2,0,0),128)
    if ate:g.cubo(g.vec(d,40.,g.ma('SUBTRACT',ate,zc)),g.vec(XC,98.,g.ma('MULTIPLY',g.ma('ADD',zc,ate),.5)))
DC='Diâmetro do canal com a pinça fechada (0,6 mm entre as peças). 7 aperta um molho de 7 a 7,7 mm. Pôr o mesmo valor na base e na abraçadeira.'
NOTA='''%s
Peça singular, tipo "Imprimir". Está nas coordenadas da máquina, com a mesa em 0, e anda com a mesa.
As notas do desenho estão no Anexo da montagem eixo_y.blend.
'''
def peca(nome,arq,mesh,fn):
    c=abrir();c.name=nome;mt=[m for m in bpy.data.materials if m.name=='PEÇAS IMPRESSAS'][0];me=bpy.data.meshes.new(nome);me.from_pydata(np.asarray(mesh.vertices).tolist(),[],np.asarray(mesh.faces).tolist());me.materials.append(mt)
    o=bpy.data.objects.new(nome,me);c.objects.link(o)
    if fn:
        with bpy.data.libraries.load(RB+'biblioteca.blend',link=True,relative=True) as(a,b):b.node_groups=['Filete de entrada Bossard']
        g=N(nome);fn(g,b.node_groups[0]);g.fim(mt);m=o.modifiers.new(nome,'NODES');m.node_group=g.t
    t=bpy.data.texts['Anexo'];t.clear();t.write(NOTA%nome)
    bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());q=e.to_mesh();q.calc_loop_triangles();T=trimesh.Trimesh([v.co for v in q.vertices],[v.vertices for v in q.loop_triangles])
    print(nome,'fechada',T.is_watertight,'pecas',len(T.split()),'vol',round(T.volume,1),np.round(T.bounds,2).tolist(),[x.material.name for x in e.material_slots])
    bpy.ops.file.make_paths_relative();bpy.data.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath=RB+f'pecas/eixo_y/{arq}.blend',compress=True);print([l.filepath for l in bpy.data.libraries]);return T
def fb(g,fil):
    g.inp('Canal do molho (mm)',7.,DC,5,9.6);g.inp('Furo do tubo de PTFE (mm)',4.2,'Tubo 2x4 dos hotends: 4 mm por fora',3.8,5);g.inp('Furo dos parafusos Bossard (mm)',2.,'Bossard BN 2043 de 3 mm: 2 mm',1.5,3);g.inp('Filete na entrada (mm)',1.,'Guia o parafuso a abrir a rosca',.01,2);g.go()
    canal(g,60.);g.cil(g.ma('DIVIDE',g.gi.outputs['Furo do tubo de PTFE (mm)'],2.),20.,g.vec(XC,74.,ZP),(math.pi/2,0,0))
    ra=g.ma('DIVIDE',g.gi.outputs['Furo dos parafusos Bossard (mm)'],2.);F=[((x,y,54.95),10.1,(0,0,0),(x,y,56.1),(0,0,-1)) for x,y in P1]+[((x,y,55.4),9.4,(0,0,0),(x,y,59.7),(0,0,-1)) for x,y in P2]+[((-45,YP,ZS),17.,(0,math.pi/2,0),(-38.8,YP,ZS),(-1,0,0))]
    for p,L,ro,e,di in F:
        g.cil(ra,L,g.vec(*map(float,p)),ro,64)
        k=g.n('GeometryNodeGroup');k.node_tree=fil;k.inputs['Entrada (mm)'].default_value=e;k.inputs['Direção'].default_value=di;g.l(g.gi.outputs['Filete na entrada (mm)'],k.inputs['Filete (mm)']);g.l(g.gi.outputs['Furo dos parafusos Bossard (mm)'],k.inputs['Furo (mm)']);g.cortes.append(k.outputs[0])
def fa(g,fil):g.inp('Canal do molho (mm)',7.,DC,5,9.6);g.go();canal(g)
R={}
R['Pinça baixo']=peca('Pinça do cabo da cama - Base','pinca_cama_base',baixo,fb)
R['Pinça travessa']=peca('Pinça do cabo da cama - Travessa','pinca_cama_travessa',cima,None)
R['Pinça abraçadeira']=peca('Pinça do cabo da cama - Abraçadeira','pinca_cama_abracadeira',ab,fa)
pickle.dump({k:('p','',v.vertices,v.faces) for k,v in R.items()},open('pinca_mod.pkl','wb'))
