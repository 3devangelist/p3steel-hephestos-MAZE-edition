import bpy,sys,numpy as np,pickle
D=bpy.data
def med(f,render=False):
    bpy.ops.wm.open_mainfile(filepath=f)
    falta=[x.name for k in('objects','collections','meshes','materials','node_groups') for x in getattr(D,k) if x.library and x.is_missing]
    for c in D.collections:
        if not c.library and c.hide_viewport:c.hide_viewport=False
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();R=[];C={}
    for i in dg.object_instances:
        o=i.object
        if o.type!='MESH' or not len(o.data.polygons):continue
        k=(o.name,o.library and o.library.filepath)
        if k not in C:
            m=o.data;v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);m.calc_loop_triangles();t=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',t);C[k]=(v.reshape(-1,3).astype(float),t.reshape(-1,3),[x.material.name if x.material else None for x in o.material_slots] or [x and x.name for x in m.materials])
        v,t,ma=C[k];M=np.array(i.matrix_world);w=v@M[:3,:3].T+M[:3,3];a,b,c=(w[t[:,j]] for j in range(3));vol=abs(np.einsum('ij,ij->i',a,np.cross(b,c)).sum()/6)
        R.append((len(v),len(t),tuple(w.min(0).round(2)),tuple(w.max(0).round(2)),round(vol,1),round(float(w.mean(0).sum()),2),tuple(sorted(set(map(str,ma)))),o.name))
    return R,falta
def par(a,b):
    b=list(b);n=0;mau=[]
    for x in a:
        j=next((k for k,y in enumerate(b) if x[0]==y[0] and np.abs(np.array(x[2]+x[3])-np.array(y[2]+y[3])).max()<.02 and abs(x[4]-y[4])<max(.3,1e-4*x[4]) and abs(x[5]-y[5])<.03 and x[6]==y[6]),None)
        if j is None:mau.append(x)
        else:b.pop(j);n+=1
    return n,mau,b
for f in sys.argv[1:]:
    a,fa=med('/home/user/w/sep/base/blender/'+f);b,fb=med('/home/user/w/sep/novo/blender/'+f);n,m,r=par(a,b)
    print(f,'antes',len(a),'depois',len(b),'iguais',n,'em falta',fa,fb);[print('  ANTES',x) for x in m[:6]];[print('  DEPOIS',x) for x in r[:6]]
