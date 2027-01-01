# Modela o TFT35 V3.0 e o TFT24 V1.1 a partir dos PDF de cotas da BIGTREETECH.
# Uso: python fazer_ecras.py <blender/> <pasta das serigrafias> <saida blender/>
# Medidas em mm; (x, y) no papel, vistas de TRAS (folhas TOP) ou de FRENTE (folhas BOT), a partir do canto de cima a esquerda.
import bpy,sys,math,os
SRC,TEX,OUT=[os.path.abspath(a) for a in sys.argv[1:4]]
ESP=1.6
def mat(n,cor,met=0,rug=.5,img=None):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*cor,1);b.inputs['Metallic'].default_value=met;b.inputs['Roughness'].default_value=rug
    m.diffuse_color=(*cor,1)
    if img:
        i=bpy.data.images.load(img);i.name=os.path.basename(img);i.pack();i.filepath_raw='//'+i.name
        t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=i;m.node_tree.links.new(t.outputs[0],b.inputs['Base Color'])
    return m
class P:
    def __init__(s,nome,W,H):
        s.n=nome;s.W=W;s.H=H;s.g={}
    def f(s,x,y): return x-s.W/2,s.H/2-y          # vista de frente
    def t(s,x,y): return s.W/2-x,s.H/2-y          # vista de tras
    def add(s,grupo,mat,ob): s.g.setdefault(grupo,[]).append((ob,mat))
    def curva(s,cont,z0,z1,grupo,m,bis=0):
        c=bpy.data.curves.new('c','CURVE');c.dimensions='2D';c.fill_mode='BOTH'
        for pts in cont:
            sp=c.splines.new('POLY');sp.points.add(len(pts)-1);sp.use_cyclic_u=True
            for p,q in zip(sp.points,pts): p.co=(q[0],q[1],0,1)
        c.extrude=(z1-z0)/2-bis;c.bevel_depth=bis;c.offset=-bis;c.bevel_resolution=3
        o=bpy.data.objects.new('c',c);bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update()
        me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o);me.transform(__import__('mathutils').Matrix.Translation((0,0,(z0+z1)/2)))
        o=bpy.data.objects.new('p',me);s.add(grupo,m,o);return o
    def caixa(s,lado,x0,y0,x1,y1,h,grupo,m,bis=0,base=0):
        k=s.f if lado=='f' else s.t;a=k(x0,y0);b=k(x1,y1)
        X=sorted((a[0],b[0]));Y=sorted((a[1],b[1]));z=(base,base+h) if lado=='f' else (-ESP-base-h,-ESP-base)
        return s.curva([ret(X[0],Y[0],X[1],Y[1])],*z,grupo,m,bis)
    def cil(s,lado,x,y,r,z,h,grupo,m,bis=0):
        c=(s.f if lado=='f' else s.t)(x,y);zz=(z,z+h) if lado=='f' else (-ESP-z-h,-ESP-z)
        return s.curva([circ(*c,r)],*zz,grupo,m,bis)
def ret(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def circ(x,y,r,n=64): return [(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n)) for i in range(n)]
def rr(x0,y0,x1,y1,r,n=16):
    o=[]
    for cx,cy,a in ((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)):
        o+=[(cx+r*math.cos(math.radians(a+90*i/n)),cy+r*math.sin(math.radians(a+90*i/n))) for i in range(n+1)]
    return o
def xh(p,x0,x1,y0,y1,n,cima,M):       # ficha JST XH vertical
    a=p.t(x0,y0);b=p.t(x1,y1);X=sorted((a[0],b[0]));Y=sorted((a[1],b[1]));e=.8
    p.curva([ret(X[0],Y[0],X[1],Y[1]),ret(X[0]+e,Y[0]+e,X[1]-e,Y[1]-e)],-ESP-7,-ESP-1.5,'Fichas',M['ficha'])
    p.curva([ret(X[0],Y[0],X[1],Y[1])],-ESP-1.5,-ESP,'Fichas',M['ficha'])
    cx,cy=sum(X)/2,sum(Y)/2
    for i in range(n):
        q=cx+(i-(n-1)/2)*2.5;p.curva([ret(q-.32,cy-.32,q+.32,cy+.32)],-ESP-6.2,-ESP-1.5,'Fichas',M['metal'])
