# Fins de curso X e Y (placa vermelha RepRap) e suportes impressos, em Geometry Nodes.
# Cria fins_de_curso.blend. Uso: python fazer_fins_de_curso.py <pasta blender do repositorio>
import bpy,sys,os,math
from mathutils import Matrix,Vector
P=os.path.abspath(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
S.unit_settings.system='METRIC';S.unit_settings.scale_length=.001;S.unit_settings.length_unit='MILLIMETERS'
S.render.engine='CYCLES'
OUT=os.path.join(P,'fins_de_curso.blend');bpy.ops.wm.save_as_mainfile(filepath=OUT)
with bpy.data.libraries.load(os.path.join(P,'biblioteca.blend'),link=True,relative=True) as(a,b):
    b.materials=[m for m in('PEÇAS IMPRESSAS','CRHOME','BLACK') if m in a.materials];b.objects=['Parafuso para plástico 3x12 embeber'];b.node_groups=['Parafuso para plástico, embeber (ecosyn plast)']
MAT={m.name:m for m in bpy.data.materials};P12=b.objects[0];GP=b.node_groups[0]
def mat(n,c,met=0,r=.45):
    m=bpy.data.materials.new(n);m.use_nodes=True;p=next(k for k in m.node_tree.nodes if k.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=met;p.inputs['Roughness'].default_value=r;m.diffuse_color=(*c,1);return m
VERM=mat('Fim de curso - PCB vermelha',(.55,.012,.015),0,.3);BR=mat('Fim de curso - ficha branca',(.85,.84,.8));SW=mat('Fim de curso - microswitch',(.02,.02,.022));EST=mat('Fim de curso - metal',(.75,.75,.77),1,.3)
class E:                                   # aritmetica -> nos Math
    def __init__(s,g,k):s.g=g;s.k=k
    def _o(s,op,b,rev=False):
        n=s.g.t.nodes.new('ShaderNodeMath');n.operation=op;x,y=(b,s) if rev else (s,b)
        for i,v in((0,x),(1,y)):s.g.put(v,n.inputs[i])
        return E(s.g,n.outputs[0])
    def __add__(s,b):return s._o('ADD',b)
    __radd__=__add__
    def __sub__(s,b):return s._o('SUBTRACT',b)
    def __rsub__(s,b):return s._o('SUBTRACT',b,True)
    def __mul__(s,b):return s._o('MULTIPLY',b)
    __rmul__=__mul__
    def __truediv__(s,b):return s._o('DIVIDE',b)
class G:
    def __init__(s,nome,desc):
        s.t=bpy.data.node_groups.new(nome,'GeometryNodeTree');s.t.is_modifier=True;s.t.description=desc;I=s.t.interface
        I.new_socket('Peça',in_out='OUTPUT',socket_type='NodeSocketGeometry');I.new_socket('Peça',in_out='INPUT',socket_type='NodeSocketGeometry');s.inn=s.t.nodes.new('NodeGroupInput');s.out=s.t.nodes.new('NodeGroupOutput')
    def inp(s,n,v,lo,hi,d=''):
        k=s.t.interface.new_socket(n,in_out='INPUT',socket_type='NodeSocketFloat');k.default_value=v;k.min_value=lo;k.max_value=hi;k.description=d
        return E(s,s.inn.outputs[n])
    def put(s,v,sock):
        if isinstance(v,E):s.t.links.new(v.k,sock)
        elif isinstance(v,(int,float)):sock.default_value=v
        else:s.t.links.new(v,sock)
    def n(s,t,**p):
        x=s.t.nodes.new(t)
        for k,v in p.items():setattr(x,k,v)
        return x
    def vec(s,x,y,z):
        c=s.n('ShaderNodeCombineXYZ')
        for i,v in enumerate((x,y,z)):s.put(v,c.inputs[i])
        return c.outputs[0]
    def tr(s,g,t=(0,0,0),r=(0,0,0)):
        k=s.n('GeometryNodeTransform');s.put(g,k.inputs[0]);s.put(s.vec(*t),k.inputs['Translation']);s.put(s.vec(*r),k.inputs['Rotation']);return k.outputs[0]
    def box(s,x0,x1,y0,y1,z0,z1):
        c=s.n('GeometryNodeMeshCube');s.put(s.vec(x1-x0,y1-y0,z1-z0),c.inputs['Size']);return s.tr(c.outputs[0],((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))
    def cil(s,p,eixo,L,d,d2=None,v=48):    # do ponto p, ao longo de +eixo, comprimento L
        c=s.n('GeometryNodeMeshCone');c.inputs['Vertices'].default_value=v;s.put(d/2,c.inputs['Radius Bottom']);s.put((d if d2 is None else d2)/2,c.inputs['Radius Top']);s.put(L,c.inputs['Depth'])
        r={'x':(0,math.pi/2,0),'-x':(0,-math.pi/2,0),'y':(-math.pi/2,0,0),'-y':(math.pi/2,0,0),'z':(0,0,0),'-z':(math.pi,0,0)}[eixo];return s.tr(c.outputs[0],p,r)
    def pol(s,pts,h):                      # contorno XY extrudido em +Z
        c=s.n('GeometryNodeCurvePrimitiveCircle');c.inputs['Resolution'].default_value=len(pts);ix=s.n('GeometryNodeInputIndex');w=s.n('GeometryNodeIndexSwitch',data_type='VECTOR')
        while len(w.index_switch_items)<len(pts):w.index_switch_items.new()
        s.put(ix.outputs[0],w.inputs[0])
        for i,q in enumerate(pts):s.put(s.vec(q[0],q[1],0),w.inputs[i+1])
        sp=s.n('GeometryNodeSetPosition');s.put(c.outputs[0],sp.inputs[0]);s.put(w.outputs[0],sp.inputs['Position'])
        f=s.n('GeometryNodeFillCurve');f.inputs['Mode'].default_value='N-gons';s.put(sp.outputs[0],f.inputs[0])
        e=s.n('GeometryNodeExtrudeMesh');e.inputs['Individual'].default_value=False;s.put(f.outputs[0],e.inputs[0]);s.put(s.vec(0,0,1),e.inputs['Offset']);s.put(h,e.inputs['Offset Scale'])
        fl=s.n('GeometryNodeFlipFaces');s.put(f.outputs[0],fl.inputs[0]);j=s.join(e.outputs[0],fl.outputs[0]);m=s.n('GeometryNodeMergeByDistance');s.put(j,m.inputs[0]);return m.outputs[0]
    def join(s,*g):
        j=s.n('GeometryNodeJoinGeometry')
        for x in g:s.t.links.new(x,j.inputs[0])
        return j.outputs[0]
    def dif(s,a,*bs):
        for b in bs:
            k=s.n('GeometryNodeMeshBoolean',operation='DIFFERENCE',solver='EXACT');s.put(a,k.inputs['Mesh 1']);s.put(b,k.inputs['Mesh 2']);a=k.outputs[0]
        return a
    def chan(s,g,c):
        b=s.n('GeometryNodeMeshBevel');s.put(g,b.inputs[0]);[s.put(c,b.inputs[k]) for k in('Start Left Offset','Start Right Offset','End Left Offset','End Right Offset')];return b.outputs[0]
    def mat(s,g,m):
        k=s.n('GeometryNodeSetMaterial');s.put(g,k.inputs[0]);k.inputs['Material'].default_value=m;return k.outputs[0]
    def fim(s,g):
        s.put(g,s.out.inputs[0])
        niv={}
        def lv(n):
            if n in niv:return niv[n]
            niv[n]=0;niv[n]=1+max([lv(l.from_node) for i in n.inputs for l in i.links]or[0]);return niv[n]
        q={}
        for n in s.t.nodes:lv(n)
        for n in s.t.nodes:l=niv[n];q[l]=q.get(l,0)+1;n.location=(l*190,-q[l]*170)
        return s.t
CO=[('Comprimento da placa',40,30,60,'Medir na placa'),('Largura da placa',16.5,10,30,'Medir na placa'),('Espessura da placa',1.6,.8,3,''),('Ponta da ficha ao 1.º furo',17.7,5,40,'Centro do furo entre a ficha e o microswitch'),('Distância entre furos',19,10,40,'Centro a centro. A bq desenhou 18,9; a ficha da 123-3D dá 20'),('Furos à aresta de trás',13.5,5,25,'Da aresta do lado das soldas ao centro dos furos')]
def comuns(g):return [g.inp(*c) for c in CO]
# ---- placa: x ao comprido (ficha em 0), y espessura (componentes em -y), z para a alavanca
g=G('Fim de curso RepRap (placa vermelha)','Placa com microswitch, medidas do modelo da bq Hephestos; confirmar na placa real')
C,L,T,F1,DF,FB=comuns(g);df=g.inp('Diâmetro dos furos',4,2.5,5);al=g.inp('Altura da ponta da alavanca',18.5,16.6,24,'Da aresta de trás. 21,5 solta; 18,5 é o ponto assumido em que dispara')
pcb=g.box(0,C,0,T,0,L);pcb=g.dif(pcb,*[g.cil((x,-1,FB),'y',T+2,df) for x in(F1,F1+DF)])
corpo=g.chan(g.box(F1+3.1,F1+16,-6,-.05,L-7.1,L),.3)
fi=g.dif(g.box(-3.3,7.7,-6.7,-.05,3.25,12.75),g.box(-4,3.5,-5.8,-1,4.2,11.8));pin=[g.box(-1.5,8,-3.7,-3.1,z-.3,z+.3) for z in(5.5,8,10.5)]
sd=g.inp('Saliência das soldas',1,.3,2.5,'No X as pontas das soldas têm de ficar com 1 mm ou menos: o varão passa por trás');sol=[g.cil((8.7,T-.01,z),'y',sd,1.8,.7,12) for z in(5.7,7.9,10.1)]+[g.cil((F1+q,T-.01,6.4),'y',sd,2,.8,12) for q in(4.55,9.55,14.55)]
per=[g.box(F1+q-.3,F1+q+.3,-3.4,-2.9,6.1,L-7) for q in(4.55,9.55,14.55)]+[g.box(F1+q-.3,F1+q+.3,-3.4,0,6.1,6.7) for q in(4.55,9.55,14.55)]
x0=F1+4.5;x1=F1+17.9;z0=L+.1;w=g.pol([(x0,z0),(x1,al-.35),(x1,al),(x0,z0+.35)],4.5);alav=g.tr(w,(0,-.9,0),(math.pi/2,0,0))
bot=g.cil((F1+7.5,-3.15,L-.2),'z',.8,2,None,16)
g1=g.fim(g.join(g.mat(pcb,VERM),g.mat(corpo,SW),g.mat(fi,BR),g.mat(g.join(alav,*pin,*sol,*per),EST),g.mat(bot,BR)))
IMP=MAT['PEÇAS IMPRESSAS']
def abre(g):return g.inp('Furo da rosca',2,1.5,3,'Parafuso Bossard BN 2043 de 3 mm direto no plástico'),g.inp('Passagem do parafuso',3.4,3,4),g.inp('Cabeça do parafuso',5.6,5,7),g.inp('Chanfro das arestas',.8,.1,1.2)
# ---- suporte X: coordenadas locais da placa (x para cima, y para a frente, z para o carro)
g=G('Suporte do fim de curso X','Entra no varao X de cima; a placa fica ao alto, por tras. A correia passa por dentro. Imprimir com o varao ao alto')
C,L,T,F1,DF,FB=comuns(g);fr,ps,cb,ch=abre(g);dv=g.inp('Diâmetro do varão',8.1,7.8,8.6)
VX,VY=28.4,6.6;y1=17.5
pts=[(15.5,T),(C+.6,T),(C+.6,11),(C-1.6,13.2),(34.6,13.2),(32,15.8),(32,y1),(-8.9,y1),(-10.9,y1-2),(-10.9,2.3),(-4.9,2.3),(-4.9,12.6),(15.5,12.6)]
s=g.chan(g.pol(pts,L-.4),ch);s=g.tr(s,(0,0,.4))
s=g.dif(s,g.cil((VX,VY,-1),'z',40,dv,None,96),g.box(VX-1.8,VX+1.8,T-1,3.2,-1,30),
  *[g.cil((x,T-1,FB),'y',7.6,fr) for x in(F1,F1+DF)],g.cil((VX,y1+1,8),'-y',12,fr),g.cil((-7.9,1.3,7.2),'y',6.6,fr),
  g.box(21.2,23.3,T-1,T+2.2,4.9,7.9),g.box(31.2,33.3,T-1,T+2.2,4.9,7.9))
g2=g.fim(g.mat(s,IMP))
# ---- calha do cabo X: base = parede do lado da chapa; x = X, y = Z, z = -Y
g=G('Calha do cabo do fim de curso X','Leva o cabo por tras do suporte do motor X e acaba debaixo do motor, com entalhes para fitas. Imprimir com a parede grande na mesa')
fr=g.inp('Passagem do parafuso',3.4,3,4);cb=g.inp('Cabeça do parafuso',5.6,5,7);pa=g.inp('Espessura da parede',1.2,.8,1.4);fi=g.inp('Largura da fita',4,2.5,6);ch=.3
wall=g.chan(g.pol([(13.8,-.15),(13.8,7.1),(-1,7.1),(-34.5,-1.8),(-54.4,-1.8),(-54.4,-8.8),(-35.5,-8.8),(-2,-.5)][::-1],pa),ch)
chao=g.pol([(.6,-.5),(.6,.8),(-1.6,.8),(-35.2,-7.5),(-38,-7.5),(-38,-8.8),(-35.5,-8.8),(-2,-.5)],3.1)
cx=g.dif(g.chan(g.box(0,14.4,-.5,7.5,0,8.7),ch),g.box(1.4,13,.9,9,1.25,5.7),g.box(-1,2,.9,9,1.25,3.3))
u=g.n('GeometryNodeMeshBoolean',operation='UNION',solver='EXACT')
for q in(wall,chao,cx):g.put(q,u.inputs['Mesh 2'])
s=g.dif(u.outputs[0],g.cil((7.2,4.7,-1),'z',5,6.4,None,40),g.cil((7.2,4.7,5),'z',5,fr),g.cil((7.2,4.7,5.6),'z',1.88,cb+.16,cb-3.6,40),
  *[g.box(x-fi/2,x+fi/2,a,b,-1,4) for x in(-44.5,-51) for a,b in((-3,0),(-9.5,-7.6))])
g4=g.fim(g.mat(s,IMP))
# ---- suporte Y: perfil no plano XY local (x = -Y, y = -Z) e comprido em Z (sentido de impressao)
g=G('Suporte do fim de curso Y','Aparafusado a dois furos de 3,2 mm que a chapa de tras ja tem. Guia do cabo por baixo, com tuneis para fitas. Imprimir de topo')
C,L,T,F1,DF,FB=comuns(g);fr,ps,cb,ch=abre(g);fc=g.inp('Distância entre os furos da chapa',31,20,60);p1=g.inp('1.º furo da chapa',-4,-20,30,'Posição ao comprido, a partir da ponta da ficha');gr=g.inp('Folga para as soldas',2.5,1,4);fz=g.inp('Placa à chapa de trás',1.3,.2,5,'Muda também o Y da placa e do suporte')
dc=g.inp('Diâmetro do cabo',4,2,6);fi=g.inp('Largura do túnel da fita',4.4,3,7)
yh=9.2;yb=15.7;cz=9.2;xa=p1-5.5;xb=C+.5
pts=[(0-fz,T),(3,T),(3+gr,T+gr),(10,T+gr),(10,T),(L,T),(L,yb-1.5),(L-1.5,yb),(0-fz,yb)]
s=g.chan(g.pol(pts,xb-xa),ch);s=g.tr(s,(0,0,40.5-xb))
def tunel(z):return g.dif(g.cil((cz,yb,z-fi/2),'z',fi,12.6),g.cil((cz,yb,z-fi/2-1),'z',fi+2,9))
s=g.dif(s,*[g.cil((FB,T-1,40.5-x),'y',7.6,fr) for x in(F1,F1+DF)],*[g.cil((-1-fz,yh,40.5-x),'x',9.8,fr) for x in(p1,p1+fc)],
  g.cil((cz,yb,-20),'z',90,dc+.4),*[tunel(z) for z in(6.5,34.5)])
g3=g.fim(g.mat(s,IMP))
# ---- cabos e fitas: curva + modificador
g=G('Cabo de três fios','Fios lado a lado ao longo da curva');df=g.inp('Diâmetro de cada fio',1.2,.6,2)
pf=g.join(*[ (lambda c,k:(g.put(df/2,c.inputs['Radius']),g.tr(c.outputs[0],(0,df*k,0)))[1])(g.n('GeometryNodeCurvePrimitiveCircle'),k) for k in(-1,0,1)])
cm=g.n('GeometryNodeCurveToMesh');g.put(g.inn.outputs[0],cm.inputs['Curve']);g.put(pf,cm.inputs['Profile Curve']);cm.inputs['Fill Caps'].default_value=True;PRT=mat('Cabo do fim de curso',(.02,.02,.025),0,.5);g5=g.fim(g.mat(cm.outputs[0],PRT))
g=G('Cabo redondo ou fita','Perfil retangular ao longo da curva');la=g.inp('Largura',2.5,.5,8);al=g.inp('Espessura',1.1,.3,8)
q=g.n('GeometryNodeCurvePrimitiveQuadrilateral');g.put(la,q.inputs['Width']);g.put(al,q.inputs['Height']);cm=g.n('GeometryNodeCurveToMesh');g.put(g.inn.outputs[0],cm.inputs['Curve']);g.put(q.outputs[0],cm.inputs['Profile Curve']);cm.inputs['Fill Caps'].default_value=True;FT=mat('Fita de nylon',(.9,.9,.88),0,.5);g6=g.fim(g.mat(cm.outputs[0],FT))
# ---- objetos, em coordenadas da montagem
def col(n):c=bpy.data.collections.new(n);S.collection.children.link(c);return c
CX,CY=col('FIM DE CURSO X'),col('FIM DE CURSO Y')
def ob(n,gr,M,c):
    me=bpy.data.meshes.new(n);o=bpy.data.objects.new(n,me);c.objects.link(o);o.matrix_world=M;m=o.modifiers.new(gr.name,'NODES');m.node_group=gr;return o
def base(o,x,y,z):return Matrix((( x[0],y[0],z[0],o[0]),(x[1],y[1],z[1],o[1]),(x[2],y[2],z[2],o[2]),(0,0,0,1)))
MX=base((-152.8,-9.2,212.6),(0,0,1),(0,-1,0),(1,0,0));MY=base((-39,125.2,42.2),(-1,0,0),(0,0,-1),(0,-1,0))
ob('Fim de curso X - placa',g1,MX,CX);ob('Suporte do fim de curso X',g2,MX,CX);ob('Fim de curso Y - placa',g1,MY,CY);ob('Suporte do fim de curso Y',g3,MY@Matrix.Translation((40.5,0,0))@Matrix.Rotation(-math.pi/2,4,'Y'),CY)
MC=base((-152.8,-2.8,200),(1,0,0),(0,0,1),(0,-1,0));ob('Calha do cabo do fim de curso X',g4,MC,CX)
CC=col('CABOS E FITAS (só para ver)')
def curva(n,pts,gr,c=CC,fecha=False,res=10,tilt=0,**v):
    cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=res;sp=cu.splines.new('BEZIER' if not fecha else 'POLY')
    if fecha:
        sp.points.add(len(pts)-1);sp.use_cyclic_u=True
        for p,q in zip(sp.points,pts):p.co=(*q,1);p.tilt=tilt
    else:
        sp.bezier_points.add(len(pts)-1)
        for p,q in zip(sp.bezier_points,pts):p.co=q;p.handle_left_type=p.handle_right_type='AUTO';p.tilt=tilt
    o=bpy.data.objects.new(n,cu);c.objects.link(o);m=o.modifiers.new(gr.name,'NODES');m.node_group=gr
    for i in gr.interface.items_tree:
        if i.name in v:getattr(m.properties.inputs,i.identifier).value=v[i.name]
    return o
YC=-5.
curva('Cabo do fim de curso X',[(-144.8,-6,214),(-144.8,-6,209),(-146.4,-5.4,205.4),(-150.8,-5.05,204.2),(-156,YC,202.7),(-170,YC,199.3),(-185,YC,195.6),(-192,YC,194.7),(-205,-5.05,194.7),(-212.5,0,194.6),(-214,10,194.6),(-214,62,194.6)],g5,tilt=math.pi/2)
curva('Cabo do motor X (sítio provável)',[(-212,41,205),(-211,45,200),(-210,50,195.5),(-209.8,62,194.6)],g5,**{'Diâmetro de cada fio':1.5})
curva('Cabo do fim de curso Y',[(-44,117.1,45.2),(-33,117.1,45.2),(-25.5,117,42),(-23,116.5,35.5),(-25.5,116,29),(-32,116,26.6),(-55,116,26.5),(-80,116,26.5),(-97,113,22),(-110,102,12),(-128,100,10)],g5,**{'Diâmetro de cada fio':1.3})
def laco(n,c,rx,rz,plano,larg=3.2,k=24):
    P_=[]
    for i in range(k):
        a=i*math.tau/k;u=rx*math.copysign(abs(math.cos(a))**.6,math.cos(a));w=rz*math.copysign(abs(math.sin(a))**.6,math.sin(a));P_.append((c[0],c[1]+u,c[2]+w) if plano=='yz' else (c[0]+u,c[1],c[2]+w))
    curva(n,P_,g6,fecha=True,Largura=larg,Espessura=1.)
for x in(-44.5,-51):laco('Fita X %d'%-x,(-152.8+x,-4.2,194.7),2.1,2.95,'yz')
laco('Fita dos dois cabos',(-211.8,57,194.6),5.3,1.9,'xz')
for z in(6.5,34.5):laco('Fita Y %d'%z,(-79.5+z,116,26.5),5.4,5.4,'yz')
P8=bpy.data.objects.new('Parafuso para plástico 3x8 embeber',P12.data);m=P8.modifiers.new('Parafuso 3x8','NODES');m.node_group=GP
for i in GP.interface.items_tree:
    if i.name=='Comprimento (mm)':getattr(m.properties.inputs,i.identifier).value=8.
def par(nome,src,p,d,c):                    # p = topo da cabeca, d = sentido da ponta
    o=src.copy() if src is P8 else bpy.data.objects.new(nome,src.data);o.name=nome;c.objects.link(o)
    if src is P12:
        k=o.modifiers.new('Parafuso 3x12','NODES');k.node_group=GP
    o.matrix_world=Matrix.Translation(p)@(-Vector(d)).to_track_quat('Z','Y').to_matrix().to_4x4()
for k,x in enumerate((17.7,36.7)):
    par('Fim de curso X - parafuso 3x8 %d'%(k+1),P8,MX@Vector((x,-.8,13.5)),(0,-1,0),CX);par('Fim de curso Y - parafuso 3x8 %d'%(k+1),P8,MY@Vector((x,-.8,13.5)),(0,0,-1),CY)
    par('Fim de curso Y - parafuso 3x12 %d'%(k+1),P12,(-35-31*k,130.65,33),(0,-1,0),CY)
par('Fim de curso X - parafuso 3x8 que trava no varão',P8,MX@Vector((28.4,18.4,8)),(0,1,0),CX);par('Fim de curso X - parafuso 3x8 da calha',P8,MC@Vector((7.2,4.7,5.7)),(0,-1,0),CX)
t=bpy.data.texts.new('Anexo');t.write('''FINS DE CURSO X E Y (proposta 2, 2026-12-29)
Placa vermelha RepRap com microswitch. Medidas tiradas do modelo da bq Hephestos (CC BY-SA 4.0) e da ficha 123-3D DEL00001.
POR CONFIRMAR na placa real: furos, espessura e altura a que a alavanca dispara.
X: suporte enfiado no varão X de cima, junto ao motor, com a placa ao alto por trás. Entra antes de fechar os varões e a correia. Calha por trás até debaixo do motor.
Y: chapa de trás, furos de 3 mm em X -66 e -35, Z 33. Toca-lhe o suporte de plástico do LM8UU de trás, à esquerda.
Parafusos Bossard BN 2043: 3x8 nas placas (4), a travar o varão (1) e na calha (1); 3x12 na chapa (2), por fora, com a cabeça 1,15 mm saliente. Furo de 2 mm no plástico.
''')
bpy.ops.wm.save_mainfile()
dg=bpy.context.evaluated_depsgraph_get();import bmesh
for o in list(CX.objects)+list(CY.objects)+list(CC.objects):
    ev=o.evaluated_get(dg);bm=bmesh.new();bm.from_mesh(ev.to_mesh());ev.to_mesh_clear();bm.transform(o.matrix_world);V=[v.co for v in bm.verts]
    if not V:print('VAZIO',o.name);continue
    print(o.name,len(bm.faces),'abertas',sum(not e.is_manifold for e in bm.edges),'vol',round(bm.calc_volume(signed=True)),[round(min(v[i] for v in V),1) for i in range(3)],[round(max(v[i] for v in V),1) for i in range(3)]);bm.free()
