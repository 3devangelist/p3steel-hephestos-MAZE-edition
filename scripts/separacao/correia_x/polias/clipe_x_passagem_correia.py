# clipe_fim_de_curso_x.blend: mais espaço para o ramo de baixo da correia, que sobe com polia de 16 dentes
import bpy,bmesh,numpy as np
F='/tmp/w/y1/pecas/fins_de_curso/clipe_fim_de_curso_x.blend';NOME='Clipe X - Passagem da correia de baixo'
bpy.ops.wm.open_mainfile(filepath=F);D=bpy.data;o=D.objects['Clipe do fim de curso X']
def ver(t):
    bpy.context.view_layer.update();me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();b=bmesh.new();b.from_mesh(me);V=np.array([v.co for v in me.vertices]);print(t,len(V),'abertas',sum(not e.is_manifold for e in b.edges),'vol',round(b.calc_volume(),1),V.min(0),V.max(0));return V,[m and m.name for m in me.materials]
V,m0=ver('antes');k=(V[:,2]>214)&(V[:,2]<225);print(np.unique(V[k].round(2),axis=0)[:40].tolist())
g=D.node_groups.new(NOME,'GeometryNodeTree');g.is_modifier=True;I=g.interface;nn=g.nodes.new;L=g.links.new
I.new_socket('Peça',in_out='OUTPUT',socket_type='NodeSocketGeometry');I.new_socket('Peça',in_out='INPUT',socket_type='NodeSocketGeometry')
s=I.new_socket('Face de baixo da ponte (Z, mm)',in_out='INPUT',socket_type='NodeSocketFloat');s.default_value=217.;s.min_value=215.85;s.max_value=217.2;s.description='215,8 era o original. 217 deixa 1 mm à correia com a polia de 16 dentes da Anet e 2 mm com a de 20'
gi=nn('NodeGroupInput');go=nn('NodeGroupOutput')
def mt(op,a,b):
    n=nn('ShaderNodeMath');n.operation=op;L(a,n.inputs[0]);n.inputs[1].default_value=b;return n.outputs[0]
c=nn('GeometryNodeMeshCube');z=nn('ShaderNodeCombineXYZ');z.inputs[0].default_value=20;z.inputs[1].default_value=10;L(mt('SUBTRACT',gi.outputs[1],215.),z.inputs[2]);L(z.outputs[0],c.inputs['Size'])
p=nn('ShaderNodeCombineXYZ');p.inputs[0].default_value=-145.8;p.inputs[1].default_value=-19.6+5;L(mt('MULTIPLY',mt('ADD',gi.outputs[1],215.),.5),p.inputs[2])
t=nn('GeometryNodeTransform');L(c.outputs[0],t.inputs['Geometry']);L(p.outputs[0],t.inputs['Translation'])
b=nn('GeometryNodeMeshBoolean');b.operation='DIFFERENCE';b.solver='MANIFOLD';L(gi.outputs[0],b.inputs['Mesh 1']);L(t.outputs[0],b.inputs['Mesh 2']);L(b.outputs[0],go.inputs[0])
for i,n in enumerate(g.nodes):n.location=(i%6*190,-(i//6)*240)
o.modifiers.new(NOME,'NODES').node_group=g;_,m1=ver('depois');print(m0,m1)
D.texts[0].write('\nA ponte entre a frente e as costas subiu de 215,8 para 217 mm na face de baixo (2027-01-01): com a polia de 16 dentes da Anet o ramo de baixo da correia sobe e tocava-lhe. Serve as duas máquinas. Modificador "%s".\n'%NOME)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_mainfile(compress=True)
