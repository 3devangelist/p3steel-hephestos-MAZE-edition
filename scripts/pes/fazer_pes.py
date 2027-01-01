# Pés em TPU em Geometry Nodes. uso: python3 fazer_pes.py <pasta blender do repositório> <pasta de saída blender>
# Origem de cada pé: eixo do parafuso (X), face da chapa do lado da orelha (Y), fundo da chapa (Z). +Y = lado da orelha, +X = para o canto.
import bpy,sys,math,os
rep,out=[os.path.abspath(a) for a in sys.argv[-2:]]
T30=math.tan(math.radians(30))
class E:  # expressão numérica em nós
    def __init__(s,g,v):s.g,s.v=g,v
    def op(s,o,k,r=False):
        n=s.g.nodes.new('ShaderNodeMath');n.operation=k;a,b=(o,s) if r else (s,o)
        for i,x in enumerate((a,b)):
            if isinstance(x,E): s.g.links.new(x.v,n.inputs[i])
            else: n.inputs[i].default_value=x
        return E(s.g,n.outputs[0])
    def __add__(s,o):return s.op(o,'ADD')
    def __radd__(s,o):return s.op(o,'ADD')
    def __sub__(s,o):return s.op(o,'SUBTRACT')
    def __rsub__(s,o):return s.op(o,'SUBTRACT',True)
    def __mul__(s,o):return s.op(o,'MULTIPLY')
    def __rmul__(s,o):return s.op(o,'MULTIPLY')
    def __neg__(s):return s.op(-1,'MULTIPLY')
