# u=X-138.1 (face dos imanes), y=Y+39.5, z=Z ; cabeca a encaixar: bico X111.5 Z84
from build123d import *
import math,sys,os
def bx(a,b,c,d,e,f): return Pos((a+b)/2,(c+d)/2,(e+f)/2)*Box(b-a,d-c,f-e)
def ext(pts,u0,u1): # silhueta (y,z) extrudida em u
    f=make_face(Polyline(*[(0,y,z) for y,z in pts],close=True))
    return Pos(u0,0,0)*extrude(f,amount=u1-u0,dir=(1,0,0))
def cyu(y,z,r,u0,u1): return Pos((u0+u1)/2,y,z)*Rot(0,90,0)*Cylinder(r,u1-u0)
def cyz(u,y,r,z0,z1): return Pos(u,y,(z0+z1)/2)*Cylinder(r,z1-z0)
def hexu(y,z,R,u0,u1,rot=90): return ext([(y+R*math.cos(math.radians(rot+60*i)),z+R*math.sin(math.radians(rot+60*i))) for i in range(6)],u0,u1)
def cant(s,sel,d,ch):
    for k in (1,.7,.45,.25):
        try:return chamfer(sel(s),d*k) if ch else fillet(sel(s),d*k)
        except Exception as e: pass
    print('falhou',d);return s
LY=8.5
U0,U1=-.9,13.9        # doca
PK=(-3,10.5,-11.4,11.4,79.6,109.0)
SW=(2.3,8.9,-10.1,10.1,83.2,97.6)
def furos_pe(s):
    for y in(-6.75,24.15):
        s=s-cyz(11.75,y,1.7,40,56)-cyz(11.75,y,3.3,55.3,66 if y<0 else 75)
    return s-cyz(2.65,13,4.9,40,56.3)
DI,FI=5.9,.08       # diametro real do iman (Ricardo) e folga no raio
RI=DI/2+FI
FIO,APERTO=.43,.1    # fio unifilar e quanto o iman o esmaga
RF=RI+FIO-APERTO-2*FI # fundo do rasgo: o iman encosta a parede oposta e entala o fio
def rasgo(y,u0,u1): # rasgo de lado (em baixo) na parede do furo, ao longo do iman
    w=FIO+.15
    return bx(u0,u1,y-w/2,y+w/2,102.5-RF,102.5)
PROF=2.9        # fundo do furo: o iman de 3 fica 0,1 mm de fora, para os dois se tocarem
BASE=bool(int(os.environ.get('BASE','0'))) # sem furos de imanes: esses sao feitos nos Geometry Nodes
AF=.2           # os imanes ficam .1 de fora em cada lado: as faces de plastico ficam a .2
IY=4.6            # imanes a +-4,6
ML,MF,G=8.7,3.0,.25 # meia largura da peca da cabeca, corte a 45 dos cantos, folga do berco
def perfil(d,topo): # contorno (y,z) da peca da cabeca, com folga d
    k=d*(math.sqrt(2)-1)
    return [(-ML-d,topo),(-ML-d,92.5+MF-k),(-ML+MF-k,92.5-d),(ML-MF+k,92.5-d),(ML+d,92.5+MF-k),(ML+d,topo)]
