# correias.blend e pecas/correias/correia_x.blend: correia do X com pontas dobradas, que acompanha o carro; e montagem
import bpy,sys,math,bmesh,numpy as np,shutil
from mathutils import Vector,Matrix
sys.path.insert(0,'/tmp/w');import cx
B='/tmp/w/x1/';NOME='Correia X - acompanha o carro';OBJ='CORREIA X (acompanha o carro)';COL='CORREIA X - peças que andam'
bpy.context.preferences.filepaths.save_version=0
s0,XR,_,_=cx.resolve();V,F,T,cir,af,corre,dent,Lc=cx.malha(XR,s0)
# ---- versão antiga guardada noutro ficheiro
bpy.ops.wm.open_mainfile(filepath=B+'pecas/correias/correia_x.blend');D=bpy.data;VELHA='Correia X GT2 6 mm (pontas soltas, antiga)'
o=D.objects['Correia X GT2 6 mm'];c=D.collections['Correia X GT2 6 mm'];o.name=o.data.name=c.name=VELHA
for t in D.texts:t.name='Anexo '+VELHA
bpy.ops.wm.save_as_mainfile(filepath=B+'pecas/correias/correia_x_pontas_soltas.blend',compress=True,relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=B+'pecas/correias/correia_x.blend');D=bpy.data;o=D.objects['Correia X GT2 6 mm'];mt=o.data.materials[0];me=D.meshes.new('n');me.from_pydata(V.tolist(),[],F);me.materials.append(mt)
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);print('abertas',sum(not e.is_manifold for e in bm.edges),'vol',bm.calc_volume(signed=True))
for e in bm.edges:e.smooth=bool(e.is_manifold and e.calc_face_angle()<.25)
for q in bm.faces:q.smooth=True
bm.to_mesh(me)
for n,tp,v in(('circuito','FLOAT',cir),('afastamento','FLOAT',af),('corre','BOOLEAN',corre)):me.attributes.new(n,tp,'POINT').data.foreach_set('value',np.asarray(v).astype(bool if tp=='BOOLEAN' else np.float32))
u=o.data;o.data=me;D.meshes.remove(u);me.name='Correia X GT2 6 mm';MW=o.matrix_world.copy();D.collections['Correia X GT2 6 mm']['pontas_dobradas']=True
D.texts[0].write('\nPontas dobradas à volta de filamento de 1,75 mm e ramos paralelos (2027-01-01). Desenhada com o carro em X=0. Os atributos "circuito", "afastamento" e "corre" servem o modificador "%s", em correias.blend.\n'%NOME)
bpy.ops.wm.save_mainfile(compress=True)
# ---- submontagem
bpy.ops.wm.open_mainfile(filepath=B+'correias.blend');D=bpy.data
v=D.objects['Correia X GT2 6 mm'];v.name=VELHA
with D.libraries.load('//pecas/correias/correia_x_pontas_soltas.blend',link=True,relative=True) as(a,b):b.collections=[VELHA]
v.instance_collection=b.collections[0];v.hide_viewport=v.hide_render=True
with D.libraries.load('//pecas/correias/correia_x.blend',link=True,relative=True) as(a,b):b.meshes=['Correia X GT2 6 mm']
c=D.collections.new(COL);bpy.context.scene.collection.children.link(c);c.use_fake_user=True
def ob(n,me):
    x=D.objects.new(n,me);c.objects.link(x);x['peca_tipo']='Comprar';return x