def fazer(ficheiro,nome,par,modo,anexo):
    bpy.ops.wm.open_mainfile(filepath=rep+'/pecas/eixo_y/batente_y.blend')
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    for c in list(bpy.data.collections):bpy.data.collections.remove(c)
    for x in list(bpy.data.node_groups):
        if not x.library:bpy.data.node_groups.remove(x)
    mat=next(m for m in bpy.data.materials if m.name=='PEÇAS IMPRESSAS')
    g=bpy.data.node_groups.new(nome,'GeometryNodeTree');I=g.interface
    I.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');I.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    for k,v in par.items():
        s=I.new_socket(k,in_out='INPUT',socket_type='NodeSocketFloat');s.default_value=v
    s=I.new_socket('Material',in_out='INPUT',socket_type='NodeSocketMaterial');s.default_value=mat
    N,L=g.nodes.new,g.links.new;gi=N('NodeGroupInput');P={k:E(g,gi.outputs[k]) for k in par}
    def vec(p):
        n=N('ShaderNodeCombineXYZ')
        for i,x in enumerate(p):
            if isinstance(x,E):L(x.v,n.inputs[i])
            else:n.inputs[i].default_value=x
        return n.outputs[0]
    def casco(pts):  # sólido convexo pelos vértices
        j=N('GeometryNodeJoinGeometry')
        for p in pts:
            q=N('GeometryNodeMeshLine');q.inputs['Count'].default_value=1;L(vec(p),q.inputs['Start Location']);L(q.outputs[0],j.inputs[0])
        h=N('GeometryNodeConvexHull');L(j.outputs[0],h.inputs[0]);return h.outputs[0]
    def bl(op,a,bs):
        n=N('GeometryNodeMeshBoolean');n.operation=op;n.solver='MANIFOLD'
        if op=='DIFFERENCE':
            L(a,n.inputs['Mesh 1'])
            for b in bs:L(b,n.inputs['Mesh 2'])
        else:
            for b in [a]+bs:L(b,n.inputs['Mesh 2'])
        return n.outputs[0]
    def oct(x0,x1,y0,y1,z,c):return [(x0+c,y0,z),(x1-c,y0,z),(x1,y0+c,z),(x1,y1-c,z),(x1-c,y1,z),(x0+c,y1,z),(x0,y1-c,z),(x0,y0+c,z)]
    def caixa(x0,x1,y0,y1,z0,z1):return casco([(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)])
    c,f,h,ab=P['Chanfro'],P['Folga no encaixe'],P['Altura por baixo da chapa'],P['Alargamento da sola']
    x0,x1,la=P['Início (X)'],P['Fim (X)'],P['Altura das abas']
    ye=P['Espessura do lado da orelha'];yi=-3-P['Espessura do outro lado'];zc=P['Altura do furo']
    # corpo e sola alargada
    corpo=casco(oct(x0,x1,yi,ye,-h+2,c)+oct(x0,x1,yi,ye,la-c,c)+oct(x0+c,x1-c,yi+c,ye-c,la,c*.4142))
    def so(z,e):return oct(x0-e,x1+e,yi-e,ye+e,z,c)
    sola=casco(so(-1.5,0)+so(-h+c,ab)+[(x,y,z) for x,y,z in oct(x0-ab+c,x1+ab-c,yi-ab+c,ye+ab-c,-h,c*.4142)])
    # orelha: hexágono de bico para cima, com base a abrir a 30 graus
    R=P['Raio do hexágono'];ap=R*.8660254
    def hexa(r,y):return [(r*math.cos(math.radians(30+60*k)),y,zc+r*math.sin(math.radians(30+60*k))) for k in range(6)]
    orelha=casco(hexa(R,f)+hexa(R,ye-c)+hexa(R-c*1.1547,ye))
    zt=zc-R*.5;b=ap+(zt+2)*T30
    def tra(d,y):t=d*(1/math.cos(math.radians(30)));return [(s*(ap-t),y,zt+R*.5) for s in(1,-1)]+[(s*(ap-t),y,zt) for s in(1,-1)]+[(s*(b-t),y,-2) for s in(1,-1)]
    pesc=casco(tra(0*c,f)+tra(0*c,ye-c)+tra(c,ye))
    m=bl('UNION',corpo,[sola,orelha,pesc])
    # rasgo da chapa (3 mm), entrada chanfrada do lado de dentro
    cortes=[caixa(x0-20,x1+20,-3-f,f,0,60)]
    def cunha(a,bb,cc,eixo,p0,p1):
        pts=[]
        for q in(a,bb,cc):
            for p in(p0,p1):pts.append({'x':(p,q[0],q[1]),'y':(q[0],p,q[1]),'z':(q[0],q[1],p)}[eixo])
        return casco(pts)
    ys=-3-f
    cortes.append(cunha((ys+.5,la-c-.5),(ys+.5,la+.5),(ys-c-.5,la+.5),'x',x0-20,x1+20))
    # recorte da aba onde passa a outra chapa
    xr=P['Recorte a partir de (X)']
    if modo=='canto': ya,yb,yd=yi-20,ys+.5,1   # tira a aba de dentro
    else: ya,yb,yd=f-.5,ye+20,-1               # tira a aba da frente
    cortes.append(caixa(xr,x1+20,ya,yb,0,60))
    cortes.append(cunha((xr+.5,la-c-.5),(xr+.5,la+.5),(xr-c-.5,la+.5),'y',ya,yb))
    yo=yi if modo=='canto' else ye;e=1 if modo=='canto' else -1
    cortes.append(cunha((xr+.5,yo+e*(c+.5)),(xr+.5,yo-e*.5),(xr-c-.5,yo-e*.5),'z',0,60))
    if modo=='canto':cortes.append(cunha((xr+.5,ys-c-.5),(xr+.5,ys+.5),(xr-c-.5,ys+.5),'z',0,60))
    # furo e caixa da cabeça ou da porca
    def cil(r,y0,y1,n,rot=0):
        return casco([(r*math.cos(rot+2*math.pi*k/n),y,zc+r*math.sin(rot+2*math.pi*k/n)) for k in range(n) for y in(y0,y1)])
    cortes.append(cil(P['Diâmetro do furo']*.5,-1,40,64))
    fundo=P['TPU debaixo do aperto']
    if modo=='canto':cortes.append(cil(P['Diâmetro da caixa da cabeça']*.5,fundo,40,64))
    else:cortes.append(cil(P['Porca entre faces']*.57735,fundo,40,6,math.radians(30)))
    m=bl('DIFFERENCE',m,cortes)
    # piso: hexágonos separados por sulcos
    pa,su,pr=P['Hexágonos do piso, entre faces'],P['Largura dos sulcos'],P['Fundura dos sulcos']
    marg=P['Moldura do piso'];ax0,ax1,ay0,ay1=x0-ab+marg,x1+ab-marg,yi-ab+marg,ye+ab-marg
    chao=casco([(x,y,z) for z in(-h-1,-h+pr) for x,y,_ in oct(ax0,ax1,ay0,ay1,0,c)])
    gr=N('GeometryNodeMeshGrid');gr.inputs['Vertices X'].default_value=17;gr.inputs['Vertices Y'].default_value=5
    ps=pa+su;L((ps*16).v,gr.inputs['Size X']);L((ps*.8660254*4).v,gr.inputs['Size Y'])
    pos=N('GeometryNodeInputPosition');sep=N('ShaderNodeSeparateXYZ');L(pos.outputs[0],sep.inputs[0])
    fil=E(g,sep.outputs[1]).op(1,'MULTIPLY')
    nl=N('ShaderNodeMath');nl.operation='DIVIDE';L(fil.v,nl.inputs[0]);L((ps*.8660254).v,nl.inputs[1])
    ro=N('ShaderNodeMath');ro.operation='ROUND';L(nl.outputs[0],ro.inputs[0]);mo=N('ShaderNodeMath');mo.operation='FLOORED_MODULO';L(ro.outputs[0],mo.inputs[0]);mo.inputs[1].default_value=2
    sp=N('GeometryNodeSetPosition');L(gr.outputs[0],sp.inputs['Geometry']);L(vec((E(g,mo.outputs[0])*ps*.5+(x0+x1)*.5,(yi+ye)*.5,0)),sp.inputs['Offset'])
    hx=casco([(pa*.57735*math.cos(math.radians(30+60*k)),pa*.57735*math.sin(math.radians(30+60*k)),z) for k in range(6) for z in(-h-3,-h+4)])
    ip=N('GeometryNodeInstanceOnPoints');L(sp.outputs[0],ip.inputs['Points']);L(hx,ip.inputs['Instance']);rz=N('GeometryNodeRealizeInstances');L(ip.outputs[0],rz.inputs[0])
    m=bl('DIFFERENCE',m,[bl('DIFFERENCE',chao,[rz.outputs[0]])])
    sm=N('GeometryNodeSetMaterial');L(m,sm.inputs['Geometry']);L(gi.outputs['Material'],sm.inputs['Material'])
    go=N('NodeGroupOutput');L(sm.outputs[0],go.inputs[0])
    for i,n in enumerate(g.nodes):n.location=((i%24)*190,-(i//24)*230)
    go.location=(4700,0)
    me=bpy.data.meshes.new(nome);me.from_pydata([(0,0,0)],[],[]);o=bpy.data.objects.new(nome,me);me.materials.append(mat)
    col=bpy.data.collections.new(nome);col['peca_tipo']='Imprimir';bpy.context.scene.collection.children.link(col);col.objects.link(o)
    md=o.modifiers.new(nome,'NODES');md.node_group=g
    t=bpy.data.texts.get('Anexo') or bpy.data.texts.new('Anexo');t.clear();t.write(anexo)
    dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg).data
    import bmesh;b=bmesh.new();b.from_mesh(ev);b2=[e for e in b.edges if len(e.link_faces)!=2];bmesh.ops.triangulate(b,faces=b.faces[:])
    V=[v.co for v in b.verts]
    print('##',nome,'vértices',len(V),'arestas abertas',len(b2),'volume cm3',round(b.calc_volume()/1000,2),'caixa',[round(min(v[i] for v in V),2) for i in range(3)],[round(max(v[i] for v in V),2) for i in range(3)],'ilhas',ilhas(b),[w.message for w in md.node_warnings])
    md2=ev.copy();oo=bpy.data.objects.new('x',md2)
    stl(b,out+'/../../stl/'+ficheiro+'.stl');b.free();bpy.data.objects.remove(oo);bpy.data.meshes.remove(md2)
    os.makedirs(out+'/pecas/pes',exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=f'{out}/pecas/pes/{ficheiro}.blend',compress=True,relative_remap=False)
def ilhas(b):
    vis=set();n=0
    for v in b.verts:
        if v in vis:continue
        n+=1;p=[v];vis.add(v)
        while p:
            for e in p.pop().link_edges:
                for w in e.verts:
                    if w not in vis:vis.add(w);p.append(w)
    return n
def stl(b,f):
    import struct
    os.makedirs(os.path.dirname(f),exist_ok=True)
    with open(f,'wb') as h:
        h.write(b'\0'*80+struct.pack('<I',len(b.faces)))
        for q in b.faces:h.write(struct.pack('<12fH',*q.normal,*[x for v in q.verts for x in v.co],0))
bpy.context.preferences.filepaths.save_version=0
comum={'Chanfro':1.0,'Folga no encaixe':.15,'Altura por baixo da chapa':8,'Alargamento da sola':2.5,'Raio do hexágono':8.6,'Diâmetro do furo':3.4,
 'Hexágonos do piso, entre faces':6,'Largura dos sulcos':1.2,'Fundura dos sulcos':1,'Moldura do piso':2}
A="""%s
Peça impressa em TPU, com a sola na mesa da impressora, sem suportes. Tudo em Geometry Nodes, num só modificador com as medidas à vista.
Pedido de Ricardo (1 de janeiro de 2027): pés em TPU, apertados com parafuso para não saírem. Sem furos novos na estrutura.
Chanfros todos iguais; folga de encaixe 0,15 mm de cada lado da chapa; 8 mm por baixo da estrutura.
%s
Por testar numa impressão.
"""
fazer('pe_canto_tpu','Pé do canto (TPU)',{**comum,'Início (X)':-15,'Fim (X)':61,'Altura das abas':6,'Espessura do lado da orelha':6,'Espessura do outro lado':3.15,'Altura do furo':15,'Recorte a partir de (X)':51.35,'TPU debaixo do aperto':2.5,'Diâmetro da caixa da cabeça':7.4},'canto',
 A%('Pé do canto (4 por máquina, dois deles em espelho)','M3x12 com anilha e porca de freio, nos furos livres de 3,2 mm (X 66, Z 13) da chapa da frente e da de trás. Atrás, à direita, em vez do M3x12 vai um Bossard 3x15 com anilha, que também segura o suporte do fim de curso Y.\nO recorte da aba de dentro é para a chapa lateral.'))
fazer('pe_portico_tpu','Pé do pórtico (TPU)',{**comum,'Chanfro':.8,'Início (X)':-15,'Fim (X)':28,'Altura das abas':5.2,'Espessura do lado da orelha':7,'Espessura do outro lado':2.75,'Altura do furo':12,'Recorte a partir de (X)':22.35,'TPU debaixo do aperto':2.1,'Porca entre faces':5.8},'portico',
 A%('Pé do pórtico (2 por máquina, um deles em espelho)','Rasgo livre de 16x8 mm (X 165, Z 10) da chapa principal, com o "Fuso do rasgo" por trás, M3x10 de embeber DIN 7991 e porca de freio metida na orelha.\nA orelha fica a 1 mm do motor do Z. À direita, montar antes da tampa dos 230 V.'))