def sonda(est):
    s=bx(-3,10.1,-11,11,82,108.5)
    if est=='A':
        s=cant(s,lambda s:s.edges().filter_by(Axis.X),3,1);s=cant(s,lambda s:s.faces().sort_by(Axis.X)[-1].edges(),1.0,1)
    else:
        s=cant(s,lambda s:s.edges().filter_by(Axis.X),5,0);s=cant(s,lambda s:s.faces().sort_by(Axis.X)[-1].edges(),1.3,0)
    yy=lambda p:extrude(make_face(Polyline(*[(u,-20,z) for u,z in p],close=True)),amount=40,dir=(0,1,0))
    s=s-yy([(-5,80),(0,80),(0,82.4),(-3,85.8),(-5,85.8)])        # rampa por baixo
    s=s-yy([(-5,103.4),(-3,103.4),(0,106.4),(0,112),(-5,112)])    # bracos acabam a 45 graus
    s=s-ext(perfil(G,120),-5,0)                                   # berco, aberto em cima e a esquerda
    # entrada em funil nos bordos da esquerda
    f=lambda d,u:make_face(Polyline(*[(u,y,z) for y,z in perfil(d,120)],close=True))
    s=s-loft([f(G+1.1,-3.01),f(G,-1.9)])
    s=s-bx(1.3,7.9,-10.05,10.05,80,93.6)-bx(1.9,7.3,-8.5,8.5,93,97.5)
    for y in(-4.8,4.7): s=s-cyu(y,88.3,.85,-2.3,2)-cyu(y,88.3,2.1,7,11)   # M2x10 pelas costas, cabeca metida
    if not BASE:
        for y in(-IY,IY): s=s-cyu(y,102.5,RI,-1,PROF)-rasgo(y,.4,3.9)-bx(3.0,3.9,y-.45,y+.45,97,102.5-RF+.8)
        s=s-cyu(0,102.5,RI,7.1,11)
    return Pos(AF,0,0)*s
def cab(est):
    m=ext(perfil(0,108.4),-4.3,0)
    g=ext([(-ML,98.4),(-ML,95.5),(-ML+MF,92.5),(ML-MF,92.5),(ML,95.5),(ML,98.4)],-10,0)
    g=g-extrude(make_face(Polyline((-10.1,-20,92.4),(-4,-20,92.4),(-10.1,-20,97.5),close=True)),amount=40,dir=(0,1,0))
    m=m+g
    m=cant(m,lambda s:ShapeList([e for e in s.faces().sort_by(Axis.X)[-1].edges() if e.center().Z<108]),.6,1)
    for y in(-IY,IY) if not BASE else (): m=m-cyu(y,102.5,RI,-PROF,1)-rasgo(y,-PROF-.1,-.4)-Pos(-5.2,y,97.3)*Rot(0,45,0)*Cylinder(.7,7.2)
    return m
def boca(s): # entrada em funil
    w=loft([Pos(U0-.01,0,(79.6+109.0)/2)*Rot(0,90,0)*Rectangle(29.4+2*1.1,22.8+2*1.3),Pos(U0+1.3,0,(79.6+109.0)/2)*Rot(0,90,0)*Rectangle(29.4,22.8)])
    return s-w
