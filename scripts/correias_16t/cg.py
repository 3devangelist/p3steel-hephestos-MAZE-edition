# correia genérica: presa ao carro (ou à mesa) à altura Zc, duas rodas com raios e alturas diferentes. Só numpy
import numpy as np
PLD,TD,BK=.254,.75,.63;RL=.875+TD+PLD;RB=1.;CAUDA=5.9;S0=.765;AF=-.638;DYL=np.sqrt((RL+RB)**2-(RB-AF)**2)
class Cor:
    def __init__(s,c1,r1,c2,r2,Zc,xl,xr,cauda=CAUDA,sai=DYL):
        s.c1,s.c2=np.array(c1,float),np.array(c2,float);s.r1,s.r2,s.Z,s.xl,s.xr,s.cauda=r1,r2,Zc,xl,xr,cauda;s.sai,s.ax,s.bx=sai,xl-sai,xr+sai
        d=s.c2-s.c1;s.Lc=np.hypot(*d);s.tb=np.arctan2(d[1],d[0])-np.arccos((r1-r2)/s.Lc);s.nb=np.array([np.cos(s.tb),np.sin(s.tb)]);s.L2=np.sqrt(s.Lc**2-(r1-r2)**2);s.A2=r2*(np.pi/2-s.tb);s.B1=s.c1+r1*s.nb;s.d2=(s.c2+r2*s.nb-s.B1)/s.L2
    def esq(s,d):
        v=np.array([s.ax+d,s.Z])-s.c1;D=np.hypot(*v);th=np.arctan2(v[1],v[0])+np.arccos(s.r1/D);L1=np.sqrt(D*D-s.r1**2);return th,L1,s.r1*(s.tb+2*np.pi-th)
    def UB(s,d=0):th,L1,A1=s.esq(d);return L1+A1+s.L2+s.A2+(s.c2[0]-(s.bx+d))
    def corre(s,u,d=0):
        """ponto e normal para fora, à distância u da ponta esquerda"""
        u=np.atleast_1d(u).astype(float);th,L1,A1=s.esq(d);A=np.array([s.ax+d,s.Z]);n1=np.array([np.cos(th),np.sin(th)]);e=(s.c1+s.r1*n1-A)/L1;P=np.zeros((len(u),2));N=np.zeros((len(u),2));a=L1;b=a+A1;c=b+s.L2;f=c+s.A2
        k=u<a;P[k]=A+e*u[k,None];N[k]=n1
        k=(u>=a)&(u<b);t=th+(u[k]-a)/s.r1;N[k]=np.c_[np.cos(t),np.sin(t)];P[k]=s.c1+s.r1*N[k]
        k=(u>=b)&(u<c);P[k]=s.B1+s.d2*(u[k]-b)[:,None];N[k]=s.nb
        k=(u>=c)&(u<f);t=s.tb+(u[k]-c)/s.r2;N[k]=np.c_[np.cos(t),np.sin(t)];P[k]=s.c2+s.r2*N[k]
        k=u>=f;P[k]=np.c_[s.bx+d+s.UB(0)-u[k],np.full(k.sum(),s.Z)];N[k]=[0,1];return P,N
    def laco(s,esq):
        """linha primitiva do laço, da cauda para a âncora, com o pino em 0 e a correia a sair para -x"""
        ZT=-1.276;c=np.array([0,AF]);b1=np.array([-DYL,ZT-RB]);b2=np.array([-DYL,RB]);v=lambda C,R,t:tuple(C+R*np.array([np.cos(t),np.sin(t)]));P=[(-s.cauda,ZT)]
        a=np.arctan2(*(c-b1)[::-1]);P+=[v(b1,RB,t) for t in np.linspace(np.pi/2,a,13)];t0=np.arctan2(*(b1-c)[::-1])%(2*np.pi);t1=np.arctan2(*(b2-c)[::-1])%(2*np.pi)+2*np.pi
        P+=[v(c,RL,t) for t in np.linspace(t0,t1,97)][1:];a=np.arctan2(*(c-b2)[::-1]);P+=[v(b2,RB,t) for t in np.linspace(a,-np.pi/2,13)][1:]+[(-s.sai,0.)];P=np.array(P)
        P=P[np.r_[True,np.linalg.norm(np.diff(P,axis=0),axis=1)>1e-6]];return P,np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    def malha(s):
        LP,LS=s.laco(1);La=LS[-1];U=s.UB();L=2*La+U
        s0=S0+(s.cauda-CAUDA);s0=s0%1.;s0+=1.*(s0<.56);n=round((L-2*s0)/2);T=np.linspace(s0,L-s0,n+1);passo=(L-2*s0)/n
        def f(q):
            q=np.atleast_1d(q);P=np.zeros((len(q),2));k=q<La;P[k]=np.c_[np.interp(q[k],LS,LP[:,0])+s.xl,np.interp(q[k],LS,LP[:,1])+s.Z];k=(q>=La)&(q<=La+U);P[k]=s.corre(q[k]-La)[0];k=q>La+U;w=L-q[k];P[k]=np.c_[s.xr-np.interp(w,LS,LP[:,0]),np.interp(w,LS,LP[:,1])+s.Z];return P
        co=[(0,0)]
        for t in T:co+=[(t-.55,0),(t-.5,-.45),(t-.28,-TD),(t+.28,-TD),(t+.5,-.45),(t+.55,0)]
        co+=[(L,0)];q=np.array([c[0] for c in co]);h=np.array([c[1] for c in co]);e=np.r_[np.arange(.1,24,.16),np.arange(L-24,L-.1,.16)];e=e[np.abs(e[:,None]-q[None]).min(1)>.05];q2=np.sort(np.r_[q,e]);h=np.interp(q2,q,h);q=q2
        t=f(np.minimum(q+.1,L))-f(np.maximum(q-.1,0));t/=np.linalg.norm(t,axis=1)[:,None];N=np.c_[t[:,1],-t[:,0]];p=f(q);cor=(q>La+.6)&(q<La+U-.6);p[cor],N[cor]=s.corre(q[cor]-La)
        a=p+N*(h-PLD)[:,None];b=p+N*(BK-PLD);m=len(q);o=np.ones(m);V=np.r_[np.c_[a,-3*o],np.c_[b,-3*o],np.c_[b,3*o],np.c_[a,3*o]];F=[[0,m,2*m,3*m],[4*m-1,3*m-1,2*m-1,m-1]]
        for i in range(m-1):
            for j in range(4):k=(j+1)%4;F.append([i+j*m,i+1+j*m,i+1+k*m,i+k*m])
        af=h-PLD;return dict(V=V,F=F,u=np.tile(q-La,4),af=np.r_[af,np.full(2*m,BK-PLD),af],corre=np.tile(cor,4),dent=f(T),L=L,passo=passo,n=len(T))
R20,RS=20/np.pi,11.78/2+TD+PLD
X=Cor((-212.27,220.22),R20,(147.6,218.791),RS,218.791+RS,-1.8,5.664,sai=22.1)
Y=Cor((-193.5,27.852),RS,(100.72,28.38),R20,34.746,-44.,-35.84,8.9)
if __name__=='__main__':
    for nm,c,ds in(('X',X,(-111.5,0,109)),('Y',Y,(-126.5,0,108.5))):
        m=c.malha();print(nm,'comp',round(m['L'],2),'passo',m['passo'],'dentes',m['n'],'tb',np.degrees(c.tb),[(d,round(c.UB(d)-c.UB(0),4),round(np.degrees(c.esq(d)[0])-90,2)) for d in ds],'topo2',c.c2[1]+c.r2-c.Z)
        q=m['dent'];k=q[(abs(q[:,0]-c.xl)<11)&(q[:,1]>c.Z-3)];print(k.round(2).tolist())
