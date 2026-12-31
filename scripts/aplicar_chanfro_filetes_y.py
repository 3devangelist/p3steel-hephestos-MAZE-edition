# Suporte do fim de curso Y (lado direito): sem rasgos da fita, chanfro a 45 graus no degrau e filetes de 3 mm (Ricardo, 2026-12-31)
# Uso: python aplicar_chanfro_filetes_y.py <fins_de_curso.blend> [saida.blend]. Pode correr com o ficheiro ja aberto: aplicar(bpy.data)
import bpy,sys,math,os
AQ=os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else '/mnt/project-files/fins-de-curso/v4'
def aplicar():
    D=bpy.data;NOME='Suporte do fim de curso Y (lado direito)';o=D.objects[NOME];md=next(m for m in o.modifiers if m.type=='NODES' and m.node_group.name.startswith(NOME));velho=md.node_group
    IMP=next(m for m in D.materials if m.name=='PEÇAS IMPRESSAS')
    s=open(os.path.join(AQ,'fazer_fins_de_curso.py')).read();N=dict(bpy=bpy,math=math,sys=sys,MAT={m.name:m for m in D.materials})
    exec(s[s.index("class E:"):s.index("# ---- placa:")],N);exec(s[s.index("def abre(g)"):s.index("# ---- suporte X")],N)
    XP,YP,ZP=70.3,103.5,11.5;X0=61.7;yc=126.45
    velho.name=NOME+' (antes)'
    g=N['G'](NOME,'Aparafusado a dois furos que a chapa de tras ja tem (X 66, Z 13 e 33). Placa ao alto. Imprimir deitado, com a face lisa na mesa')
    C,L,T,F1,DF,FB=N['comuns'](g);fr,ps,cb,ch=N['abre'](g)
    yt=g.inp('Recuo da placa (Y da aresta de trás)',YP,100,106,'103,5 dispara com a mesa a +108,0; cada mm muda o disparo 1 mm');gr=g.inp('Folga para as soldas',2.5,1,4)
    R=g.inp('Filete dos cantos (mm)',3,.2,3,'Raio nos seis cantos do contorno');RB=g.inp('Filete da aresta de baixo (mm)',3,.2,3,'Aresta de cima do lado de baixo, do bloco dos parafusos até à placa')
    fp=g.inp('Folga da placa ao chanfro (mm)',1,.5,8,'Da aresta de trás da placa ao início do chanfro')
    ZB=8.9;h=XP-T-X0;w=h-gr;yf=yt-L+.9;xb=yt+fp+(ZB-w);topo=ZP+C-.3
    def contorno(alt):
        p=g.pol([(yf+8,8.2),(yc,8.2),(yc,40),(yt+1,topo),(yf,topo),(yf,17)],alt)
        fc=[n for n in g.t.nodes if n.bl_idname=='GeometryNodeFillCurve'][-1];li=fc.inputs[0].links[0];src=li.from_socket;g.t.links.remove(li)
        f=g.n('GeometryNodeFilletCurve');f.inputs['Mode'].default_value='Poly';f.inputs['Count'].default_value=16;g.put(src,f.inputs['Curve']);g.put(R,f.inputs['Radius']);g.put(f.outputs[0],fc.inputs[0]);return p
    def lado(pts,y0,y1):                     # contorno (x,z) extrudido em y, de y0 a y1
        return g.tr(g.pol([(a,b) for a,b in pts],y1-y0),(0,y1,0),(math.pi/2,0,0))
    def bo(op,a,*bs):
        k=g.n('GeometryNodeMeshBoolean',operation=op,solver='MANIFOLD')
        if op=='DIFFERENCE':g.put(a,k.inputs['Mesh 1'])
        else:g.put(a,k.inputs['Mesh 2'])
        for q in bs:g.put(q,k.inputs['Mesh 2'])
        return k.outputs[0]
    # degrau: chanfro a 45 graus com a altura toda; o bloco dos parafusos fica do mesmo tamanho
    perfil=lado([(80,-1),(140,-1),(140,ZB),(xb,ZB),(xb-(ZB-w),w),(80,w)],0,70)
    corpo=bo('INTERSECT',contorno(12),perfil)
    corpo=bo('INTERSECT',corpo,g.box(80,140,0,70,0,20))
    ra=bo('INTERSECT',contorno(12),g.box(yf-1,yt-FB+2.1,17,60,0,h))
    return g,corpo,ra,dict(o=o,md=md,velho=velho,IMP=IMP,yt=yt,FB=FB,h=h,F1=F1,DF=DF,fr=fr,ZP=ZP,X0=X0,yc=yc,RB=RB,ZB=ZB,w=w,xb=xb,bo=bo,yf=yf)
