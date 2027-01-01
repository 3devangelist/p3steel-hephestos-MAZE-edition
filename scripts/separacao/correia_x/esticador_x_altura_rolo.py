# x_end_idler_tensioner.blend: eixo do rolo à altura do eixo do motor (Geometry Nodes) + ferragens em eixo_x_extrusor.blend
import bpy,math,bmesh,numpy as np
F='/tmp/w/x1/pecas/eixo_x/x_end_idler_tensioner.blend';NOME='Esticador X - Altura do eixo do rolo';SUB=1.43
bpy.ops.wm.open_mainfile(filepath=F);D=bpy.data;o=D.objects['x_end_idler_tensioner'];M=o.matrix_world;Mi=M.inverted();print(M)
def val(t,f=None):
    bpy.context.view_layer.update();me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();bm=bmesh.new();bm.from_mesh(me);ab=sum(not e.is_manifold for e in bm.edges);V=np.array([M@v.co for v in me.vertices]);print(t,len(V),'abertas',ab,'vol',round(bm.calc_volume(),1));return V
V=val('antes');AX,AZ=147.6,218.79;r=np.hypot(V[:,0]-AX,V[:,2]-AZ)
for a in(-23.7,-22,-20.6,-20.4,-10.9,-10.6,-10,-6,-5.7):
    k=abs(V[:,1]-a)<.12
    if k.any():print(a,np.unique(r[k&(r<7)].round(2)))
print('raios <8:',np.unique(r[r<9].round(1)))
y=V[(r>5)&(r<9)][:,1];print('paredes',np.unique(y.round(3),return_counts=True))
g=D.node_groups.new(NOME,'GeometryNodeTree');g.is_modifier=True;I=g.interface;nn=g.nodes.new;L=g.links.new
I.new_socket('Peça',in_out='OUTPUT',socket_type='NodeSocketGeometry');I.new_socket('Peça',in_out='INPUT',socket_type='NodeSocketGeometry')
for a,v,mn,mx,d in(('Subir o eixo (mm)',1.429,0,1.6,'0 = posição da Bear (218,79). 1,429 põe o rolo à altura do motor (220,22): a correia fica paralela aos varões'),('Raio livre à volta do rolo (mm)',8.85,8.4,9,'Raio das abas do rolo: 8 mm')):
    k=I.new_socket(a,in_out='INPUT',socket_type='NodeSocketFloat');k.default_value=v;k.min_value=mn;k.max_value=mx;k.description=d
gi=nn('NodeGroupInput');go=nn('NodeGroupOutput')
p=nn('GeometryNodeInputPosition');s=nn('ShaderNodeSeparateXYZ');L(p.outputs[0],s.inputs[0]);c=nn('ShaderNodeCombineXYZ')
A=Mi@__import__('mathutils').Vector((AX,-15.6,218.791))      # local: y = X da máquina, x = -Y, z = Z
L(s.outputs[1],c.inputs[0]);L(s.outputs[2],c.inputs[1]);dd=nn('ShaderNodeVectorMath');dd.operation='DISTANCE';L(c.outputs[0],dd.inputs[0]);dd.inputs[1].default_value=(A.y,A.z,0)
lt=nn('FunctionNodeCompare');lt.data_type='FLOAT';lt.operation='LESS_THAN';L(dd.outputs['Value'],lt.inputs[0]);lt.inputs[1].default_value=4.
of=nn('ShaderNodeCombineXYZ');L(gi.outputs[1],of.inputs[2]);sp=nn('GeometryNodeSetPosition');L(gi.outputs[0],sp.inputs['Geometry']);L(lt.outputs[0],sp.inputs['Selection']);L(of.outputs[0],sp.inputs['Offset'])
ya,yb=-20.735,-10.612
def cyl(rr,d,y):
    k=nn('GeometryNodeMeshCylinder');k.inputs['Vertices'].default_value=128
    if isinstance(rr,float):k.inputs['Radius'].default_value=rr
    else:L(rr,k.inputs['Radius'])
    k.inputs['Depth'].default_value=d;t=nn('GeometryNodeTransform');L(k.outputs[0],t.inputs['Geometry']);t.inputs['Rotation'].default_value=(0,math.pi/2,0);v=nn('ShaderNodeCombineXYZ');v.inputs[0].default_value=(Mi@__import__('mathutils').Vector((AX,y,0))).x;v.inputs[1].default_value=A.y;z=nn('ShaderNodeMath');L(gi.outputs[1],z.inputs[0]);z.inputs[1].default_value=A.z;L(z.outputs[0],v.inputs[2]);L(v.outputs[0],t.inputs['Translation']);return t.outputs[0]
