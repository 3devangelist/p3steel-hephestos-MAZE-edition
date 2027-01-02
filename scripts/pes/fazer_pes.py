# Pés em TPU em Geometry Nodes. uso: python3 fazer_pes.py <pasta blender do repositório> <pasta de saída blender>
# Cada pé é simétrico em X. Origem: meio do pé (X), face da chapa do lado da orelha (Y), fundo da chapa (Z). +Y = lado da orelha.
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
def fazer(ficheiro,nome,par,furos,aba_atras,chave,anexo):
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
    x1,la=P['Meio comprimento'],P['Altura das abas'];x0=-x1
    ye=P['Espessura do lado da orelha'];yi=-3-P['Espessura do outro lado'];zc=P['Altura do furo']
    af=P['Distância do furo ao meio'] if len(furos)==2 else 0
    # corpo e sola alargada
    corpo=casco(oct(x0,x1,yi,ye,-h+2,c)+oct(x0,x1,yi,ye,la-c,c)+oct(x0+c,x1-c,yi+c,ye-c,la,c*.4142))
    def so(z,e):return oct(x0-e,x1+e,yi-e,ye+e,z,c)
    sola=casco(so(-1.5,0)+so(-h+c,ab)+[(x,y,z) for x,y,z in oct(x0-ab+c,x1+ab-c,yi-ab+c,ye+ab-c,-h,c*.4142)])
    # orelha: hexágono de bico para cima, com base a abrir
    R=P['Raio do hexágono'];ap=R*.8660254;zt=zc-R*.5;b=P['Meia largura da base da orelha']
    dz=zt+2;dx=b-ap;q=(dx*dx+dz*dz).op(.5,'POWER').op(dz,'DIVIDE')  # recuo horizontal para um chanfro igual no lado inclinado
    partes=[sola]
    for sf in furos:
        xc=af*sf
        def hexa(r,y):return [(xc+r*math.cos(math.radians(30+60*k)),y,zc+r*math.sin(math.radians(30+60*k))) for k in range(6)]
        partes.append(casco(hexa(R,f)+hexa(R,ye-c)+hexa(R-c*1.1547,ye)))
        def tra(t,y):return [(xc+m*(w-t*g_),y,z) for m in(1,-1) for w,g_,z in((ap,1,zt+R*.5),(ap,1,zt),(b,q,-2))]
        partes.append(casco(tra(0*c,f)+tra(0*c,ye-c)+tra(c,ye)))
    m=bl('UNION',corpo,partes)
    # rasgo da chapa (3 mm), entrada chanfrada do outro lado
    cortes=[caixa(x0-20,x1+20,-3-f,f,0,60)]
    def cunha(a,bb,cc,p0,p1):return casco([(p,w[0],w[1]) for w in(a,bb,cc) for p in(p0,p1)])
    ys=-3-f
    if aba_atras:cortes.append(cunha((ys+.5,la-c-.5),(ys+.5,la+.5),(ys-c-.5,la+.5),x0-20,x1+20))
    else:  # sem aba do outro lado; baixa para as pernas da chapa lateral (2 mm), com um apoio ao meio
        bx,ma_=P['Rebaixo para a perna da chapa'],P['Meia largura do apoio'];d=bx+.15
        cortes.append(caixa(x0-20,x1+20,yi-20,ys+.01,-d,60))
        for m_ in(1,-1):cortes.append(casco([(m_*x,y,z) for y in(ys-.5,f) for x,z in((ma_-.5,.5),(ma_+d,-d),(x1+20,-d),(x1+20,.5))]))
        cortes.append(cunha((yi-1.2,-d-c-1),(yi-1.2,-d+.5),(yi+c+.3,-d+.5),x0-20,x1+20))
    # furo e caixa da cabeça ou da porca
    def cil(xc,r,y0,y1,n=64):
        return casco([(xc+r*math.cos(2*math.pi*k/n),y,zc+r*math.sin(2*math.pi*k/n)) for k in range(n) for y in(y0,y1)])
    for sf in furos:
        cortes.append(cil(af*sf,P['Diâmetro do furo']*.5,-1 if not chave else -2,40))
        cortes.append(cil(af*sf,P['Diâmetro da caixa da cabeça']*.5,P['TPU debaixo do aperto'],40))
    if chave:  # ressalto oval que entra no rasgo de 16x8 da chapa e não deixa o pé rodar
        rc=4-P['Folga da chave no rasgo'];fc=P['Fundura da chave']
        rasgo,*cortes=cortes;m=bl('DIFFERENCE',m,[rasgo])
        def est(r_,y):return [(sx*4+r_*math.cos(math.radians(-90*sx+180*k/32*sx)) ,y,zc+r_*math.sin(math.radians(-90*sx+180*k/32*sx))) for sx in(1,-1) for k in range(33)]
        m=bl('UNION',m,[casco(est(rc,f+1)+est(rc,-fc))])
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
comum={'Chanfro':1.0,'Folga no encaixe':.05,'Altura por baixo da chapa':8,'Alargamento da sola':2.5,'Raio do hexágono':8.6,'Diâmetro do furo':3.4,
 'Hexágonos do piso, entre faces':6,'Largura dos sulcos':1.2,'Fundura dos sulcos':1,'Moldura do piso':2,'Espessura do lado da orelha':6,'Espessura do outro lado':3.15,
 'TPU debaixo do aperto':2.5,'Diâmetro da caixa da cabeça':7.4}