def doca(est):
    if est=='A':
        s=bx(U0,U1,-14.4,14.4,77.5,112)
        s=cant(s,lambda s:s.edges().filter_by(Axis.X),3.2,1)
        s=cant(s,lambda s:s.faces().sort_by(Axis.X)[-1].edges(),1.6,1)
        s=s-bx(*PK);s=boca(s)
        h=Pos(6.2,0,95.5)*Rot(90,0,0)*extrude(RegularPolygon(4.6,6,rotation=0),amount=20,both=True)
        s=s-h
        for z in(87.5,103.5): s=s-Pos(6.2,0,z)*Rot(90,0,0)*extrude(RegularPolygon(2.6,6,rotation=0),amount=20,both=True)
    if est=='B':
        s=bx(U0,U1,-14.4,14.4,77.5,112)
        s=cant(s,lambda s:s.edges().filter_by(Axis.X),6.5,0)
        s=cant(s,lambda s:s.faces().sort_by(Axis.X)[-1].edges(),3.0,0)
        b=bx(*PK);b=fillet(b.edges().filter_by(Axis.X),4.6);s=s-b
        s=cant(s,lambda s:s.faces().sort_by(Axis.X)[0].edges(),.9,0)
        s=s-Pos(6.6,0,95)*Rot(90,0,0)*extrude(SlotOverall(17,6,rotation=90),amount=20,both=True)
    if est=='C':
        s=ext([(-14.4,84),(-9,77.5),(9,77.5),(14.4,84),(14.4,104),(10,112),(-10,112),(-14.4,104)],U0,U1)
        s=cant(s,lambda s:s.edges().filter_by(Axis.X),1.5,0)
        p=ext([(-11.4,85.2),(-8.2,80.0),(8.2,80.0),(11.4,85.2),(11.4,103.1),(8.9,108.9),(-8.9,108.9),(-11.4,103.1)],-1,10.5)
        s=s-p
        # lados abertos, so garras em cima e em baixo; costas com janela
        s=s-Pos(0,0,93.5)*extrude(Plane.XZ*Polygon((-1,-11),(8.5,-4),(8.5,4),(-1,11),align=None),amount=20,both=True)
        s=s-ext([(-7.5,86),(7.5,86),(0,96.5)],9,20)
        s=cant(s,lambda s:s.faces().sort_by(Axis.X)[-1].outer_wire().edges(),1.0,1)
    s=s-extrude(make_face(Polyline((1.1,-20,114),(1.1,-20,108),(-3,-20,103.9),(-3,-20,114),close=True)),amount=40,dir=(0,1,0))
    # pino a entrar, iman, parafusos ao pe
    s=s-bx(-3,8.2,PY-2.2,PY+2.2,76,84) if est!='B' else s-bx(-3,6.2,PY-2.2,PY+2.2,76,84)-cyz(6.2,PY,2.2,76,84)
    s=s-cyu(0,102.5,RI,10.3,13.55)
    return s
def janA(s):
    return s
def pe(est):
    if est=='A':
        t=ext([(-12.5,51.3),(29.4,51.3),(29.4,56.5),(26.5,59.4),(19,59.4),(13,65.4),(13,73.2),(11.2,75),(11.2,78.5),(-11.2,78.5),(-11.2,75.2),(-13.2,73.2),(-13.2,52)],U0,U1)
        t=t+ext([(-11.5,51.3),(-2,51.3),(-2,55.3),(-11.5,55.3)],6,16.4)+ext([(19.4,51.3),(29.4,51.3),(29.4,55.3),(19.4,55.3)],6,16.4)
        t=t-hexu(-4.6,65,7.3,-5,20,90)
        t=t-ext([(-10.9,55.3),(1.7,55.3),(1.7,65),(-10.9,65)],-5,20)
        t=t-hexu(7.6,66.6,3.6,-5,20,90)
        t=t-Pos(7.5,0,65)*Rot(90,0,0)*extrude(RegularPolygon(4.2,6),amount=12)
        t=cant(t,lambda s:s.faces().sort_by(Axis.X)[0].edges(),.9,1)
    if est=='B':
        # pescoco curvo: de tras (parafuso de tras) para a doca
        c1=Spline((0,29.4,55.6),(0,16,60),(0,11.6,68.5),(0,10.2,78.6),tangents=((0,-1,0),(0,.1,1)))
        c2=Spline((0,-10.2,78.6),(0,-7.0,71),(0,1.0,64),(0,3.0,55.3),tangents=((0,.1,-1),(0,.0,-1)))
        w=Wire([c1,Line((0,10.2,78.6),(0,-10.2,78.6)),c2,Line((0,3,55.3),(0,3,51.3)),Line((0,3,51.3),(0,29.4,51.3)),Line((0,29.4,51.3),(0,29.4,55.6))])
        t=Pos(U0,0,0)*extrude(make_face(w),amount=U1-U0,dir=(1,0,0))
        t=cant(t,lambda s:[e for f in (s.faces().sort_by(Axis.X)[0],s.faces().sort_by(Axis.X)[-1]) for e in f.edges() if e.center().Z>57 and e.center().Z<78.5],2.4,0)
        b=extrude(Pos(8.4,8.3,51.3)*SlotOverall(43.5,15,rotation=90),amount=4.0)
        b=b&bx(1.1,16.6,-20,40,50,60)
        b=cant(b,lambda s:s.faces().sort_by(Axis.Z)[-1].edges(),1.2,0)
        t=t+b
    if est=='C':
        t=ext([(-13.5,51.3),(29.4,51.3),(29.4,55.3),(14.4,74.5),(14.4,77.4),(-14.4,77.4),(-14.4,74.5)],U0,U1)
        t=cant(t,lambda s:s.edges().filter_by(Axis.X).group_by(Axis.Z)[1:] and ShapeList([e for e in s.edges().filter_by(Axis.X) if e.center().Z>54 and e.center().Z<76]),1.6,0)
        for p in([(-10.6,55.3),(.2,55.3),(-.6,58),(-10.9,72.2)],[(3.4,57.8),(10.8,73.6),(-8.0,73.6)],[(5.9,55.3),(22.4,55.3),(13.2,68.8)]):
            q=ext(p,-5,20);q=cant(q,lambda s:s.edges().filter_by(Axis.X),1.2,0);t=t-q
        t=t+ext([(-13.5,51.3),(-1,51.3),(-1,55.3),(-13.5,55.3)],6,16.4)+ext([(18,51.3),(29.4,51.3),(29.4,55.3),(18,55.3)],6,16.4)
        t=cant(t,lambda s:s.faces().sort_by(Axis.X)[0].edges(),.7,1)
    return furos_pe(t)
