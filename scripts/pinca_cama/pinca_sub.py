import bpy,math
RB='/tmp/w/mod3/blender/'
bpy.ops.wm.open_mainfile(filepath=RB+'eixo_y.blend');C=bpy.data.collections['EIXO Y - MESA (anda no Y)']
for arq,n in(('base','Base'),('travessa','Travessa'),('abracadeira','Abraçadeira')):
    n='Pinça do cabo da cama - '+n
    with bpy.data.libraries.load(RB+f'pecas/eixo_y/pinca_cama_{arq}.blend',link=True,relative=True) as(a,b):b.collections=[n]
    e=bpy.data.objects.new(n,None);e.instance_type='COLLECTION';e.instance_collection=b.collections[0];C.objects.link(e)
mod=bpy.data.objects['Y - Bossard 3x10 (suporte do rolo)']
for L,pts,rot in(('3x10',[(-57.5,57.6,60),(-36.5,57.6,60)],(0,0,0)),('3x12',[(-57.7,86,63),(-36.3,86,63)],(0,0,0)),('3x15',[(-37,71,54.4)],(0,math.pi/2,0))):
    nome='Parafuso Bossard '+L;p=bpy.data.objects.get(nome)
    if not p:
        with bpy.data.libraries.load(RB+'biblioteca.blend',link=True,relative=True) as(a,b):b.objects=[nome]
        p=b.objects[0]
    o=mod.copy();o.name=f'Y - Bossard {L} (pinça do cabo da cama)';m=bpy.data.meshes.new(o.name);m.from_pydata(pts,[],[]);k=m.attributes.new('rot','FLOAT_VECTOR','POINT')
    for d in k.data:d.vector=rot
    o.data=m;C.objects.link(o);g=o.modifiers[0]
    i=next(i.identifier for i in g.node_group.interface.items_tree if i.item_type=='SOCKET' and i.in_out=='INPUT' and i.name=='Peça da biblioteca');getattr(g.properties.inputs,i).value=p
bpy.data.texts['Anexo'].write(open('anexo_pinca.txt').read())
bpy.context.view_layer.update();import numpy as np
for i in bpy.context.evaluated_depsgraph_get().object_instances:
    if i.parent and 'pinça' in i.parent.name.lower() or 'Pinça' in i.object.name:
        w=np.array([i.matrix_world@v.co for v in i.object.data.vertices]) if i.object.type=='MESH' else None
        if w is not None and len(w)>4:print(i.parent and i.parent.name,i.object.name,np.round(w.min(0),2),np.round(w.max(0),2))
bpy.ops.wm.save_as_mainfile(filepath=RB+'eixo_y.blend',compress=True);print([l.filepath for l in bpy.data.libraries if l.is_missing or 'pinca' in l.filepath])