o=ob('Correia X GT2 6 mm',b.meshes[0]);o.matrix_world=MW
def roda(n,velho,malha,cen):
    e=D.objects[velho];bpy.context.view_layer.update();M=e.matrix_world.copy();x=ob(n,malha);ez=M.to_3x3().col[2].normalized()
    q=dent-np.array(cen);i=np.where((abs(np.linalg.norm(q,axis=1)-cx.RP)<2e-3)&(abs(q[:,1])<5))[0];i=i[len(i)//2];d=q[i]/np.linalg.norm(q[i]);ex=Vector((d[0],0,d[1]));m=Matrix((ex,ez.cross(ex),ez)).transposed().to_4x4();m.translation=(cen[0],M.translation.y,cen[1]);x.matrix_world=m
    D.objects.remove(e);x.hide_viewport=x.hide_render=True;return x
po=roda('Polia motor X - GT2 20T furo 5','Polia GT2 20T furo 5 | motor X',D.objects['Polia motor Y - GT2 20T furo 5'].data,(cx.XM,cx.ZC))
ro=roda('Rolo tensor X - GT2 20T furo 3','Rolo tensor GT2 20T furo 3 | X',D.objects['Rolo tensor Y - GT2 20T furo 3'].data,(cx.XR_,cx.ZC))
# grupo de nós: o do Y, com outros centros
s=open('/home/user/3devangelist/p3steel-hephestos-maze-edition/scripts/correia_y_mesa.py').read();s=s[s.index('def grupo('):s.index('def modulo(')]
for a,b_ in(('Seguir a mesa','Seguir o carro'),("'Mesa'","'Carro'"),('posição Y do objeto Mesa','posição X do objeto Carro'),('Objeto que anda no Y','O EXTRUSOR, que anda no X'),('Posição Y da mesa, em mm. Curso de -126,5 a 108,5','Posição X do extrusor, em mm'),("transform_space='ORIGINAL'","transform_space='RELATIVE'"),("sp.outputs['Y']","sp.outputs['X']"),('presas à mesa','presas ao carro')):
    assert s.count(a)>=1,a;s=s.replace(a,b_)
ns=dict(bpy=bpy,math=math,RP=cx.RP,YI=cx.XM,YM=cx.XR_,ZC=cx.ZC,Y0=0.,NOME=NOME,A=math.pi*cx.RP,B=cx.XR_-cx.XM);exec(s,ns);g=ns['grupo'](po,ro)
# as rodas entram pela forma delas, sem a posição do objeto: assim sobem com o eixo X
for n in list(g.nodes):
    if n.type=='OBJECT_INFO' and n.inputs['Object'].default_value in(ro,po):
        w=n.inputs['Object'].default_value;K=MW.inverted()@w.matrix_world;n.transform_space='ORIGINAL';t1=n.outputs['Geometry'].links[0].to_node;t1.inputs['Translation'].default_value=(0,0,K.translation.z);t1.inputs['Rotation'].default_value=K.to_euler()[:]
m=o.modifiers.new(NOME,'NODES');m.node_group=g;ns['entrada'](m,'Seguir o carro',False)
t=D.texts['Anexo'];s=t.as_string()
for a,b_ in(('As duas pontas da correia X entram no pente do carro da Bear;','As duas pontas da correia X entram no pente do carro da Bear e dobram à volta de filamento de 1,75 mm (ver o Anexo de bear_carro_x.blend);'),
  (' Na X, se o carro mudar de sítio, refazer com mover_correias.py (scripts da correia-y-paralela).',' As duas acompanham os eixos por modificador.'),
  ('  Pente do carro da Bear: altura livre 0,58 mm para um dorso de 0,63 mm. A correia entra apertada; no modelo sobrepõe-se 0,05 mm.\n','  Pente do carro da Bear: original com 0,58 mm de altura livre para um dorso de 0,63 mm; na nossa versão são 0,75 mm.\n')):
    assert s.count(a)==1,a;s=s.replace(a,b_)
s=s.rstrip()+'\n\nCORREIA X A ACOMPANHAR O CARRO (2027-01-01)\nIgual à do Y: o modificador "%s" põe cada dente no circuito conforme a posição X do EXTRUSOR, e a polia e o rolo rodam com ela. Polia e rolo têm o eixo a Z 220,22, por isso os dois ramos são paralelos aos varões. O comprimento é sempre o mesmo: %d dentes, %.0f mm.\nNa montagem é o objeto "%s", filho de "EIXO X": sobe com ele. A coleção "CORREIA X" só guarda a versão antiga, escondida.\n'%(NOME,len(T),Lc,OBJ)
t.clear();t.write(s);bpy.ops.wm.save_mainfile(compress=True)