an=nn('GeometryNodeMeshBoolean');an.operation='DIFFERENCE';an.solver='MANIFOLD';L(cyl(gi.outputs[2],yb-ya,(ya+yb)/2),an.inputs['Mesh 1'])
# os dois ressaltos que encostam ao rolo ficam
for y0,y1 in((ya-1,-20.2),(-11.1,yb+1)):L(cyl(3.6,y1-y0,(y0+y1)/2),an.inputs['Mesh 2'])
b=nn('GeometryNodeMeshBoolean');b.operation='DIFFERENCE';b.solver='MANIFOLD';L(sp.outputs[0],b.inputs['Mesh 1']);L(an.outputs[0],b.inputs['Mesh 2'])
L(b.outputs[0],go.inputs[0])
for i,n in enumerate(g.nodes):n.location=(i%9*190,-(i//9)*240)
o.modifiers.new(NOME,'NODES').node_group=g;val('depois')
print([m.name for m in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().materials])
D.texts[0].write('''
EIXO DO ROLO À ALTURA DO MOTOR (2027-01-01, pedido do Ricardo: correia do X paralela)
  Modificador "Esticador X - Altura do eixo do rolo": sobe 1,43 mm o furo do eixo, a cabeça de embeber, o furo do inserto e os ressaltos, e abre a caixa até ficarem 0,85 mm à volta das abas do rolo. Desligado, volta à posição da Bear; nesse caso descer também o parafuso e o inserto em eixo_x_extrusor.blend. O esticador trabalha como antes.
''')
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_mainfile(compress=True)
bpy.ops.wm.open_mainfile(filepath='/tmp/w/x1/eixo_x_extrusor.blend')
for n in('Esticador X - Inserto M3x4 Voron','Esticador X - Parafuso M3x16 embeber'):
    w=bpy.data.objects[n];assert len(w.data.vertices)==1;q=w.matrix_world@w.data.vertices[0].co;q.z+=1.429;w.data.vertices[0].co=w.matrix_world.inverted()@q;print(n,q)
fc=None
for a in bpy.data.objects:
    if a.name=='x_end_idler_tensioner':lib=a
import os
with bpy.data.libraries.load('//pecas/eixo_y/filamento_175_tensor_y.blend',link=True,relative=True) as(x,y):y.collections=['Filamento 1,75 x 6,4 mm']
import sys;sys.path.insert(0,'/tmp/w');import cx
_,XR,_,_=cx.resolve()
for n,x in(('Filamento 1,75 x 6,4 mm | correia X, esquerda',cx.XL),('Filamento 1,75 x 6,4 mm | correia X, direita',float(XR))):
    f=bpy.data.objects.new(n,None);f.instance_type='COLLECTION';f.instance_collection=y.collections[0];f.location=(x,-15.65,cx.ZL);f.rotation_euler=(0,0,math.pi/2);f.empty_display_size=lib.empty_display_size;bpy.data.collections['Carro X - Bear'].objects.link(f);print(n,f.location)
t=next(t for t in bpy.data.texts if t.name.startswith('Anexo'));t.cursor_set(len(t.lines)-1,character=len(t.lines[-1].body));t.write('''

CORREIA DO X (2027-01-01): pontas presas no carro à volta de dois filamentos de 1,75 x 6,4 mm (ver o Anexo de bear_carro_x.blend). O eixo do rolo do esticador subiu 1,43 mm, para a altura do motor.
''')
bpy.ops.wm.save_mainfile(compress=True)
