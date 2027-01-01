import pickle,numpy as np,trimesh,manifold3d as M
from trimesh.collision import CollisionManager
x0,R=pickle.load(open('X3.pkl','rb'));y0,O=R[x0]
def mf(V,T):
    m=trimesh.Trimesh(V,T);m.merge_vertices(digits_vertex=5);r=M.Manifold(M.Mesh(m.vertices.astype(np.float32),m.faces.astype(np.uint32)));return r if r.status()==M.Error.NoError else None
P=[(n,p,V,T) for n,p,V,T in O if not p.startswith('CORREIA ') ]
for x,(y,L) in R.items():
    for n,p,V,T in L:
        if not p.startswith('CORREIA'):continue
        a=mf(V,T);A=CollisionManager();A.add_object('a',trimesh.Trimesh(V,T));r=[]
        for n2,p2,W,U in O+[q for q in L if q[0]!=n and q[1]==p]:
            if p2.startswith('CORREIA') and not(p2==p and n2!=n):continue
            if p2.startswith('CORREIA') and x==x0 and (n2,p2) in [z[:1] for z in r]:continue
            o=np.array([x-x0 if p2 in('EXTRUSOR','KLICKY - Sonda') else 0,y-y0 if 'MESA' in p2 or p2=='CAMA MK2B' else 0,0]);W=W+o
            if np.any(W.min(0)>V.max(0)+1.1) or np.any(W.max(0)<V.min(0)-1.1):continue
            B=CollisionManager();B.add_object('b',trimesh.Trimesh(W,U));h=A.in_collision_other(B);q=0 if h else A.min_distance_other(B)
            if q<1.05:
                b=mf(W,U);r.append((n2,round(float(q),2),round((a^b).volume(),2) if h and a and b else ''))
        print(round(x),y,n,'|',sorted(set(map(str,r))))
# rolo, parafuso e inserto contra o resto
for k in('Parafuso M4x16','Inserto M4x4'):
    for n,p,V,T in O:
        if n.startswith(k):print(n,p,V.min(0).round(2),V.max(0).round(2))