def hexy(u,z,R,y0,y1): # furo sextavado ao longo de Y, bico para cima
    f=make_face(Polyline(*[(u+R*math.cos(math.radians(90+60*i)),y0,z+R*math.sin(math.radians(90+60*i))) for i in range(6)],close=True))
    return extrude(f,amount=y1-y0,dir=(0,1,0))
H12=12/math.sqrt(3)
def poste(est):
    o=[(-14.2,51.3),(20.4,51.3),(20.4,55.6),(15.6,63.5),(15.6,69.5),(11.0,77.5),(11.0,78.7),(-11.0,78.7),(-11.0,77.5),(-14.2,72)]
    t=ext(o,U0,U1)
    v=lambda s:ShapeList([e for e in s.edges().filter_by(Axis.X) if 56<e.center().Z<77])
    t=cant(t,v,3.0 if est=='B' else .8,0)
    for y,z,R in((-6.75,62.35,H12),(7.25,62.35,H12),(.25,73.0,4.1)):
        t=t-hexu(y,z,R,-5,20,90)
    t=t-hexy(6.5,62.35,5.5,-30,40)-hexy(6.5,73.0,3.4,-30,40)
    fx=lambda s:[e for f in(s.faces().sort_by(Axis.X)[0],s.faces().sort_by(Axis.X)[-1]) for e in f.edges() if 55.4<e.center().Z<77]
    t=cant(t,fx,.8,1)
    b=extrude(Pos(8.4,8.6,51.3)*SlotOverall(43.5,15.6,rotation=90),amount=4.0)&bx(U0,16.8,-14.2,40,50,60)
    if est=='A':b=ext([(-14.2,51.3),(29.9,51.3),(29.9,55.3),(-14.2,55.3)],1.5,16.8);b=cant(b,lambda s:s.edges().filter_by(Axis.Z),3.0,1)
    b=cant(b,lambda s:s.faces().sort_by(Axis.Z)[-1].edges(),.8,est=='A')
    return t+b
def unica(est):
    q=doca(est)+(poste(est)-bx(-5,30,-30,40,78.9,90))
    q=q-bx(*PK)
    return furos_pe(q)