def fechar(g,corpo,ra,v,filete=True):
    bo=v['bo']
    if filete:
        # escolhe as arestas do topo (face de cima com normal para +z e lado com normal horizontal) abaixo de y = 17
        f=g.n
        en=f('GeometryNodeInputMeshEdgeVertices');sp=[f('ShaderNodeSeparateXYZ') for _ in(0,1)]
        for i in(0,1):g.t.links.new(en.outputs[2+i],sp[i].inputs[0])
        def E(i,k):return N_E(g,sp[i].outputs[k])
        N_E=type(v['RB'])
        def cmp(a,op,b):
            c=f('FunctionNodeCompare',data_type='FLOAT',operation=op);g.put(a,c.inputs[0]);g.put(b,c.inputs[1]);return c.outputs[0]
        def e(*q):
            r=q[0]
            for x in q[1:]:
                k=f('FunctionNodeBooleanMath',operation='AND');g.t.links.new(r,k.inputs[0]);g.t.links.new(x,k.inputs[1]);r=k.outputs[0]
            return r
        an=f('GeometryNodeInputMeshEdgeAngle')
        sel=e(cmp(an.outputs['Unsigned Angle'],'GREATER_THAN',1.2),cmp(E(0,2),'GREATER_THAN',.5),cmp(E(1,2),'GREATER_THAN',.5),cmp(E(0,1),'LESS_THAN',17.),cmp(E(1,1),'LESS_THAN',17.),cmp(E(0,0),'LESS_THAN',v['yc']+.5))
        # fora as arestas da face que encosta a chapa
        k=f('FunctionNodeBooleanMath',operation='NOT');g.t.links.new(e(cmp(E(0,0),'GREATER_THAN',v['yc']-.01),cmp(E(1,0),'GREATER_THAN',v['yc']-.01)),k.inputs[0]);sel=e(sel,k.outputs[0])
        b=f('GeometryNodeMeshBevel');g.put(corpo,b.inputs[0]);g.t.links.new(sel,b.inputs['Selection']);b.inputs['Segments'].default_value=16
        for q in('Start Left Offset','Start Right Offset','End Left Offset','End Right Offset'):g.put(v['RB'],b.inputs[q])
        corpo=b.outputs[0]
    u=bo('UNION',corpo,ra)
    s=bo('DIFFERENCE',u,*[g.cil((v['yt']-v['FB'],v['ZP']+x,v['h']+1),'-z',7.6,v['fr']) for x in(v['F1'],v['F1']+v['DF'])],*[g.cil((v['yc']+1,z,66-v['X0']),'-x',10.3,v['fr']) for z in(13,33)])
    # os valores ficam presos ao identificador: guarda os antigos pelo nome e repoe-nos no grupo novo
    P=v['md'].properties.inputs;ent=lambda G:[i for i in G.interface.items_tree if i.item_type=='SOCKET' and i.in_out=='INPUT' and i.socket_type!='NodeSocketGeometry']
    val={i.name:getattr(P,i.identifier).value for i in ent(v['md'].node_group)}
    gg=g.fim(g.mat(s,v['IMP']));v['md'].node_group=gg;v['md'].name=gg.name
    P=v['md'].properties.inputs
    for i in ent(gg):getattr(P,i.identifier).value=val.get(i.name,i.default_value)
    if v['velho'].users==0:bpy.data.node_groups.remove(v['velho'])
    return gg
if __name__=='__main__':
    a=[x for x in sys.argv if x.endswith('.blend')];bpy.ops.wm.open_mainfile(filepath=a[0])
    fechar(*aplicar());t=bpy.data.texts['Anexo'];x=t.as_string().replace(' Há dois rasgos no suporte para uma fita.','')
    if 'SUPORTE DO Y, ACERTOS' not in x:x=x.rstrip()+"""


SUPORTE DO Y, ACERTOS DE RICARDO (31 de dezembro)
  Sem os dois rasgos da fita. Degrau com chanfro a 45 graus da altura toda (4,4 mm), paralelo à aresta da placa e a 1 mm dela.
  Parede e bloco dos parafusos com o topo à mesma altura. Filetes de 3 mm nos cantos do contorno e na aresta de baixo do bloco.
  Entradas novas: "Filete dos cantos (mm)", "Filete da aresta de baixo (mm)" e "Folga da placa ao chanfro (mm)". Furos, placa e ponto de disparo iguais.
"""
    t.clear();t.write(x)
    bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[-1]),compress=True,relative_remap=False)
