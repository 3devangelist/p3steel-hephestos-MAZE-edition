import bpy,pickle,numpy as np,sys
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.open_mainfile(filepath='/tmp/w/z1/P3Steel_montagem.blend');D=bpy.data
if 'CORREIA X (acompanha o carro)' not in D.objects:
    exec(open('/tmp/w/por_correia_x.py').read());bpy.ops.wm.save_mainfile(compress=True)
ex=D.objects['EXTRUSOR'];S=bpy.context.scene
ex.animation_data_clear() if 0 else None
def dump():
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();O=[]
    for i in dg.object_instances:
        o=i.object
        if o.type not in('MESH','CURVE'):continue
        p=i.parent.name if i.parent else ''
        if not i.is_instance:p=o.name
        me=o.to_mesh()
        if not me or not len(me.polygons):continue
        me.calc_loop_triangles();n=len(me.vertices);v=np.empty(n*3,np.float32);me.vertices.foreach_get('co',v);t=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('vertices',t);M=np.array(i.matrix_world);O.append((o.name,p,v.reshape(-1,3).astype(float)@M[:3,:3].T+M[:3,3],t.reshape(-1,3)))
    return O
x0=ex.location.x;R={}
ms=D.objects['EIXO Y - MESA (anda no Y)']
for x,yy in((x0,107.5),(-111.,-126.5),(-50.,0.),(0.,108.5),(109.,50.)):
    ms.location.y=yy
    ex.location.x=x;O=dump();R[x]=(yy,O if x==x0 else [q for q in O if 'CORREIA' in q[1]])
pickle.dump((x0,R),open('/tmp/w/X3.pkl','wb'))
