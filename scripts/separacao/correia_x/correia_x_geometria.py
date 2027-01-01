# geometria da correia do X (só numpy): pontas dobradas à volta de filamento, ramos paralelos, carro em X=0
import numpy as np
PLD,TD,BK=.254,.75,.63;RP=20/np.pi
XM,XR_,ZC=-212.27,147.6,220.22      # polia do motor, rolo, altura dos dois eixos
ZM=ZC+RP;ZT=ZM-1.276;ZL=(ZM+ZT)/2;RL=.875+TD+PLD;RB=1.;DY=np.sqrt((RL+RB)**2-(ZM+RB-ZL)**2)
CAUDA=5.9;XL=-1.8
def laco(yp,s,yt):
    c=np.array([yp,ZL]);b1=np.array([yp-s*DY,ZT-RB]);b2=np.array([yp-s*DY,ZM+RB]);P=[(yt,ZT)];v=lambda C,R,t:tuple(C+R*np.array([np.cos(t),np.sin(t)]))
    a=np.arctan2(*(c-b1)[::-1]);P+=[v(b1,RB,t) for t in np.linspace(np.pi/2,a,13)]
    t0=np.arctan2(*(b1-c)[::-1])%(2*np.pi);t1=np.arctan2(*(b2-c)[::-1])%(2*np.pi)+(2*np.pi if s>0 else 0)
    P+=[v(c,RL,t) for t in np.linspace(t0,t1,97)][1:]
    a=np.arctan2(*(c-b2)[::-1]);P+=[v(b2,RB,t) for t in np.linspace(a,-np.pi/2,13)][1:];return P
def arco(C,t0,t1):return [(C+RP*np.cos(t),ZC+RP*np.sin(t)) for t in np.linspace(t0,t1,193)]
def caminho(xr):
    P=laco(XL,1,XL-CAUDA)+arco(XM,np.pi/2,1.5*np.pi)+arco(XR_,-np.pi/2,np.pi/2)+laco(xr,-1,xr+CAUDA)[::-1]
    P=np.array(P);P=P[np.r_[True,np.linalg.norm(np.diff(P,axis=0),axis=1)>1e-6]];return P,np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
def dentes(P,S,T):return np.c_[np.interp(T,S,P[:,0]),np.interp(T,S,P[:,1])]
def fase(P,S,T,pin,s):
    """desvio dos dentes da ponta aos vales do ramo principal"""
    q=dentes(P,S,T);m=(s*(q[:,0]-pin)<-DY)&(abs(q[:,0]-pin)<15)&(q[:,1]>ZC);a=q[m&(q[:,1]<ZL)];b=q[m&(q[:,1]>ZL)]
    return ((a[0,0]-b[0,0]-1+1)%2)-1 if len(a) else None
def resolve():
    P,S=caminho(6.);L=S[-1];f=min((abs(fase(P,S,np.arange(s,L-.56,2),XL,1)),s) for s in np.arange(.6,2.6,.005));s0=f[1]
    g=[]
    for xr in np.arange(5.5,6.5,.002):
        P,S=caminho(xr);T=np.arange(s0,S[-1]-.56,2);g.append((abs(fase(P,S,T,xr,-1)),abs(xr-6),xr))
    e=min(g);return s0,e[2],f[0],e[0]
def malha(xr,s0):
    P,S=caminho(xr);L=S[-1];T=np.arange(s0,L-.56,2.);co=[(0,0)]
    for t in T:co+=[(t-.55,0),(t-.5,-.45),(t-.28,-TD),(t+.28,-TD),(t+.5,-.45),(t+.55,0)]
    co+=[(L,0)];s=np.array([c[0] for c in co]);h=np.array([c[1] for c in co]);e=np.r_[np.arange(.1,24,.16),np.arange(L-24,L-.1,.16)];e=e[np.abs(e[:,None]-s[None]).min(1)>.05]
    s2=np.sort(np.r_[s,e]);h=np.interp(s2,s,h);s=s2;f=lambda u:dentes(P,S,u);t=f(np.minimum(s+.1,L))-f(np.maximum(s-.1,0));t/=np.linalg.norm(t,axis=1)[:,None];n=np.c_[t[:,1],-t[:,0]];p=f(s);a=p+n*(h-PLD)[:,None];b=p+n*(BK-PLD);m=len(s);o=np.ones(m)
    V=np.r_[np.c_[a,-3*o],np.c_[b,-3*o],np.c_[b,3*o],np.c_[a,3*o]];F=[[0,m,2*m,3*m],[4*m-1,3*m-1,2*m-1,m-1]]
    for i in range(m-1):
        for j in range(4):q=(j+1)%4;F.append([i+j*m,i+1+j*m,i+1+q*m,i+q*m])
    # circuito: 0 no topo da polia do motor; ponta esquerda e direita presas
    i0=np.argmin(abs(P[:,0]-XM)+abs(P[:,1]-ZM));cir=s-S[i0];corre=(s>S[len(laco(XL,1,0))-1]+1)&(s<L-(S[len(laco(XL,1,0))-1]+1))
    af=h-PLD;return V,F,T-S[i0],np.r_[cir,cir,cir,cir],np.r_[af,np.full(2*m,BK-PLD),af],np.tile(corre,4),f(T),L
if __name__=='__main__':
    r=resolve();print('s0',r[0],'pino direito',r[1],'erros',r[2:]);V,F,T,c,a,k,q,L=malha(r[1],r[0]);print('comp',L,'dentes',len(T));d=q[(abs(q[:,0]-2)<30)&(q[:,1]>218)];print(d.round(2).tolist())