A="""%s
Peça impressa em TPU, com a sola na mesa da impressora, sem suportes. Tudo em Geometry Nodes, num só modificador com as medidas à vista.
Sítio marcado a verde por Ricardo (2 de janeiro de 2027), igual dos dois lados da máquina. Sem furos novos. Simétrico: a mesma peça serve dos dois lados, sem espelho.
Chanfros todos de 1 mm. Folga à chapa de 0,05 mm por lado: Ricardo disse que em TPU a folga faz menos falta.
%s
Por testar numa impressão.
"""
T={'frente':lambda:fazer('pe_frente_tpu','Pé da frente (TPU)',{**comum,'Altura por baixo da chapa':14.4,'Meio comprimento':30.5,'Altura das abas':4.4,'Altura do furo':8.6,'Meia largura da base da orelha':13.4,'Distância do furo ao meio':15.5},(1,-1),True,False,
 A%('Pé da frente (2 por máquina)','Dois M3x12 com anilha e porca de freio, nos furos livres de 3,2 mm da chapa da frente (X 35 e 66, Z 13). Ali o fundo da chapa está a Z 4,4; só os cantos descem até -2.')),
'rasgo':lambda:fazer('pe_rasgo_tpu','Pé do rasgo (TPU)',{**comum,'Altura por baixo da chapa':10,'Meio comprimento':12,'Meia largura da base da orelha':10.5,'Folga da chave no rasgo':.05,'Fundura da chave':1.3,'Altura das abas':3.2,'Altura do furo':10,'Rebaixo para a perna da chapa':2,'Meia largura do apoio':2.6},(1,),False,True,
 A%('Pé do rasgo (4 por máquina: dois no pórtico, dois atrás nas laterais)','Rasgos de 16x8 mm da chapa principal (X 105, Z 10) e das laterais (Y 100,5, Z 10). O ressalto oval entra no rasgo e não deixa rodar. M3x12 com anilha; do outro lado "Fuso do rasgo", anilha e porca de freio. Atrás, à direita, um Bossard 3x15 com anilha, que também segura a tampa dos 230 V.\nO rebaixo é para as pernas das laterais, que começam logo ao lado do rasgo e descem 2 mm. Sem aba do outro lado, por causa da tampa dos 230 V.'))}
import subprocess
if '--so' in sys.argv:T[sys.argv[sys.argv.index('--so')+1]]()
else:
    P_=[subprocess.Popen([sys.executable,os.path.abspath(__file__),'--so',k,rep,out]) for k in T]
    sys.exit(max(p.wait() for p in P_))