def idc(p,x0,x1,y0,y1,M):              # ficha de 10 pinos do cabo flat, rasgo de polarizacao para a beira da placa
    a=p.t(x0,y0);b=p.t(x1,y1);X=sorted((a[0],b[0]));Y=sorted((a[1],b[1]));e=1.1;cx,cy=sum(X)/2,sum(Y)/2;g=2.25
    fora=[(X[0],Y[0]),(cx-g,Y[0]),(cx-g,Y[0]+e),(X[0]+e,Y[0]+e),(X[0]+e,Y[1]-e),(X[1]-e,Y[1]-e),(X[1]-e,Y[0]+e),(cx+g,Y[0]+e),(cx+g,Y[0]),(X[1],Y[0]),(X[1],Y[1]),(X[0],Y[1])]
    p.curva([fora],-ESP-9,-ESP-2.3,'Fichas',M['preto']);p.curva([ret(X[0],Y[0],X[1],Y[1])],-ESP-2.3,-ESP,'Fichas',M['preto'])
    for i in range(5):
        for j in (-1.27,1.27):
            q=cx+(i-2)*2.54;p.curva([ret(q-.32,cy+j-.32,q+.32,cy+j+.32)],-ESP-8.2,-ESP-2.3,'Fichas',M['ouro'])
def faz(nome,ficheiro,W,H,rc,furos,fenda,ecra,zecra,vivo,tex,fichas,idcs,usb,sd,outros,buz,enc,rst,anexo):
    bpy.ops.wm.open_mainfile(filepath=SRC+'/pecas/ecra_e_caixa/ecra_tft35.blend')
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    col=[c for c in bpy.data.collections if not c.library][0];col.name=nome;col['peca_tipo']='Comprar'
    for d in (bpy.data.meshes,bpy.data.materials,bpy.data.images):
        for x in list(d):
            if not x.library: d.remove(x)
    M=dict(frente=mat('Placa preta, frente',(.01,.01,.01),0,.35,f'{TEX}/{tex}_frente.png'),tras=mat('Placa preta, trás',(.01,.01,.01),0,.35,f'{TEX}/{tex}_tras.png'),
      pcb=mat('Placa preta, bordo',(.012,.012,.012),0,.6),vidro=mat('Ecrã, vidro',(.012,.014,.02),0,.08),moldura=mat('Ecrã, moldura',(.55,.53,.47),0,.4),
      ficha=mat('Ficha branca',(.75,.7,.58),0,.5),preto=mat('Plástico preto',(.015,.015,.015),0,.45),metal=mat('Metal estanhado',(.7,.7,.7),1,.3),ouro=mat('Pinos dourados',(.8,.6,.25),1,.3),
      chip=mat('Chip',(.03,.03,.032),0,.5),fita=mat('Fita do ecrã',(.55,.25,.05),0,.35),verde=mat('Base do botão',(.02,.2,.15),0,.5),alu=mat('Alumínio preto',(.02,.02,.022),.8,.3))
    p=P(nome,W,H)
    o=p.curva([rr(-W/2,-H/2,W/2,H/2,rc)]+[circ(*p.t(*f),1.6) for f in furos]+[rr(*[v for v in (p.t(fenda[2],fenda[3])+p.t(fenda[0],fenda[1]))],1.09)],-ESP,0,'Placa',None)
    me=o.data;
    for k in ('frente','tras','pcb'): me.materials.append(M[k])
    [me.uv_layers.remove(u) for u in list(me.uv_layers)];uv=me.uv_layers.new(name='serigrafia')
    for f in me.polygons:
        z=f.normal.z;f.material_index=0 if z>.9 else 1 if z<-.9 else 2
        for l in f.loop_indices:
            v=me.vertices[me.loops[l].vertex_index].co;u=v.x/W+.5;uv.data[l].uv=(u if z>.9 else 1-u,v.y/H+.5)
    # ecra: corpo metalico, vidro e zona preta
    p.caixa('f',*ecra,zecra-1.1,'Ecrã',M['metal']);x0,y0,x1,y1=ecra
    p.caixa('f',x0+.3,y0+.3,x1-.3,y1-.3,1.05,'Ecrã',M['moldura'],base=zecra-1.1)
    p.caixa('f',x0+vivo[0],y0+vivo[1],x1-vivo[2],y1-vivo[3],.05,'Ecrã',M['vidro'],base=zecra-.05)
    for a in fichas: xh(p,*a,M)
    for a in idcs: idc(p,*a,M)
    # USB A deitado, com a boca para a beira
    a=p.t(usb[0],usb[1]);b=p.t(usb[2],usb[3]);X=sorted((a[0],b[0]));Y=sorted((a[1],b[1]));cz=-ESP-4.0
    for z0,z1,yy0,yy1 in ((cz-3,cz-2.6,Y[0],Y[1]),(cz+2.6,cz+3,Y[0],Y[1]),(cz-3,cz+3,Y[0],Y[0]+.4),(cz-3,cz+3,Y[1]-.4,Y[1])): p.curva([ret(X[0],yy0,X[1],yy1)],z0,z1,'Fichas',M['metal'])
    p.curva([ret(X[0],Y[0]+.4,X[0]+1,Y[1]-.4)],cz-3,cz+3,'Fichas',M['preto']);p.curva([ret(X[0]+1,Y[0]+.8,X[1]-1,Y[1]-.8)],cz+.3,cz+2.2,'Fichas',M['preto'])
    p.caixa('t',*sd,3.0,'Fichas',M['metal'])
    for (r,h,k) in outros: p.caixa('t',*r,h,'Componentes',M[k])
    bx,by=p.t((fenda[0]+fenda[2])/2,0)[0],0
    fx=sorted((p.t(fenda[0],0)[0],p.t(outros[0][0][0],0)[0]));ya=p.t(0,fenda[3]-1.5)[1];yb=p.t(0,fenda[1]+1.5)[1]
    p.curva([ret(fx[0],ya,fx[1]-.6,yb)],-ESP-1.3,-ESP-1.1,'Componentes',M['fita'])
    # botao, buzina e reset
    p.cil('f',*buz,4.5,.3,5.0,'Botão e buzina',M['preto'],.2);p.cil('f',*buz,.9,5.3,.02,'Botão e buzina',M['chip'])
    ex,ey=enc
    p.caixa('f',ex-6.2,ey-5.7,ex+6.2,ey+5.7,2.2,'Botão e buzina',M['verde']);p.caixa('f',ex-5.9,ey-5.85,ex+5.9,ey+5.85,4.3,'Botão e buzina',M['metal'],base=2.2)
    p.cil('f',ex,ey,3.5,6.5,5,'Botão e buzina',M['metal']);p.cil('f',ex,ey,3.0,11.5,10.5,'Botão e buzina',M['metal'],.3)
    p.cil('f',ex,ey,10.5,8.5,15,'Manípulo do botão',M['alu'],.5)
    p.caixa('f',rst[0]-3,rst[1]-3,rst[0]+3,rst[1]+3,3.5,'Botão e buzina',M['preto']);p.cil('f',*rst,1.75,3.5,3.5,'Botão e buzina',M['preto'],.2)
    for g,l in p.g.items():
        import bmesh
        bm=bmesh.new();ms=[]
        for o,m in l:
            me=o.data
            if m: me.materials.clear();me.materials.append(m)
            off={}
            for i,x in enumerate(me.materials):
                if x not in ms: ms.append(x)
                off[i]=ms.index(x)
            for f in me.polygons: f.material_index=off.get(f.material_index,0)
            bm.from_mesh(me)
        nm=bpy.data.meshes.new(f'{nome} - {g}');bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
        bm.to_mesh(nm);[nm.materials.append(x) for x in ms]
        ob=bpy.data.objects.new(f'{nome} - {g}',nm);col.objects.link(ob)
        nm.shade_smooth();nm.set_sharp_from_angle(angle=math.radians(35))
        for o,_ in l: bpy.data.objects.remove(o)
    for me in list(bpy.data.meshes):
        if not me.users: bpy.data.meshes.remove(me)
    for t in list(bpy.data.texts): bpy.data.texts.remove(t)
    t=bpy.data.texts.new('Anexo');t.use_fake_user=True;t.write(anexo)
    bpy.context.preferences.filepaths.save_version=0
    os.makedirs(OUT+'/pecas/ecra_e_caixa',exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT+'/pecas/ecra_e_caixa/'+ficheiro,compress=True,relative_remap=False)
