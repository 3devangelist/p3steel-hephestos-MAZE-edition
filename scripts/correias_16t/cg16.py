# correias para a polia de 16 dentes no motor. O Y está em espelho (y trocado de sinal), porque é o lado do motor que desvia
from cg import *
R16=16/np.pi
X=Cor((-212.27,220.22),R16,(147.6,218.791),RS,218.791+RS,-1.8,5.664,sai=22.1)
Y=Cor((-100.72,28.38),R16,(193.5,27.852),RS,34.746,35.84,44.,8.9,sai=4.94)
if __name__=='__main__':
    import cg
    for nm,c,o,ds in(('X',X,cg.X,(-111.5,0,109)),('Y',Y,cg.Y,(-108.5,0,126.5))):
        m=c.malha();m0=o.malha();print(nm,round(m['L'],2),m['passo'],m['n'],'era',round(m0['L'],2),m0['n'],[(d,round(c.UB(d)-c.UB(0),4),round(np.degrees(c.esq(d)[0])-90,2)) for d in ds])
        q=m['dent']*([1,1] if nm=='X' else [-1,1]);q0=m0['dent'];k=lambda q:q[(q[:,0]>o.xl-11)&(q[:,0]<o.xr+11)&(q[:,1]>o.Z-3)]
        a,b=k(q),k(q0);print(len(a),len(b),'maior afastamento dos dentes na prisão',max(np.linalg.norm(b-p,axis=1).min() for p in a))
