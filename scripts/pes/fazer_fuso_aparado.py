# Fuso do rasgo com 0,9 mm a menos num lado da aba, para não tocar na caixa da MKS. uso: python3 fazer_fuso_aparado.py <pasta blender> <pasta do stl>
import bpy,sys,os,bmesh
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));B=os.path.abspath(sys.argv[1]);N_='Fuso do rasgo aparado'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.open_mainfile(filepath=B+'/pecas/eixo_y/batente_y.blend')
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
for g in list(bpy.data.node_groups):
    if not g.library:bpy.data.node_groups.remove(g)
bpy.ops.wm.save_as_mainfile(filepath=B+'/pecas/pes/fuso_do_rasgo_aparado.blend',compress=True,relative_remap=False)
with bpy.data.libraries.load(B+'/biblioteca.blend',link=True,relative=True) as (a,b):b.objects=['Fuso do rasgo']
f=b.objects[0]
g=bpy.data.node_groups.new(N_,'GeometryNodeTree');I=g.interface;I.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');I.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
I.new_socket('Fuso',in_out='INPUT',socket_type='NodeSocketObject').default_value=f
I.new_socket('Distância do corte ao centro',in_out='INPUT',socket_type='NodeSocketFloat').default_value=4.9
n=g.nodes.new;L=g.links.new;gi=n('NodeGroupInput');oi=n('GeometryNodeObjectInfo');L(gi.outputs['Fuso'],oi.inputs['Object'])
cu=n('GeometryNodeMeshCube');cu.inputs['Size'].default_value=(10,40,20);ma=n('ShaderNodeMath');ma.operation='MULTIPLY_ADD';L(gi.outputs[2],ma.inputs[0]);ma.inputs[1].default_value=-1;ma.inputs[2].default_value=-5
cx=n('ShaderNodeCombineXYZ');L(ma.outputs[0],cx.inputs[0]);sp=n('GeometryNodeSetPosition');L(cu.outputs[0],sp.inputs['Geometry']);L(cx.outputs[0],sp.inputs['Offset'])
bo=n('GeometryNodeMeshBoolean');bo.solver='MANIFOLD';L(oi.outputs['Geometry'],bo.inputs['Mesh 1']);L(sp.outputs[0],bo.inputs['Mesh 2']);go=n('NodeGroupOutput');L(bo.outputs[0],go.inputs[0])
for i,x in enumerate((gi,oi,cu,ma,cx,sp,bo,go)):x.location=(i*200,0)
me=bpy.data.meshes.new(N_);me.from_pydata([(0,0,0)],[],[]);o=bpy.data.objects.new(N_,me);c=bpy.data.collections.new(N_);c['peca_tipo']='Imprimir';bpy.context.scene.collection.children.link(c);c.objects.link(o)
m=o.modifiers.new(N_,'NODES');m.node_group=g
t=bpy.data.texts.get('Anexo') or bpy.data.texts.new('Anexo');t.clear();t.write('Fuso do rasgo aparado\nO mesmo fuso da biblioteca, com 0,9 mm a menos num lado da aba. Só para o pé da lateral esquerda, por fora: a aba inteira batia 0,7 mm na caixa da MKS. O lado cortado fica para cima.\n')
ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;b=bmesh.new();b.from_mesh(ev);ab=sum(len(e.link_faces)!=2 for e in b.edges);bmesh.ops.triangulate(b,faces=b.faces[:])
v=[x.co for x in b.verts];print('##',N_,len(v),'abertas',ab,[round(min(q[i] for q in v),2) for i in range(3)],[round(max(q[i] for q in v),2) for i in range(3)],[x.name for x in ev.materials if x])
import struct
with open(sys.argv[2]+'/fuso_do_rasgo_aparado.stl','wb') as h:
    h.write(b'\0'*80+struct.pack('<I',len(b.faces)))
    for q in b.faces:h.write(struct.pack('<12fH',*q.normal,*[x for w in q.verts for x in w.co],0))
bpy.ops.wm.save_mainfile(compress=True)