COM='''
Origem no centro da placa, na face da frente; o ecrã olha para +Z e o lado de cima é +Y.
Estimado (as folhas não dão alturas): placa 1,6 mm, espessura do ecrã, alturas das fichas e do botão. Confirmar com o paquímetro antes de fechar a caixa.
O manípulo do botão é um objeto à parte, para se poder esconder.
Modo toque: cabo de 5 fios na RS232. Modo 12864: cabos flat de 10 vias nas EXP.
'''
faz('Ecrã TFT35 V3.0','ecra_tft35_v3.blend',110,55.71,2,[(3,3.08),(106.76,3.08),(3,52.45),(106.76,52.45)],(42.04,16.84,44.24,38.82),(8.24,.54,90.89,55.06),4.3,(2.2,1.9,7.2,1.9),'tft35',
  [(21.28,31.28,.75,6.79,2,1),(31.97,44.52,.75,6.79,3,1),(45.22,57.77,.75,6.79,3,1),(58.55,71.09,.75,6.79,3,1),(71.95,84.49,.75,6.79,3,1),(85.27,102.82,.75,6.79,5,1),(73.97,91.52,48.88,54.93,5,0)],
  [(6.63,26.63,45.7,54.17),(27.05,47.05,45.7,54.17),(47.5,67.5,45.7,54.17)],(.52,6.75,14.02,18.73),(93.12,13.69,109.82,40.16),
  [((55.24,15.22,60.74,40.21),2,'ficha'),((70.77,17.36,83.27,29.85),1.5,'chip'),((33.2,23.84,39,31.15),2.3,'chip'),((20.19,22.1,25.52,32.43),8.5,'preto'),((67.89,38.95,71.22,44.14),1.2,'chip'),((82.41,40.29,86.62,44.49),1,'chip'),((92.9,47.2,102.9,54.6),1.6,'chip')],
  (101.15,12.95),(100.91,29.35),(100.16,48.73),
  'Ecrã BIGTREETECH TFT35 V3.0\n\nMedidas: folhas TFT35 V3.0-SIZE-TOP e SIZE-BOT, em https://github.com/bigtreetech/BIGTREETECH-TFT35-V3.0 (licença não indicada).\nPlaca 110 x 55,77 mm; furos de 3,2 mm a 103,76 x 49,43 mm; ecrã 82,65 x 54,5 mm.\nEXP1 e EXP2: RAMPS e MKS. EXP3: placas E3 (SKR E3-DIP).'+COM)
