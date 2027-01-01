# polia GT2 de 16 dentes, furo 5: sulco igual ao da de 20, diâmetros mais pequenos (ocp: manifold3d)
import numpy as np,manifold3d as M,pickle,sys
k=pickle.load(open('/tmp/w/t16/k.pkl','rb'))           # perfil da de 20 (x,y)
R20,R16=20/np.pi,16/np.pi;a=np.arctan2(k[:,1],k[:,0]);r=np.hypot(k[:,0],k[:,1])
i=np.where(abs(a)<np.pi/20-1e-4)[0];i=i[np.argsort(a[i])];s=a[i]*R20;h=r[i]-R20;print('sulco',list(zip(s.round(3),h.round(3))))
P=[]
for t in range(16):
    for S,H in zip(s,h):
        b=2*np.pi*t/16+S/R16;P.append(((R16+H)*np.cos(b),(R16+H)*np.sin(b)))
RA=6.5;F=lambda R,n=96:M.CrossSection([[(R*np.cos(2*np.pi*j/n),R*np.sin(2*np.pi*j/n)) for j in range(n)]])
E=lambda c,z0,z1:M.Manifold.extrude(c,z1-z0).translate([0,0,z0])
s=E(M.CrossSection([P]),-3.7,3.7)+E(F(RA),-4.65,-3.65)+E(F(RA),3.65,11.35)-E(F(2.5),-9,20)
fu=E(F(1.5,64),0,20).rotate([0,90,0]).translate([0,0,8.])   # furo do perno M3, para +x
s=s-fu-fu.rotate([0,0,90]);m=s.to_mesh();print(s.status(),s.volume(),s.genus())
pickle.dump((np.array(m.vert_properties)[:,:3].tolist(),np.array(m.tri_verts).tolist()),open('/tmp/w/t16/p.pkl','wb'))
