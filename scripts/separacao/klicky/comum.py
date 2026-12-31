import bpy,os,numpy as np
from mathutils import Matrix,Vector
SRC='/root/w/repo/blender/';OUT='/root/w/sp/blender/'
def malha(o,d=None):
    d=d or bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(d);m=e.to_mesh();v=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',v);e.to_mesh_clear();return v.reshape(-1,3)
def delta(a,b):
    """matriz que leva o objeto a (já no sítio) ao objeto b; None se a geometria não for a mesma"""
    va,vb=malha(a),malha(b)
    if va.shape!=vb.shape:return None
    M=b.matrix_world@a.matrix_world.inverted()
    if np.abs(va-vb).max()<2e-4:return M
    A=np.array(a.matrix_world);B=np.array(b.matrix_world);wa=va@A[:3,:3].T+A[:3,3];wb=vb@B[:3,:3].T+B[:3,3];t=wb-wa
    if np.abs(t-t.mean(0)).max()<2e-3:return Matrix.Translation(Vector(t.mean(0).tolist()))
    # rotação própria (mesma ordem de vértices)
    ca,cb=wa.mean(0),wb.mean(0);U,_,Vt=np.linalg.svd((wa-ca).T@(wb-cb));R=(U@Vt).T
    if np.abs((wa-ca)@R.T-(wb-cb)).max()<2e-3:
        m=Matrix.Identity(4)
        for i in range(3):
            for j in range(3):m[i][j]=R[i][j]
            m[i][3]=(cb-R@ca)[i]
        return m
    return None
