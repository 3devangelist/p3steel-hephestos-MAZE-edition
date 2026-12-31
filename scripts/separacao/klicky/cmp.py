import bpy,sys,numpy as np
from collections import defaultdict
def junta():
    bpy.context.view_layer.update();r=[]
    for x in bpy.context.evaluated_depsgraph_get().object_instances:
        o=x.object
        if o.type not in('MESH','CURVE'):continue
        try:m=o.to_mesh()
        except RuntimeError:continue
        if m and len(m.vertices):
            q=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',q);M=np.array(x.matrix_world);w=q.reshape(-1,3)@M[:3,:3].T+M[:3,3]
            a=sum(p.area for p in m.polygons)
            mats=tuple(sorted({s.material.name for s in o.material_slots if s.material}|{y.name for y in m.materials if y}))
            r.append((o.original.name,len(w),w.min(0),w.max(0),a,mats))
        o.to_mesh_clear()

    return r
def lista(f,quadros=None):
    bpy.ops.wm.open_mainfile(filepath=f);ruim=[l.filepath for l in bpy.data.libraries if not l.filepath.startswith('//')]
    import os
    falta=[l.filepath for l in bpy.data.libraries if not os.path.exists(bpy.path.abspath(l.filepath))]
    def v(l):
        l.exclude=False;l.hide_viewport=False
        for x in l.children:v(x)
    res={}
    if quadros:
        for q in quadros:bpy.context.scene.frame_set(q);res[q]=junta()
        return res,ruim,falta
    for modo in('visivel','tudo'):
        if modo=='tudo':
            v(bpy.context.view_layer.layer_collection)
            for c in bpy.data.collections:
                if not c.library:c.hide_viewport=False
            for o in bpy.context.scene.objects:
                if not o.library:o.hide_viewport=False;o.hide_set(False)
        res[modo]=junta()
    return res,ruim,falta
def compara(a,b,tol=.003):
    b=list(b);sob=[]
    for x in a:
        i=next((i for i,y in enumerate(b) if x[1]==y[1] and abs(x[2]-y[2]).max()<tol and abs(x[3]-y[3]).max()<tol and abs(x[4]-y[4])<max(.01,1e-5*x[4]) and x[5]==y[5]),None)
        if i is None:sob.append(x)
        else:b.pop(i)
    return sob,b
if __name__=='__main__':
    for f in sys.argv[1:]:
        A,_,_=lista('/root/w/repo/blender/'+f);B,ru,fa=lista('/root/w/sp/blender/'+f)
        for k in A:
            s,t=compara(A[k],B[k]);print('Q',f,k,len(A[k]),len(B[k]),'por casar',len(s),len(t))
            for y,l in(('-',s),('+',t)):
                for x in l:print('Q   ',y,x[0],x[1],x[2].round(3),x[3].round(3),round(x[4],2),x[5])
        print('Q   caminhos absolutos',ru,'em falta',fa)
