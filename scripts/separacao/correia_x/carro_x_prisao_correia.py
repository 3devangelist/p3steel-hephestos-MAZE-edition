# bear_carro_x.blend: prisão da correia do X à altura da polia de 20 dentes, pontas à volta de filamento (Geometry Nodes)
import bpy,sys,math,bmesh,numpy as np
sys.path.insert(0,'/tmp/w');import cx
F='/tmp/w/x1/pecas/extrusor/bear_carro_x.blend';NOME='Carro X Bear - Prisão da correia'
bpy.ops.wm.open_mainfile(filepath=F);D=bpy.data;o=D.objects['Bear - Carro X'];X0,Y0,Z0=o.matrix_world.translation;print(o.matrix_world,[round(x,1) for x in o['direcao_impressao']])
s0,XR,_,_=cx.resolve()
g=D.node_groups.new(NOME,'GeometryNodeTree');g.is_modifier=True;I=g.interface;nn=g.nodes.new;L=g.links.new
I.new_socket('Peça',in_out='OUTPUT',socket_type='NodeSocketGeometry');I.new_socket('Peça',in_out='INPUT',socket_type='NodeSocketGeometry')
k=I.new_socket('Prisão com filamento',in_out='INPUT',socket_type='NodeSocketBool');k.default_value=True;k.description='Desligado: o pente original da Bear, feito para polia de 16 dentes'
for a,v,mn,mx,d in(('Altura da linha da correia (mm)',round(cx.ZM,3),225.2,227,'Eixo do motor (220,22) mais o raio primitivo: 226,586 com 20 dentes; 225,313 com 16'),('Folga no dorso (mm)',.1,0,.3,'Entre as costas da correia e o teto do canal'),('Altura da ranhura dupla (mm)',2.24,2.1,2.6,'Correia dobrada, dentes com dentes: 2,02 mm'),('Diâmetro da caixa do laço (mm)',4.9,4.6,5.4,'Laço com filamento de 1,75 mm: 4,5 mm'),('Largura dos vales (mm)',1.2,1.1,1.4,'Dente da correia: 1,1 mm na base')):
    k=I.new_socket(a,in_out='INPUT',socket_type='NodeSocketFloat');k.default_value=v;k.min_value=mn;k.max_value=mx;k.description=d
gi=nn('NodeGroupInput');go=nn('NodeGroupOutput');_,lig,zm,fo,al,di,lv=gi.outputs[:7]
def put(s,v):
    if isinstance(v,bpy.types.NodeSocket):L(v,s)
    else:s.default_value=v
def M(op,a,b):
    m=nn('ShaderNodeMath');m.operation=op;put(m.inputs[0],a);put(m.inputs[1],b);return m.outputs[0]
add=lambda a,b:M('ADD',a,b);sub=lambda a,b:M('SUBTRACT',a,b);mul=lambda a,b:M('MULTIPLY',a,b)
def V(x,y,z):
    c=nn('ShaderNodeCombineXYZ');[put(s,v) for s,v in zip(c.inputs,(x,y,z))];return c.outputs[0]
def tr(G,t,r=(0,0,0)):
    n=nn('GeometryNodeTransform');L(G,n.inputs['Geometry']);put(n.inputs['Translation'],t);n.inputs['Rotation'].default_value=r;return n.outputs[0]
def box(x0,x1,y0,y1,z0,z1):
    c=nn('GeometryNodeMeshCube');put(c.inputs['Size'],V(x1-x0,y1-y0,sub(z1,z0)));return tr(c.outputs[0],V((x0+x1)/2,(y0+y1)/2,mul(add(z0,z1),.5)))
YA,YF=-19.,-12.4;YC=-12.;E0,E1=-23.9,28.1
ve=[o.matrix_world@v.co for v in o.data.vertices];print('faces',min(v.x for v in ve),max(v.x for v in ve));E0=min(v.x for v in ve);E1=max(v.x for v in ve)
teto=add(zm,add(cx.BK-cx.PLD,fo));chao=sub(teto,al);topo=sub(zm,cx.PLD+.016);vale=sub(topo,.97)
fill=box(E0,E1,YA-.05,YF,222.95,227.65)
P=[box(E0-1,E1+1,YA,YC,topo,teto)]                         # canal do dorso
q=cx.malha(XR,s0)[6];d=q[q[:,1]>cx.ZM-.05][:,0];d=d[(d>E0-.5)&(d<E1+.5)];FE,FD=cx.XL-6.85,XR+6.85
esq=sorted(d[d<FE-.8]);dr=sorted(d[d>FD+.8]);print('vales',np.round(esq,2),np.round(dr,2))
for x in esq+dr:
    c=nn('GeometryNodeMeshCube');put(c.inputs['Size'],V(lv,YC-YA,sub(add(topo,.1),vale)));P.append(tr(c.outputs[0],V(float(x),(YA+YC)/2,mul(add(add(topo,.1),vale),.5))))
