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
def fazer(ficheiro,nome,par,furos,chave,anexo):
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
    c,f,h=P['Chanfro'],P['Folga no encaixe'],P['Altura por baixo da chapa']
    x1,la=P['Meio comprimento'],P['Altura da base'];x0=-x1
    ye=P['Espessura'];yi=-P['Apoio por baixo da chapa'];zc=P['Altura do furo']
    af=P['Distância do furo ao meio'] if len(furos)==2 else 0
    # base: encostada à face de dentro da chapa, com um apoio por baixo que não chega à face de fora
    base=casco(oct(x0,x1,yi,ye,-h+c,c)+oct(x0,x1,yi,ye,la-c,c)+[(x,y,z) for s_,z in((-1,-h),(1,la)) for x,y,z in oct(x0+c,x1-c,yi+c,ye-c,z,c*.4142)])
    # orelhas: hexágono de bico para cima, a abrir para a base
    R=P['Raio do hexágono'];ap=R*.8660254;zt=zc-R*.5;b=P['Meia largura da base da orelha']
    dz=zt-la+c;dx=b-ap;q=(dx*dx+dz*dz).op(.5,'POWER').op(dz,'DIVIDE')  # recuo horizontal para um chanfro igual no lado inclinado
    partes=[]
    for sf in furos:
        xc=af*sf
        def hexa(r,y):return [(xc+r*math.cos(math.radians(30+60*k)),y,zc+r*math.sin(math.radians(30+60*k))) for k in range(6)]
        partes.append(casco(hexa(R,f)+hexa(R,ye-c)+hexa(R-c*1.1547,ye)))
        def tra(t,y):return [(xc+m*(w-t*g_),y,z) for m in(1,-1) for w,g_,z in((ap,1,zt+R*.5),(ap,1,zt),(b,q,la-c))]
        partes.append(casco(tra(0*c,f)+tra(0*c,ye-c)+tra(c,ye)))
    m=bl('UNION',base,partes)
    m=bl('DIFFERENCE',m,[caixa(x0-20,x1+20,yi-20,f,0,60)])  # lugar da chapa
    cortes=[]
    if chave:  # rebaixo para as pernas da chapa lateral, com um apoio ao meio
        bx,ma_=P['Rebaixo para a perna da chapa'],P['Meia largura do apoio'];d=bx+f
        for m_ in(1,-1):cortes.append(casco([(m_*x,y,z) for y in(yi-5,f) for x,z in((ma_-.5,.5),(ma_+d,-d),(x1+20,-d),(x1+20,.5))]))
        k=4-f;fc=P['Fundura da chave']  # ressalto que entra na parte direita do rasgo de 16x8
        m=bl('UNION',m,[casco([(x,y,zc+z) for x in(-4,4) for y,g_ in((f+1,0),(-fc+.3,0),(-fc,.3)) for z in(k-g_,g_-k)])])
    def cil(xc,r,y0,y1,n=64,rot=0):
        return casco([(xc+r*math.cos(rot+2*math.pi*k/n),y,zc+r*math.sin(rot+2*math.pi*k/n)) for k in range(n) for y in(y0,y1)])
    for sf in furos:
        cortes.append(cil(af*sf,P['Diâmetro do furo']*.5,-2.5,40))
        cortes.append(cil(af*sf,P['Porca entre faces']*.57735,P['TPU debaixo da porca'],40,6,math.radians(30)))
    m=bl('DIFFERENCE',m,cortes)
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
comum={'Chanfro':.5,'Folga no encaixe':.05,'Espessura':5,'Apoio por baixo da chapa':2,'Raio do hexágono':7,'Diâmetro do furo':3.4,'Porca entre faces':5.8,'TPU debaixo da porca':2.1}
A="""%s
Peça impressa em TPU, com a sola na mesa da impressora. Tudo em Geometry Nodes, num só modificador com as medidas à vista.
Sítios marcados a verde por Ricardo (2 de janeiro de 2027, 01:30). Às 10:40 Ricardo pediu: levantar a impressora só 1 mm, pés menos volumosos, por dentro da estrutura, com o mínimo por fora.
O chão fica a Z -3 e as pernas das chapas a Z -2. O apoio por baixo da chapa fica 1 mm recuado da face de fora.
Simétrico: a mesma peça serve dos dois lados, sem espelho. Folga de 0,05 mm, porque o TPU cede.
%s
Por testar numa impressão.
"""
T={'frente':lambda:fazer('pe_frente_tpu','Pé da frente (TPU)',{**comum,'Altura por baixo da chapa':7.4,'Meio comprimento':23.5,'Altura da base':2,'Altura do furo':8.6,'Meia largura da base da orelha':7.5,'Distância do furo ao meio':15.5},(1,-1),False,
 A%('Pé da frente (2 por máquina)','Dois M3x12 abaulados por fora e porcas de freio metidas no pé, nos furos de 3,2 mm da chapa da frente (X 35 e 66, Z 13).')),
'rasgo':lambda:fazer('pe_rasgo_tpu','Pé do rasgo (TPU)',{**comum,'Altura por baixo da chapa':3,'Meio comprimento':8.5,'Altura da base':2,'Altura do furo':10,'Meia largura da base da orelha':8,'Fundura da chave':1.3,'Rebaixo para a perna da chapa':2,'Meia largura do apoio':2.6},(1,),True,
 A%('Pé do rasgo (4 por máquina: dois no pórtico, dois atrás nas laterais)','Rasgos de 16x8 mm da chapa principal (X 105, Z 10, por trás) e das laterais (Y 100,5, Z 10, por dentro). Por fora, "Fuso do rasgo" e M3x10 de embeber; a porca de freio fica metida no pé. Atrás, à direita, um Bossard 3x12 por dentro prende o pé e a tampa dos 230 V.'))}
import subprocess
if '--so' in sys.argv:T[sys.argv[sys.argv.index('--so')+1]]()
else:
    P_=[subprocess.Popen([sys.executable,os.path.abspath(__file__),'--so',k,rep,out]) for k in T]
    sys.exit(max(p.wait() for p in P_))