UF=-2.2;PZ=78.6   # face da esquerda do bloco; fundo do bolso
def bloco():
    q=bx(UF,13.9,-14.4,14.4,51.3,112)
    q=cant(q,lambda s:s.edges().filter_by(Axis.X).group_by(Axis.Z)[-1],7,0)                 # topo redondo
    q=cant(q,lambda s:ShapeList([e for e in s.faces().sort_by(Axis.X)[-1].edges() if e.center().Z>52]),3,0)
    q=cant(q,lambda s:ShapeList([e for e in s.faces().sort_by(Axis.X)[0].edges() if abs(e.center().Y)>14]),2,0)
    b=extrude(make_face(Polyline((UF+3,-14.4,51.3),(16.4,-14.4,51.3),(16.4,30.6,51.3),(UF+3,30.6,51.3),close=True)),amount=5.3,dir=(0,0,1))
    b=cant(b,lambda s:ShapeList([e for e in s.edges().filter_by(Axis.Z) if e.center().Y>20 or e.center().X>10]),6,0)
    # braco ate ao outro parafuso da frente do motor, a contornar o acoplador (1 mm de folga no raio)
    b=b+Pos(0,0,51.3)*extrude(Pos(PX,-6.8)*Circle(7.6)+Pos((8+PX)/2,-6.8)*Rectangle(PX-8,15.2),amount=5.3)-cyz(27.2,8.7,10.5,50,60)
    b=cant(b,lambda s:ShapeList([e for e in s.edges().filter_by(Axis.Z) if 16<e.center().X<38 and -3<e.center().Y<2]),3,0)
    b=cant(b,lambda s:ShapeList([e for e in s.faces().sort_by(Axis.Z)[-1].edges() if e.center().X>UF+3.5]),1.5,0)
    q=q+b
    for r in(4,3,2,1):  # curva entre o bloco e o pe
        e=ShapeList([e for e in q.edges() if abs(e.center().Z-56.6)<.05 and(abs(e.center().Y-14.4)<.3 or abs(e.center().X-13.9)<.3 or(12.5<e.center().X<14 and e.center().Y<-11))])
        try:q=fillet(e,r);print('curva do pe',r,len(e));break
        except Exception as x:print('curva falhou',r,len(e))
    b=bx(-5,10.7,-11.4,11.4,PZ,109.0);b=fillet(b.edges().filter_by(Axis.X),4.6);q=q-b
    # topo recuado para a cabeca subir
    a=Pos(8.3,0,101)*Rot(90,0,0)*extrude(Ellipse(10.5,11),amount=20,both=True)
    q=q-(bx(-6,8.3,-20,20,101,115)-a)
    f=ShapeList([e for e in q.edges() if abs(e.center().X-UF)<.02 and e.bounding_box().size.X<.02 and abs(e.center().Y)<11.5 and e.center().Z>78 ])
    for r in(1.2,.9,.6):
        try:q=chamfer(f,r);print('boca',r,len(f));break
        except Exception as x:print('boca falhou',r,len(f))
    if not BASE:q=q-cyu(0,102.5,RI,10.5,13.6)
    q=q-cyz(11.75,-6.75,3.75,51,52.0)-cyz(11.75,-6.75,2.95,51,55.2) # anilha e cabeca do M3x8 do motor, tapadas
    q=q-cyz(2.65,13,3.75,51,55.3)                                   # porca da estrutura, tapada
    for u,y in((11.75,24.15),(PX,-6.8)): q=q-cyz(u,y,1.7,51,60)-cyz(u,y,3.1,54.3,62)
    return q
PX=42.7   # parafuso da frente do motor, do lado do varao
PY=float(os.environ.get('PY','-2.6'))
if __name__=='__main__':
    for est in sys.argv[1:] or 'ABC':
        for n,f in((('doca',lambda e:bloco()),) if os.environ.get('SO') else (('sonda',sonda),('cab',cab),('doca',lambda e:bloco()))):
            q=f(est);q=Compound(children=list(q)) if isinstance(q,(list,ShapeList)) else q
            b=q.bounding_box();print(est,n,len(q.solids()),round(q.volume),[round(x,1) for x in(*b.min,*b.max)],q.is_valid,flush=True)
            export_stl(q,f'{n}{"_base" if BASE else ""}.stl',tolerance=.005,angular_tolerance=.098);export_step(q,f'{n}{"_base" if BASE else ""}.step')
