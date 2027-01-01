# suporte do rolo Y: raio centrado no parafuso, corte a 45 graus por baixo, chanfros reguláveis. Cada parte é um sólido convexo; o Geometry Nodes faz os cascos e as somas
import pickle,numpy as np
from scipy.spatial import ConvexHull
from shapely.geometry import box,Polygon,Point
YP,ZA,YA=-208.5,27.852,-193.5;Z0,Z1=6.5,38.452;R=Z1-ZA;W=10.;G=4.9;YB=-203.6;YJ=-199.8;A=6.8;AF=6.;S3=3**.5;H=.8;C1,C2=3.,1.5;k=2**-.5
K=YA-ZA+R*2**.5                                             # corte: y - z = K, tangente ao raio
AN=np.radians(np.linspace(-45,90,37))
def arco(d):return [(YA+(R-d)*np.cos(t),ZA+(R-d)*np.sin(t)) for t in AN]
def frente(d,y):return [(y,y-K+d*2**.5)]+arco(d)+[(y,Z1-d)]  # do plano y até à ponta
def tras(d,y):return [(YP,Z0+d),(K-d*2**.5+Z0+d,Z0+d),(y,y-K+d*2**.5),(y,Z1-d),(YP,Z1-d)]
ex=lambda x,q:[(x,*p) for p in q]
def anel(d,z):
    r=[];c=(G-2.,YB+2.);n=25
    for a in np.linspace(0,np.pi/2,n):r.append((-c[0]-(2+d)*np.cos(a),c[1]-(2+d)*np.sin(a),z))
    for a in np.linspace(np.pi/2,0,n):r.append((c[0]+(2+d)*np.cos(a),c[1]-(2+d)*np.sin(a),z))
    return r+[(G+d,-150,z),(-G-d,-150,z)]
def partes(c1,c2):
    P=[]
    P.append(sum([ex(s*W,tras(c1,YJ+.05))+ex(s*(W-c1),tras(0,YJ+.05)) for s in(1,-1)],[]))            # 0 costas
    P.append(anel(0,-9.)+anel(0,60.));P.append(anel(0,Z1-c2)+anel(c2+.5,Z1+.5));P.append(anel(0,Z0+c2)+anel(c2+.5,Z0-.5))   # 1 a 3 abertura
    l=lambda y,h:(y+h*k,y-K-h*k)
    P.append([(s*(G if h<0 else G+c2+.5),*l(y,h)) for s in(1,-1) for y in(YB+1.2,YJ+2) for h in(-c2,.5)])                 # 4 chanfro da abertura no corte
    for s in(1,-1):P.append(ex(s*G,frente(c2,YJ))+ex(s*(G+c2),frente(0,YJ))+ex(s*(W-c1),frente(0,YJ))+ex(s*W,frente(c1,YJ)))   # 5 e 6 braços
    t=np.linspace(0,2*np.pi,96,endpoint=False)
    for s in(1,-1):P.append([(s*x,YA+3*np.cos(a),ZA+3*np.sin(a)) for x in(G-.5,G+.4) for a in t])                       # 7 e 8 encostos do rolo
    for s in(1,-1):
        for a,c in((9.95,15.65),(31.15,36.85)):P.append([(s*x,*q) for x in(4.8,7.8) for q in((YP+.5,a-.5),(YP,a),(YP-2.7,a+2.7),(YP-2.7,c),(YP+.5,c))])   # 9 a 12 dentes
    return P
P=partes(C1,C2);PA=partes(C1-1,C2);PB=partes(C1,C2-1)
V=np.concatenate([np.array(p,float) for p in P]);d1=V-np.concatenate([np.array(p,float) for p in PA]);d2=V-np.concatenate([np.array(p,float) for p in PB])
F=[];a=[];o=0
def junta(p,n):
    global o
    h=ConvexHull(p);c=p.mean(0)
    for t,e in zip(h.simplices,h.equations):
        u=p[t];F.append([int(i)+o for i in(t if np.dot(np.cross(u[1]-u[0],u[2]-u[0]),e[:3])>0 else t[::-1])])
    a.extend([n]*len(p));o+=len(p)
for n,p in enumerate(P):junta(np.array(p,float),n)
# relevo hexagonal, fixo: contorno de lado recuado chanfro + 0,7
d=C1+.7;zona=Polygon([(YP+1.2,Z0+d),(K-d*2**.5+Z0+d,Z0+d)]+arco(d)+[(YP+1.2,Z1-d)]);nr=0;X=[]
for j in range(-6,7):
    for i in range(-6,7):
        y=YA+(i+(j%2)/2)*A;z=ZA+j*S3/2*A;h=Polygon([(y+AF/S3*np.cos(np.pi/6+m*np.pi/3),z+AF/S3*np.sin(np.pi/6+m*np.pi/3)) for m in range(6)])
        g=h.intersection(zona)
        if g.geom_type!='Polygon' or g.area<7 or h.distance(Point(YA,ZA))<4.6 or g.buffer(-H-.05).is_empty:continue
        nr+=1
        for s in(1,-1):
            q=[(s*(W+e),*p) for e in(.5,-H) for p in list(g.buffer(e,join_style=2,mitre_limit=4).exterior.coords)[:-1]]
            X+=q;junta(np.array(q,float),20)
X=np.array(X);V=np.concatenate([V,X]);z=np.zeros_like(X);d1=np.concatenate([d1,z]);d2=np.concatenate([d2,z])
print('raio',R,'ponta',YA+R,'hexagonos por lado',nr,'pontos',len(V),'corte chega ao fundo em',K+Z0)
pickle.dump((V,F,a,d1,d2),open('/tmp/w/sy4/a1.pkl','wb'))
