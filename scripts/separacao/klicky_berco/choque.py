import pickle,numpy as np,manifold3d as mf
R=pickle.load(open('novo.pkl','rb'))
K=[r for r in R if 'KLICKY' in r[0] or 'DOCA' in r[0] or 'sonda' in r[1].lower() or 'doca' in r[1].lower()]
print('K',[(r[0],r[1],r[2].min(0).round(2).tolist(),r[2].max(0).round(2).tolist()) for r in K])
def M(r):
    m=mf.Mesh(r[2].astype(np.float32),r[3].astype(np.uint32));m.merge()
    try:q=mf.Manifold(m)
    except mf.ManifoldError:return None
    return q if q.status()==mf.Error.NoError and q.volume()!=0 else None
ids={id(r) for r in K};E=[r for r in R if r[1].startswith('Íman') or 'Corpo do ext' in r[1]];alvo={id(r):r for r in K+E};C={}
def m(r):
    if id(r) not in C:C[id(r)]=M(r)
    return C[id(r)]
feito=set()
for a in alvo.values():
    for b in R:
        if a is b or (id(b),id(a)) in feito:continue
        feito.add((id(a),id(b)))
        if (a[2].min(0)<b[2].max(0)-.01).all() and (a[2].max(0)>b[2].min(0)+.01).all():
            A,B=m(a),m(b)
            if A is None or B is None:print('  sem volume:',a[1],'|',b[1]);continue
            v=(A^B).volume()
            if v>.02:
                bb=(A^B).bounding_box();print('  choque',round(v,2),a[1],'|',b[0],b[1],[round(x,1) for x in bb])
