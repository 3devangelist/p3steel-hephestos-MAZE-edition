"""Lista curvas com menos de 64 lados por volta nas peças a imprimir. Uso: python verificar_curvas.py <saida.json> <ficheiro.blend>...
Vê a malha final (com modificadores). Uma curva é uma sequência de 3 ou mais arestas paralelas, com ângulos parecidos, sobre um círculo.
Limites: chanfros (2 arestas) e polígonos de 6 lados não contam; superfícies de dupla curvatura vão em "outras"."""
import bpy,sys,json,os,bmesh,numpy as np
from collections import defaultdict
def analisa(me,M=None):
    b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-4);bmesh.ops.dissolve_degenerate(b,dist=1e-4,edges=b.edges);b.faces.index_update()
    pai=list(range(len(b.faces)))
    def ac(x):
        while pai[x]!=x:pai[x]=pai[pai[x]];x=pai[x]
        return x
    viv=[]
    for e in b.edges:
        if len(e.link_faces)!=2:continue
        f,g=e.link_faces
        if min(f.calc_area(),g.calc_area())<1e-5:continue
        t=np.degrees(f.normal.angle(g.normal,0))
        if t<.6:pai[ac(f.index)]=ac(g.index)
        elif 6.<t<46.5 and e.calc_length()>.15:
            d=(e.verts[1].co-e.verts[0].co).normalized();s=max(d,key=abs);d=d*(1 if s>0 else -1);viv.append((e,t,np.array(d),np.array((e.verts[0].co+e.verts[1].co)/2)))
    reg=defaultdict(list)
    for i,(e,t,d,p) in enumerate(viv):
        for f in e.link_faces:reg[ac(f.index)].append(i)
    q=list(range(len(viv)))
    def bc(x):
        while q[x]!=x:q[x]=q[q[x]];x=q[x]
        return x
    for l in reg.values():
        for a in range(len(l)):
            for c in range(a):
                i,j=l[a],l[c]
                if viv[i][2]@viv[j][2]>.9995 and max(viv[i][1],viv[j][1])<1.6*min(viv[i][1],viv[j][1]):q[bc(i)]=bc(j)
    gr=defaultdict(list)
    for i in range(len(viv)):gr[bc(i)].append(i)
    R=[];soltas=0;exs=[]
    for l in gr.values():
        d=viv[l[0]][2];u=np.cross(d,[1,0,0] if abs(d[0])<.9 else [0,1,0]);u/=np.linalg.norm(u);w=np.cross(d,u)
        P=np.array([viv[i][3] for i in l]);XY=np.c_[P@u,P@w];k=np.unique(XY.round(2),axis=0)
        if len(k)<3:soltas+=len(l);exs+=[viv[i] for i in l];continue
        s,*_=np.linalg.lstsq(np.c_[2*k,np.ones(len(k))],(k**2).sum(1),rcond=None);r=np.sqrt(max(s[2]+s[0]**2+s[1]**2,0));er=np.abs(np.hypot(*(k-s[:2]).T)-r).max()
        if er>.06 or r>400:soltas+=len(l);exs+=[viv[i] for i in l];continue
        A=np.sort(np.degrees(np.arctan2(k[:,1]-s[1],k[:,0]-s[0]))%360);D=np.diff(np.r_[A,A[0]+360]);t=float(np.median([viv[i][1] for i in l]))
        # num arco verdadeiro as cordas são iguais; perfis de chanfros e cones em anel não contam
        K=k[np.argsort(np.degrees(np.arctan2(k[:,1]-s[1],k[:,0]-s[0]))%360)];K=np.roll(K,-(int(D.argmax())+1),0) if D.max()>1.7*t else K;h=np.linalg.norm(np.diff(K,axis=0),axis=1)
        if len(k)<5 and h.max()>1.8*h.min():soltas+=len(l);exs+=[viv[i] for i in l];continue
        c=s[0]*u+s[1]*w+d*(P@d).mean()
        R.append(dict(raio=round(float(r),2),lados_volta=round(360/t),arestas=len(k),arco=round(float(360-D.max())) if D.max()>1.7*t else 360,eixo=[round(float(x),2) for x in d],centro=[round(float(x),1) for x in c]))
    b.free();R.sort(key=lambda x:-x['raio']);return R,soltas,[(round(e[1],1),e[3].round(1).tolist()) for e in exs[:6]]
if __name__=='__main__':
    T={}
    for f in sys.argv[2:]:
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f));dg=bpy.context.evaluated_depsgraph_get()
        for c in bpy.data.collections:
            tp=c.get('peca_tipo') 
            if c.library or tp!='Imprimir':continue
            for o in c.all_objects:
                if o.type!='MESH' or not len(o.data.vertices) and not o.modifiers:continue
                me=o.evaluated_get(dg).data
                if not len(me.polygons):continue
                r,s,x=analisa(me);T[f.split('blender/')[-1]+' :: '+o.name]=dict(curvas=r,soltas=s,ex=x,verts=len(me.vertices),mods=[(m.name) for m in o.modifiers],esc=[round(z,3) for z in o.matrix_world.to_scale()],oculto=o.hide_viewport)
    json.dump(T,open(sys.argv[1],'w'),ensure_ascii=False)
