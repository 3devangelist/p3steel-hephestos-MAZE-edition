import pickle,numpy as np,trimesh
from scipy.spatial import cKDTree
R=pickle.load(open('a.pkl','rb'));c=pickle.load(open('../k13/corpo.pkl','rb'))['sem'];D=np.array([138.1,-39.5,0]);N0=np.array([111.60321,-46.177605,69.3015])
def am(v,t,d=.5,lim=None):
    a=v[t]
    if lim is not None:
        k=((a.min(1)<lim[1])&(a.max(1)>lim[0])).all(1);a=a[k]
    if not len(a):return np.zeros((0,3))
    o=[]
    L=np.linalg.norm(a-np.roll(a,1,1),axis=2).max(1)
    while len(a):
        k=L<=d;o.append(a[k].mean(1));o.append(a[k][:,0]);a=a[~k];L0=np.linalg.norm(a-np.roll(a,-1,1),axis=2)
        if not len(a):break
        i=L0.argmax(1);r=np.arange(len(a));A,B,C=a[r,i],a[r,(i+1)%3],a[r,(i+2)%3];M=(A+B)/2
        a=np.concatenate([np.stack([A,M,C],1),np.stack([M,B,C],1)])
        if lim is not None:a=a[((a.min(1)<lim[1])&(a.max(1)>lim[0])).all(1)]
        L=np.linalg.norm(a-np.roll(a,1,1),axis=2).max(1)
    o=np.concatenate(o)
    if lim is not None:o=o[((o>lim[0])&(o<lim[1])).all(1)]
    _,i=np.unique(np.round(o/.5).astype(int),axis=0,return_index=True);return o[i]
cab=np.array([0,0,0]);lim=(np.array([14,-70,-10]),np.array([60,0,60]))
H={};G={};F={}
for g,n,v,t in R:
    if g=='EXTRUSOR' and 'Corpo do ext' not in n and 'Íman' not in n:
        p=am(v-N0,t,.6,lim)
        if len(p):H[n]=p
    if g in('EIXO X','CORREIA X','PORCAS E ROLAMENTOS DO Z'):
        p=am(v-[0,0,N0[2]],t,.6,(np.array([125,-75,-10]),np.array([165,0,60])))
        if len(p):G[n]=p
    if g in('EIXO Z','ESTRUTURA'):
        p=am(v,t,.6,(np.array([130,-60,51.4]),np.array([165,0,120])))
        if len(p):F[n]=p
    if 'idro' in n or 'MK2B' in n:F['(mesa) '+n]=am(v,t,.8,(np.array([90,-70,40]),np.array([165,40,120])))
H['corpo']=am(c[0]-[2.67,-46.18,173.02],c[1],.6,lim)
jp=lambda d:(np.concatenate(list(d.values())),sum([[k]*len(p) for k,p in d.items()],[]))
import sys
for e in sys.argv[1]:
    P={}
    for k in('sonda','cab','doca'):
        t=trimesh.load(f'{k}.stl');P[k]=am(t.vertices+D,t.faces,.5)
    print('pontos',{k:len(v) for k,v in H.items()} ,flush=True);hb,hn=jp(dict(H,encaixe=P['cab']-[111.5,-46.18,84]));gb,gn=jp(G);fb,fn=jp(F)
    fixo=np.concatenate([P['doca'],P['sonda']]);T=cKDTree(fixo);Td=cKDTree(P['doca'])
    r={}
    for X in(107.3,110.3):
        b=(9,)
        for Z in np.arange(67.3,125,1.):
            d,_=T.query(hb+[X,-46.18,Z],distance_upper_bound=9,workers=4);i=d.argmin()
            if d[i]<b[0]:b=(round(float(d[i]),2),hn[i][:28],round(Z,1))
        r[f'imprimir X{X}']=b
    b=(9,)
    for Z in np.arange(67.3,125,1.):
        d,_=T.query(gb+[0,0,Z],distance_upper_bound=9,workers=4);i=d.argmin()
        if d[i]<b[0]:b=(round(float(d[i]),2),gn[i][:28],round(Z,1))
    r['eixo X a descer']=b
    b=(9,)
    for X,Z in [(x,84.) for x in np.arange(90,111.6,1.5)]+[(111.5,z) for z in np.arange(84,97,1.)]+[(x,96.) for x in np.arange(90,111.6,1.5)]:
        d,_=Td.query(hb+[X,-46.18,Z],distance_upper_bound=9,workers=4);i=d.argmin()
        if d[i]<b[0]:b=(round(float(d[i]),2),hn[i][:28],X,round(Z,1))
    r['encaixar/largar cabeca-doca']=b
    m=np.array([x!='encaixe' and x!='corpo' for x in hn]);d,_=cKDTree(P['sonda']).query(hb[m]+[111.5,-46.18,84]);i=d.argmin();r['sonda presa-cabeca']=(round(d[i],2),np.array(hn)[m][i][:28])
    d,_=Td.query(fb);i=np.argsort(d);s={}
    for j in i[:4000]:s.setdefault(fn[j][:30],round(float(d[j]),2))
    r['parado']=s
    d,_=cKDTree(P['sonda']).query(gb+[0,0,84.]);r['sonda presa-eixoX']=(round(d.min(),2),gn[d.argmin()][:28])
    q,_=cKDTree(P['sonda']).query(P['doca']);r['sonda-doca']=round(q.min(),2);T2=cKDTree(P['sonda'])
    b=(9,)
    for Z in np.arange(84,97,1.):
        for X in(111.5,):
            d,_=Td.query(gb+[0,0,Z]);b=min(b,(round(d.min(),2),gn[d.argmin()][:25],Z))
    r['eixoX a largar']=b
    print(e);[print('  ',k,v) for k,v in r.items()]