zc=add(chao,mul(al,.5));r=mul(di,.5)
for pin,s,fim in((cx.XL,1,FE),(XR,-1,FD)):
    pin=float(pin);P.append(box(min(pin,fim),max(pin,fim),YA,YC,chao,teto))
    j=nn('GeometryNodeJoinGeometry');c=nn('GeometryNodeMeshCylinder');c.inputs['Vertices'].default_value=64;put(c.inputs['Radius'],r);c.inputs['Depth'].default_value=YC-YA;L(tr(c.outputs[0],V(pin,(YA+YC)/2,zc),(math.pi/2,0,0)),j.inputs[0])
    c=nn('GeometryNodeMeshCube');put(c.inputs['Size'],V(.02,YC-YA,al));L(tr(c.outputs[0],V(sub(pin,mul(add(r,.05),s)),(YA+YC)/2,zc)),j.inputs[0]);h=nn('GeometryNodeConvexHull');L(j.outputs[0],h.inputs[0]);P.append(h.outputs[0])
u=nn('GeometryNodeMeshBoolean');u.operation='UNION';u.solver='MANIFOLD'
for p in P:L(p,u.inputs['Mesh 2'])
w=lambda G:tr(G,(-X0,Z0,-Y0),(math.pi/2,0,0))
f=nn('GeometryNodeMeshBoolean');f.operation='UNION';f.solver='MANIFOLD';L(gi.outputs[0],f.inputs['Mesh 2']);L(w(fill),f.inputs['Mesh 2'])
b=nn('GeometryNodeMeshBoolean');b.operation='DIFFERENCE';b.solver='MANIFOLD';L(f.outputs[0],b.inputs['Mesh 1']);L(w(u.outputs[0]),b.inputs['Mesh 2'])
sm=nn('GeometryNodeSetMaterial');L(b.outputs[0],sm.inputs['Geometry']);mt=next(i.default_value for i in [0] ) if 0 else None
m0=o.modifiers[0];mi=next(i.identifier for i in m0.node_group.interface.items_tree if i.name=='Material' and i.in_out=='INPUT');sm.inputs['Material'].default_value=getattr(m0.properties.inputs,mi).value
ss=nn('GeometryNodeSetShadeSmooth');L(sm.outputs[0],ss.inputs[0]);[setattr(q_,'default_value',False) for q_ in ss.inputs if q_.name=='Shade Smooth']
sw=nn('GeometryNodeSwitch');sw.input_type='GEOMETRY';L(lig,sw.inputs[0]);L(gi.outputs[0],sw.inputs[1]);L(ss.outputs[0],sw.inputs[2]);L(sw.outputs[0],go.inputs[0])
for i,n in enumerate(g.nodes):n.location=(i%12*190,-(i//12)*240)
def ver(t):
    bpy.context.view_layer.update();me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();bm=bmesh.new();bm.from_mesh(me);ab=sum(not e.is_manifold for e in bm.edges);print(t,len(me.vertices),'abertas',ab,'vol',round(bm.calc_volume(),1));return me
ver('antes');m=o.modifiers.new(NOME,'NODES');m.node_group=g;me=ver('depois')
t=D.texts[0];t.write('''
PRISÃO DA CORREIA DO X (2027-01-01, pedido do Ricardo: o mesmo tratamento da correia do Y)
  Modificador "Carro X Bear - Prisão da correia"; desligado, volta ao pente original. A malha da Bear não foi alterada.
  O pente da Bear está à altura de uma polia de 16 dentes. Aqui subiu 1,24 mm, para a correia sair direita para polia e rolo de 20 dentes. Com polias de 16, pôr a entrada "Altura da linha da correia" em 225,313.
  Cada ponta assenta os dentes no pente (7 vales), dá a volta a 6,4 mm de filamento de 1,75 mm e volta para trás cerca de 6 mm, dentes com dentes. O laço fica na caixa e não passa na ranhura.
  Montar: fazer os dois laços fora da peça, encaixar de lado, pela parte de trás, e fechar com a traseira do carro. Esticar no esticador do X. Não testado em peça impressa.
''')
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_mainfile(compress=True)
