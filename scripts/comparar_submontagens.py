# compara, em coordenadas do mundo, tudo o que as coleções de cada submontagem mostram: antes (A) e depois (B)
import bpy,sys,json,numpy as np
def lista(f):
    bpy.ops.wm.open_mainfile(filepath=f);dg=bpy.context.evaluated_depsgraph_get();R=[]
    for i in dg.object_instances:
        o=i.object
        if o.type!='MESH' or not len(o.data.vertices):
            if o.type!='CURVE':continue
            try:m=o.to_mesh()
            except Exception:continue
        else:m=o.data
        if not len(m.vertices):continue
        co=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',co);M=np.array(i.matrix_world);W=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        mats=sorted({x.name for x in m.materials if x});R.append((len(W),W.min(0),W.max(0),W.mean(0),o.name,mats))
    return R
a,b=lista(sys.argv[-2]),lista(sys.argv[-1]);b2=list(b);so=[]
for x in a:
    j=next((k for k,y in enumerate(b2) if y[0]==x[0] and max(np.abs(y[q]-x[q]).max() for q in(1,2,3))<.02),None)
    if j is None:so.append(x)
    else:b2.pop(j)
f=lambda L:[(x[4],x[0],[round(float(v),1) for v in x[1]],[round(float(v),1) for v in x[2]]) for x in L]
print('#',sys.argv[-1].split('/')[-1],'antes',len(a),'depois',len(b),'só antes',f(so),'só depois',f(b2))
