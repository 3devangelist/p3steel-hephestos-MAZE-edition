import pickle,numpy as np,trimesh,sys
G=pickle.load(open('geo3.pkl','rb'));P=pickle.load(open(sys.argv[1] if len(sys.argv)>1 else 'parts2.pkl','rb'))
print(sorted({k[0] for k in G}))
MOV=lambda p:p.startswith(('EIXO Y - MESA','CAMA MK2B'));PULA=('ÁREA','CORREIA Y')
c=[trimesh.Trimesh(x[2],x[3]) for n,x in P.items() if n.startswith(('Pinça','BN p','BN tubo'))]
cl=trimesh.util.concatenate(c);pts=np.vstack([m.vertices for m in c]+[trimesh.sample.sample_surface(m,2500,seed=1)[0] for m in c]);lo,hi=cl.bounds
from trimesh.proximity import closest_point
def junta(cond,lo,hi):
    r=[]
    for k in G:
        if not cond(k[0]) or k[0].startswith(PULA):continue
        for w,t in G[k]:
            T=w[t];ok=((T.max(1)>lo-6)&(T.min(1)<hi+6)).all(1)
            if ok.any():r.append((k,trimesh.Trimesh(w,t[ok],process=False)))
    return r
def dist(m,p):
    # pontos do modelo tambem contra a pinca nao: basta amostra densa dos dois lados
    return closest_point(m,p)[1].min()
print('MESA e CAMA (andam juntas)')
for k,m in junta(MOV,lo+[0,107.5,0],hi+[0,107.5,0]):
    d=dist(m,pts+[0,107.5,0]);
    if d<2:print('  ',k,round(float(d),2))
print('FIXAS, percurso -126,5 a 108,5');res={}
F=junta(lambda p:not MOV(p),lo+[0,-126.5,0],hi+[0,108.5,0])
for k,m in F:
    b=m.bounds
    for s in np.arange(-126.5,108.6,5):
        if b[1][1]<lo[1]+s-4 or b[0][1]>hi[1]+s+4:continue
        d=float(dist(m,pts+[0,s,0]))
        if d<res.get(k,(99,))[0]:res[k]=(round(d,2),s)
for k,v in sorted(res.items(),key=lambda q:q[1])[:12]:print('  ',k,v)
