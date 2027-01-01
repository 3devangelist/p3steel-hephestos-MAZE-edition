# correia com polia de 16 dentes no motor e rolo de 20: desvios, comprimentos e folgas
import pickle,numpy as np,trimesh
from trimesh.collision import CollisionManager
R16=16/np.pi;R20=20/np.pi;RS=6.894
def tan(c1,r1,c2,r2,s):   # tangente exterior, lado s=+1 cima
    d=np.array(c2)-c1;L=np.hypot(*d);a=np.arctan2(d[1],d[0]);b=np.arcsin((r1-r2)/L);t=a+s*(np.pi/2-b);n=np.array([np.cos(t),np.sin(t)]);return np.array(c1)+r1*n,np.array(c2)+r2*n
def pt(p,c,r,lado):        # ponto fixo p -> roda c,r ; tangente por cima
    return tan(np.array(p,float),1e-9,np.array(c,float),r,1)[1]
def prisma(a,b,eixo,y0,y1):
    """faixa da ponta do dente às costas; dentes para dentro"""
    a,b=np.array(a),np.array(b);return a,b
x0,R=pickle.load(open('X3.pkl','rb'));O=R[x0][1]
def faixa(a,b,dentro,eixo,w0,w1):
    a,b=np.array(a,float),np.array(b,float);u=(b-a)/np.linalg.norm(b-a);n=np.array([-u[1],u[0]]);n=n*np.sign(n@np.array(dentro));P=[a+n*1.004,b+n*1.004,b-n*.376,a-n*.376];V=[]
    for w in(w0,w1):
        for p in P:V.append((p[0],w,p[1]) if eixo=='X' else (w,p[0],p[1]))
    return trimesh.Trimesh(V).convex_hull
def testa(nome,malhas,mov,pred):
    r=[]
    for n,p,V,T in O:
        if p.startswith(('CORREIA','Corr')) or not pred(n,p):continue
        o=np.array(mov) if MV(p) else np.zeros(3);W=V+o;lo,hi=W.min(0),W.max(0)
        for k,a in malhas.items():
            la,ha=a.bounds
            if np.any(lo>ha+2) or np.any(hi<la-2):continue
            m=trimesh.Trimesh(W,T);c=CollisionManager();c.add_object('a',a);d=CollisionManager();d.add_object('b',m);h=c.in_collision_other(d);q=0 if h else c.min_distance_other(d)
            if q<1.3:r.append((k,n,p,round(float(q),2)))
    print(nome,r)
Z=-103.72;cm,cr=(-212.27,220.22),(147.6,218.791)
print('--- X: linha do carro 225.685; motor 16T topo %.3f, rolo topo %.3f'%(cm[1]+R16,cr[1]+RS))
MV=lambda p:p in('EXTRUSOR','KLICKY - Sonda')
ref=None
for rm,t in((R20,'20'),(R16,'16')):
    Ls=[]
    for x in(-111.5,-60,0,60,109):
        a=(x-23.9,225.685);e=(x+28.1,225.685);tm=tan(np.array(cm),rm,np.array(a),1e-9,1)[0];tr=tan(np.array(e),1e-9,np.array(cr),RS,1)[1];L1=np.hypot(*(tm-a));L2=np.hypot(*(tr-e));arc=rm*np.arctan2(tm[1]-cm[1],tm[0]-cm[0]);Ls.append(L1+L2-arc);ang=np.degrees(np.arctan2(a[1]-tm[1],a[0]-tm[0]))
        print(t,'x',x,'ângulo no lado do motor %.2f°'%ang,'rolo %.2f°'%np.degrees(np.arctan2(tr[1]-e[1],tr[0]-e[0])),'comprimento',round(Ls[-1]-Ls[0],4))
    for x in(-111.5,-60,0,109):
        a=(x-23.9,225.685);e=(x+28.1,225.685);tm=tan(np.array(cm),rm,np.array(a),1e-9,1)[0];tr=tan(np.array(e),1e-9,np.array(cr),RS,1)[1];b0,b1=tan(np.array(cm),rm,np.array(cr),RS,-1)
        sh=lambda p:(p[0],p[1]+Z)
        testa(f'X {t}T x{x}',{'cima motor':faixa(sh(tm),sh(a),(0,-1),'X',-18.6,-12.6),'baixo':faixa(sh(b0),sh(b1),(0,1),'X',-18.6,-12.6)},(x-x0,0,0),lambda n,p:True)
cm,cr=(100.72,28.38),(-193.5,27.852);MV=lambda p:'MESA' in p or p in('CAMA MK2B','ÁREA REAL DO BICO')
print('--- Y')
for rm,t in((R20,'20'),(R16,'16')):
    L0=None
    for d in(-126.5,-60,0,60,90,108.5):
        a=(-30.9+d,34.746);f=(-48.9+d,34.746);tm=tan(np.array(a),1e-9,np.array(cm),rm,1)[1];tr=(cr[0],34.746);L=np.hypot(*(tm-a))+(f[0]-tr[0])+rm*np.arctan2(tm[1]-cm[1],-(tm[0]-cm[0]))*0+rm*(np.arctan2(tm[1]-cm[1],tm[0]-cm[0]));L0=L if L0 is None else L0
        b0,b1=tan(np.array(cr),RS,np.array(cm),rm,-1)
        print(t,'mesa',d,'ângulo %.2f°'%np.degrees(np.arctan2(tm[1]-a[1],tm[0]-a[0])),'comprimento',round(L-L0,4))
        if d in(-126.5,0,108.5):testa(f'Y {t}T {d}',{'cima':faixa(a,tm,(0,-1),'Y',-2.85,3.15),'baixo':faixa(b0,b1,(0,1),'Y',-2.85,3.15)},(0,d-107.5,0),lambda n,p:True)
