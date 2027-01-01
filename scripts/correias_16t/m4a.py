# biblioteca: parafusos M4x16 e inserto M4x4; comuns: rolo liso de Ricardo; esticador do X, suporte do rolo Y, carro
import bpy,math,bmesh,sys,numpy as np
from mathutils import Vector
B='/tmp/w/z1/';bpy.context.preferences.filepaths.save_version=0
def sk(m,nome,v=None):
    i=next(s.identifier for s in m.node_group.interface.items_tree if s.item_type=='SOCKET' and s.in_out=='INPUT' and s.name==nome);k=getattr(m.properties.inputs,i)
    if v is not None:k.value=v
    return k
def ver(o,t):
    bpy.context.view_layer.update();me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();b=bmesh.new();b.from_mesh(me);V=np.array([o.matrix_world@v.co for v in me.vertices]);print(t,o.name,len(V),'abertas',sum(not e.is_manifold for e in b.edges),'vol',round(b.calc_volume(),1),V.min(0).round(2),V.max(0).round(2));return V
# ---- biblioteca
bpy.ops.wm.open_mainfile(filepath=B+'biblioteca.blend');D=bpy.data;C=D.collections['Biblioteca - Fixação M3']
def dup(de,para,loc):
    o=D.objects[de].copy();o.name=para;C.objects.link(o);o.location=loc;return o
p=dup('Parafuso M3x16','Parafuso M4x16',(0,110,0));sk(p.modifiers[0],'Tamanho','M4')
q=dup('Parafuso M3x16','Parafuso M4x16 embeber DIN 7991',(14,110,0));sk(q.modifiers[0],'Tamanho','M4');sk(q.modifiers[0],'Tipo de cabeça','Embeber (ISO 10642)')
# inserto M4x4: o do Voron, com o raio de fora de 6,3 e furo de 4
i=dup('Inserto M3x4 Voron','Inserto M4x4',(28,110,0));g=i.modifiers[0].node_group.copy();g.name='Inserto M4 CNC Kitchen';i.modifiers[0].node_group=g;i['fonte']='CNC Kitchen M4x4,0 curto (TC-M4x4.0), 3DJake: diâmetro 6,3, comprimento 4, furo 5,6'
for n in g.nodes:
    if n.name in('Math.001','Math.003'):
        for s in n.inputs:
            if not s.is_linked and abs(s.default_value-1.35)<1e-3:s.default_value=1.8
ms=next(n for n in g.nodes if n.bl_idname=='GeometryNodeMenuSwitch')
for s in ms.inputs:
    if s.type=='VECTOR' and not s.is_linked:
        print(s.name,s.default_value[:])
        if 'Voron' in s.name:s.default_value=(6.3,s.default_value[1],s.default_value[2])
for o in(p,q,i):ver(o,'bib')
bpy.ops.wm.save_mainfile(compress=True)
# ---- rolo liso
bpy.ops.wm.open_mainfile(filepath=B+'pecas/comuns/rolo_tensor_gt2_20t.blend');D=bpy.data;N='Rolo tensor liso 18x8,45 furo 4';o=D.objects[0];c=next(c for c in D.collections if c.library is None and o.name in c.objects);o.name=c.name=N
mat=o.data.materials[:];r0,r1,r2,w,f=2.,11.78/2,9.,8.45/2,.91;P=[(r0,-w),(r2,-w),(r2,-w+f),(r1,-w+f),(r1,w-f),(r2,w-f),(r2,w),(r0,w)];n=96;me=D.meshes.new(N)
me.from_pydata([(r*math.cos(2*math.pi*k/n),r*math.sin(2*math.pi*k/n),z) for k in range(n) for r,z in P],[],[(k*8+j,((k+1)%n)*8+j,((k+1)%n)*8+(j+1)%8,k*8+(j+1)%8) for k in range(n) for j in range(8)])
for m in mat[:1]:me.materials.append(m)
b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces)
for e in b.edges:e.smooth=e.calc_face_angle()<.5
for x in b.faces:x.smooth=True
b.to_mesh(me);o.data=me;ver(o,'rolo')
t=D.texts[0];t.name='Anexo '+N;t.clear();t.write(N+'\nRolo que Ricardo tem para as duas máquinas, medido por ele (2027-01-01): furo de 4 mm, 8,45 de largura, abas de 0,91 e 18 de diâmetro por fora, canal com 3,11 de fundo (11,78 de diâmetro). Lido como liso, sem dentes: os dentes da correia assentam no canal. O canal fica com 6,63 mm de largura; Ricardo mediu 6,5.\nEstá na origem do ficheiro; a posição é dada em cada montagem que o usa.\n')
bpy.ops.wm.save_as_mainfile(filepath=B+'pecas/comuns/rolo_tensor_liso_m4.blend',compress=True,relative_remap=False)
# ---- esticador do X
bpy.ops.wm.open_mainfile(filepath=B+'pecas/eixo_x/x_end_idler_tensioner.blend');D=bpy.data;o=D.objects['x_end_idler_tensioner'];m=o.modifiers['Insertos M3'];ver(o,'antes')
for a,v in(('Cabeça do parafuso de embeber',8.),('Furo do inserto do eixo',5.6),('Passagem do parafuso do eixo',4.4)):sk(m,a,v)
m=o.modifiers['Esticador X - Altura do eixo do rolo']
for s in m.node_group.interface.items_tree:
    if s.name=='Raio livre à volta do rolo (mm)':s.min_value=8.4;s.max_value=9.9;s.default_value=9.8;s.description='Raio das abas do rolo: 9 mm'
    if s.name=='Subir o eixo (mm)':s.default_value=0.;s.description='0 = posição da Bear (218,79), a única onde cabe o rolo de 18 mm. É o carro que acerta a altura da correia'
sk(m,'Subir o eixo (mm)',0.);sk(m,'Raio livre à volta do rolo (mm)',9.8)
for n in m.node_group.nodes:       # os ressaltos ficam com raio 3,6: o anel do corte tem de os deixar
    pass
ver(o,'depois')
D.texts[0].write('\nROLO COM FURO DE 4 mm (2027-01-01, medidas do Ricardo): eixo M4x16 de embeber e inserto CNC Kitchen M4x4, caixa com 9,8 de raio para o rolo de 18. O eixo voltou à altura da Bear, porque 1,43 mm acima o rolo de 18 batia nos furos dos parafusos do esticador.\n');bpy.ops.wm.save_mainfile(compress=True)
# ---- carro
bpy.ops.wm.open_mainfile(filepath=B+'pecas/extrusor/bear_carro_x.blend');D=bpy.data;o=D.objects['Bear - Carro X'];m=o.modifiers['Carro X Bear - Prisão da correia']
for s in m.node_group.interface.items_tree:
    if s.name=='Altura da linha da correia (mm)':s.default_value=225.685;s.description='Eixo do rolo do esticador (218,79) mais 6,894: rolo liso de 11,78 com os dentes da correia assentes nele. Serve as duas máquinas'
sk(m,'Altura da linha da correia (mm)',225.685);ver(o,'carro')
D.texts[0].write('\nALTURA DA CORREIA (2027-01-01): a prisão passa para Z 225,685, a altura do rolo liso de 18 mm que Ricardo tem. Vale para as duas máquinas. Do lado do motor sobra um desvio de 0,90 mm com a polia de 20 dentes da Hephestos e de 0,37 mm com a de 16 da Anet.\n');bpy.ops.wm.save_mainfile(compress=True)