faz('Ecrã TFT24 V1.1','ecra_tft24.blend',105,45.95,1,[(2.39,2.41),(102.47,2.41),(2.39,43.56),(102.47,43.56)],(42,11.81,44.2,33.78),(21.1,1.18,82.32,44.24),4.0,(1.9,1.9,3.0,1.9),'tft24',
  [(25.73,35.73,.19,6.23,2,1),(36.4,53.95,.19,6.23,5,1),(80.22,97.77,.19,6.23,5,1)],
  [(5.87,25.87,35.87,44.35),(26.2,46.2,35.87,44.35)],(.57,4.76,14.07,16.75),(88.1,10.65,104.8,37.14),
  [((54.7,10.2,60.2,35.2),2,'ficha'),((69.19,18.29,78.6,27.6),1.5,'chip'),((21.8,15.8,29.3,21.6),2.3,'chip'),((70.79,5.87,75.9,11.36),1,'chip'),((69.1,36.3,72.5,41.4),1.2,'chip')],
  (97.19,10.59),(95.46,26.5),(91.54,42.31),
  'Ecrã BIGTREETECH TFT24 V1.1\n\nMedidas: folhas TFT24-V1.1 TOP-SIZE e BOT-SIZE, em https://github.com/bigtreetech/BIGTREETECH-TFT24-V1.1 (licença não indicada).\nPlaca 105 x 46 mm; furos a 100,08 x 41,15 mm (diâmetro de 3,2 mm lido na fotografia de Ricardo); ecrã 61,2 x 43,1 mm.\nSó tem EXP1 e EXP2. Nas placas E3, com uma só ficha, precisa de um cabo adaptador para o modo 12864.'+COM)
# submontagem
bpy.ops.wm.open_mainfile(filepath=SRC+'/ecra_e_caixa.blend')
import shutil
from mathutils import Matrix,Vector
base=Matrix.Translation((2.7095,-278.8185,17.2126))@Matrix.Rotation(math.atan2(.4290,.9033),4,'X')
c=bpy.data.collections['ECRÃ E CAIXA']
for nome,f,W,H,x in (('Ecrã TFT35 V3.0','ecra_tft35_v3.blend',110,55.71,-51.97-12-55),('Ecrã TFT24 V1.1','ecra_tft24.blend',105,45.95,41.38+12+52.5)):
    with bpy.data.libraries.load(OUT+'/pecas/ecra_e_caixa/'+f,link=True) as (a,b): b.collections=[nome]
    k=b.collections[0];k.library.filepath='//pecas/ecra_e_caixa/'+f;k.library.name=f
    e=bpy.data.objects.new(nome,None);e.instance_type='COLLECTION';e.instance_collection=k;e.empty_display_size=10;c.objects.link(e)
    e.matrix_world=base@Matrix.Translation((x,-25.6+H/2,-.1))
t=bpy.data.texts['Anexo'];t.write('\n\n2027-01-01: os três ecrãs BIGTREETECH que Ricardo tem (TFT35-E3 V3.0, TFT35 V3.0 e TFT24 V1.1) lado a lado à frente da máquina, no mesmo plano. Sítio provisório, só para se verem: cada um é um Empty que se arrasta ou esconde.')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/ecra_e_caixa.blend',compress=True,relative_remap=False)
