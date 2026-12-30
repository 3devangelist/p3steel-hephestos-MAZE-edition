"""Correia do Y que acompanha a mesa. Já foi corrido; fica como registo.
Uso: python -I correia_y_mesa.py <pasta blender> modulo     (altera correias.blend)
     montagem(): corre-se com P3Steel_montagem.blend aberto (não grava).
A correia já desenhada (corresponde à mesa a +2,3676: o mover_correias.py desenhou-a 2,37 mm ao lado dos pinos) leva em cada vértice a distância ao longo do circuito; o grupo de nós volta a colocá-los para a posição da mesa."""
import bpy,sys,os,math
import numpy as np
RP=20/math.pi;YI,YM,ZC=-193.5,100.72,28.38;Y0=2.3676;NOME='Correia Y - acompanha a mesa';OBJ='CORREIA Y (acompanha a mesa)';COL='CORREIA Y - peças que andam'
A=math.pi*RP;B=YM-YI
def marcar(me):
    """circuito (com a mesa a zero), afastamento à linha primitiva e se é troço corrido; desfaz a curva da malha atual"""
    n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3).astype(float);m=n//4
    q=np.zeros(n);af=np.zeros(n);corre=np.zeros(n,bool)
    # colunas por ordem do comprimento: o troço corrido começa em y=-48,9+Y0 e acaba em y=-30,9+Y0
    y=co[m:2*m,0];z=co[m:2*m,1]    # aresta do dorso
    cima=z>ZC+RP;ini=next(i for i in range(m) if y[i]<-48.9+Y0-.3 and abs(z[i]-(ZC+RP+.376))<.02 and i>m//50 and y[i+20]<y[i])
    fim=next(i for i in range(m-1,0,-1) if y[i]>-30.9+Y0+.3 and abs(z[i]-(ZC+RP+.376))<.02 and y[i-20]>y[i])
    for i in range(ini,fim+1):
        for k in range(4):
            v=i+k*m;Y,Z=co[v,0],co[v,1]
            if Y<YI: t=math.atan2(Z-ZC,Y-YI)%(2*math.pi)-math.pi/2;Q=t*RP;a=math.hypot(Y-YI,Z-ZC)-RP
            elif Y>YM: t=math.atan2(Z-ZC,Y-YM)+math.pi/2;Q=A+B+t*RP;a=math.hypot(Y-YM,Z-ZC)-RP
            elif Z>ZC and i<m/2+0 and i<fim and not baixo(co,m,i): Q=YI-Y;a=Z-ZC-RP
            elif Z<ZC: Q=A+Y-YI;a=ZC-RP-Z
            else: Q=2*A+B+YM-Y;a=Z-ZC-RP
            q[v]=Q+Y0;af[v]=a;corre[v]=True
    for nome,tipo,val in(('circuito','FLOAT',q),('afastamento','FLOAT',af),('corre','BOOLEAN',corre)):
        if nome in me.attributes:me.attributes.remove(me.attributes[nome])
        me.attributes.new(nome,tipo,'POINT').data.foreach_set('value',val.astype(bool if tipo=='BOOLEAN' else np.float32))
def baixo(co,m,i):
    """já passou pelo rolo?"""
    return bool((co[m:m+i,0]<YI-3).any())
def grupo(rolo,polia):
    g=bpy.data.node_groups.new(NOME,'GeometryNodeTree');g.is_modifier=True;g.use_fake_user=True;I=g.interface
    I.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');I.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    def ent(n,t,v=None,d=''):
        s=I.new_socket(n,in_out='INPUT',socket_type=t);s.description=d
        if v is not None:s.default_value=v
        return s
    ent('Seguir a mesa','NodeSocketBool',False,'Ligado, lê a posição Y do objeto Mesa. Desligado, usa a posição à mão')
    ent('Mesa','NodeSocketObject',None,'Objeto que anda no Y')
    ent('Posição à mão','NodeSocketFloat',Y0,'Posição Y da mesa, em mm. Curso de -126,5 a 108,5')
    ent('Rodar as polias','NodeSocketBool',True,'O rolo e a polia rodam com a correia')
    N=g.nodes;L=g.links;gi=N.new('NodeGroupInput');go=N.new('NodeGroupOutput')
    def lig(a,s):
        if isinstance(a,(int,float)):s.default_value=a
        else:L.new(a,s)
    def M(op,a,b=0,rot=None):
        n=N.new('ShaderNodeMath');n.operation=op;lig(a,n.inputs[0]);lig(b,n.inputs[1])
        if rot:n.label=rot
        return n.outputs[0]
    def sw(c,f,t,tipo='FLOAT'):
        n=N.new('GeometryNodeSwitch');n.input_type=tipo;L.new(c,n.inputs[0]);lig(f,n.inputs[1]);lig(t,n.inputs[2]);return n.outputs[0]
    def at(nome,tipo='FLOAT'):
        n=N.new('GeometryNodeInputNamedAttribute');n.data_type=tipo;n.inputs['Name'].default_value=nome;return n.outputs['Attribute']
    def lt(a,b):
        n=N.new('FunctionNodeCompare');n.data_type='FLOAT';n.operation='LESS_THAN';lig(a,n.inputs[0]);lig(b,n.inputs[1]);return n.outputs[0]
    def xyz(x,y,z):
        n=N.new('ShaderNodeCombineXYZ');[lig(v,s) for v,s in zip((x,y,z),n.inputs)];return n.outputs[0]
    oi=N.new('GeometryNodeObjectInfo');oi.transform_space='ORIGINAL';L.new(gi.outputs['Mesa'],oi.inputs['Object'])
    sp=N.new('ShaderNodeSeparateXYZ');L.new(oi.outputs['Location'],sp.inputs[0])
    mesa=sw(gi.outputs['Seguir a mesa'],gi.outputs['Posição à mão'],sp.outputs['Y'])
    q=M('SUBTRACT',at('circuito'),mesa,'onde está cada dente no circuito');r=M('ADD',at('afastamento'),RP)
    def roda(yc,t0,qi):
        t=M('ADD',M('DIVIDE',M('SUBTRACT',q,qi),RP),t0);return M('ADD',M('MULTIPLY',M('COSINE',t),r),yc),M('ADD',M('MULTIPLY',M('SINE',t),r),ZC)
    cimaZ=M('ADD',r,ZC);baixoZ=M('SUBTRACT',ZC,r);y1,z1=roda(YI,math.pi/2,0);y2,z2=roda(YM,-math.pi/2,A+B)
    tr=[(0,M('SUBTRACT',YI,q),cimaZ),(A,y1,z1),(A+B,M('ADD',M('SUBTRACT',q,A),YI),baixoZ),(2*A+B,y2,z2)]
    Y=M('SUBTRACT',2*A+B+YM,q);Z=cimaZ
    for lim,yy,zz in reversed(tr):c=lt(q,lim);Y=sw(c,Y,yy);Z=sw(c,Z,zz)
    po=N.new('GeometryNodeInputPosition');se=N.new('ShaderNodeSeparateXYZ');L.new(po.outputs[0],se.inputs[0])
    preso=M('ADD',se.outputs[0],M('SUBTRACT',mesa,Y0),'pontas presas à mesa');cor=at('corre','BOOLEAN')
    sp2=N.new('GeometryNodeSetPosition');L.new(gi.outputs['Geometry'],sp2.inputs['Geometry']);L.new(xyz(sw(cor,preso,Y),sw(cor,se.outputs[1],Z),se.outputs[2]),sp2.inputs['Position'])
    jo=N.new('GeometryNodeJoinGeometry');L.new(sp2.outputs[0],jo.inputs[0])
    ang=sw(gi.outputs['Rodar as polias'],0.,M('DIVIDE',M('SUBTRACT',Y0,mesa),RP))
    for ob,yc in((rolo,YI),(polia,YM)):
        o=N.new('GeometryNodeObjectInfo');o.transform_space='RELATIVE';o.inputs['Object'].default_value=ob;o.inputs['As Instance'].default_value=True;G=o.outputs['Geometry']
        for desl,ro in((( -yc,-ZC,0),False),((yc,ZC,0),True)):
            t=N.new('GeometryNodeTransform');L.new(G,t.inputs['Geometry']);t.inputs['Translation'].default_value=desl
            if ro:L.new(xyz(0,0,ang),t.inputs['Rotation'])
            G=t.outputs[0]
        L.new(G,jo.inputs[0])
    L.new(jo.outputs[0],go.inputs[0])
    for i,n in enumerate(N):n.location=(i%9*190,-(i//9)*200)
    gi.location.x=-300;go.location=(1900,0);return g
def entrada(m,nome,v):
    i=next(s.identifier for s in m.node_group.interface.items_tree if s.item_type=='SOCKET' and s.in_out=='INPUT' and s.name==nome);getattr(m.properties.inputs,i).value=v
def modulo(pasta):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(pasta,'correias.blend'));D=bpy.data;o=D.objects['Correia Y GT2 6 mm'];ro=D.objects['Rolo tensor Y - GT2 20T furo 3'];po=D.objects['Polia motor Y - GT2 20T furo 5'];CY=D.collections['CORREIA Y']
    marcar(o.data);g=grupo(ro,po);m=o.modifiers.new(NOME,'NODES');m.node_group=g;entrada(m,'Seguir a mesa',False)
    c=D.collections.new(COL);bpy.context.scene.collection.children.link(c);c.use_fake_user=True
    for x in(o,ro,po):CY.objects.unlink(x);c.objects.link(x)
    ro.hide_viewport=po.hide_viewport=ro.hide_render=po.hide_render=True      # aparecem pelo modificador da correia
    t=D.texts['Anexo'];s=t.as_string();a='Se um deles mudar de sítio, refazer com mover_correias.py (scripts da correia-y-paralela).';assert s.count(a)==1
    s=s.replace(a,'Na X, se o carro mudar de sítio, refazer com mover_correias.py (scripts da correia-y-paralela).')
    s=s.rstrip()+'\n\nCORREIA Y A ACOMPANHAR A MESA (30 de dezembro)\nO modificador "%s" volta a pôr cada dente no circuito conforme a posição Y da mesa: as duas pontas dobradas andam com a mesa, um lado encurta e o outro cresce, e o rolo e a polia rodam o mesmo que a correia. O comprimento da correia é sempre o mesmo.\nNa montagem, o objeto "%s" lê a posição de "EIXO Y - MESA (anda no Y)", por isso não leva fotogramas-chave.\nA correia, o rolo e a polia do Y estão na coleção "%s", que não é a que a montagem usa como instância; na "CORREIA Y" ficam o parafuso, o inserto e a versão antiga.\n'%(NOME,OBJ,COL)
    t.clear();t.write(s);t.use_fake_user=True
    bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_mainfile(compress=True)
def montagem(lib=None):
    D=bpy.data;inst=D.objects['CORREIA Y'];l=lib or inst.instance_collection.library
    with D.libraries.load(l.filepath,link=True) as(a,b):b.objects=['Correia Y GT2 6 mm'];b.node_groups=[NOME]
    lo=next(x for x in D.objects if x.name=='Correia Y GT2 6 mm' and x.library);g=next(x for x in D.node_groups if x.name==NOME and x.library)
    o=D.objects.new(OBJ,lo.data);inst.users_collection[0].objects.link(o);o.matrix_world=lo.matrix_world.copy()
    o.rotation_euler=lo.rotation_euler;o.location=lo.location
    m=o.modifiers.new(NOME,'NODES');m.node_group=g;entrada(m,'Seguir a mesa',True);entrada(m,'Mesa',D.objects['EIXO Y - MESA (anda no Y)'])
    t=D.texts['Anexo'];a=t.as_string();n='CORREIA DO Y: o objeto "'+OBJ+'" lê a posição de "EIXO Y - MESA (anda no Y)"; basta mover a mesa. O rolo e a polia rodam com ela.'
    if n not in a:t.clear();t.write(a.rstrip()+'\n\n'+n+'\nFUROS BOSSARD: cada furo de 2 mm onde o parafuso rosca no plástico leva um filete de 1 mm na entrada (modificador "Filetes Bossard").\n')
    t.use_fake_user=True;return o
if __name__=='__main__' and sys.argv[-1]=='modulo':modulo(sys.argv[-2])
