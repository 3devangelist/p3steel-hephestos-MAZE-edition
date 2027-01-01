"""Estudo 8 da Klicky -> ficheiros de origem. Correr com bpy, a partir da pasta deste script, com blender/ ao lado."""
import bpy,os,struct,math,numpy as np
from mathutils import Matrix,Vector
B=os.path.abspath('blender')+'/';HX,HZ=138.1-111.5+2.67,-84+173.02      # local -> coordenadas da cabeca
CABECA=Vector((HX,-39.5,HZ));MAQ=Vector((138.1,-39.5,0));IZ=102.5
def stl(f):
    d=open(f,'rb').read();n=struct.unpack('<I',d[80:84])[0];a=np.frombuffer(d[84:],dtype=[('n','<3f4'),('v','<9f4'),('a','<u2')],count=n)['v'].reshape(-1,3).astype(float)
    k,i=np.unique(a.round(4),axis=0,return_inverse=True);i=i.reshape(-1,3);return k,i[(i[:,0]!=i[:,1])&(i[:,1]!=i[:,2])&(i[:,0]!=i[:,2])]
def malha(nome,f,desl):
    import bmesh
    v,t=stl(f);me=bpy.data.meshes.new(nome);me.from_pydata((v+np.array(desl)).tolist(),[],t.tolist());b=bmesh.new();b.from_mesh(me)
    bmesh.ops.dissolve_limit(b,angle_limit=math.radians(.05),verts=b.verts,edges=b.edges)
    bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4])
    assert all(e.is_manifold for e in b.edges),nome
    b.to_mesh(me);b.free();return me
class G:
    """grupo de nos em linhas curtas"""
    def __init__(s,nome):
        s.g=bpy.data.node_groups.new(nome,'GeometryNodeTree');s.g.is_modifier=True
        s.g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');s.g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        s.i=s.g.nodes.new('NodeGroupInput');s.o=s.g.nodes.new('NodeGroupOutput');s.x=0
    def ent(s,nome,tipo,v=None,desc='',mn=None):
        k=s.g.interface.new_socket(nome,in_out='INPUT',socket_type='NodeSocket'+tipo)
        if v is not None:k.default_value=v
        if desc:k.description=desc
        if mn is not None:k.min_value=mn
        return s.i.outputs[nome]
    def n(s,t,rot='',**e):
        q=s.g.nodes.new(t);q.label=rot;s.x+=170;q.location=(s.x,-(s.x//170%4)*190)
        for k,v in e.items():
            if k.startswith('p_'):setattr(q,k[2:],v);continue
        for k,v in e.items():
            if k.startswith('p_'):continue
            k=int(k[1:]) if k[0]=='_' else k.replace('__',' ')
            for w in(v if isinstance(v,list) else [v]):
                if isinstance(w,bpy.types.NodeSocket):s.g.links.new(w,q.inputs[k])
                else:q.inputs[k].default_value=w
        return q
    def m(s,op,a,b,rot=''):return s.n('ShaderNodeMath',rot,p_operation=op,_0=a,_1=b).outputs[0]
    def v(s,x,y,z):return s.n('ShaderNodeCombineXYZ',_0=x,_1=y,_2=z).outputs[0]
    def cil(s,r,h,pos,rot,rotulo):
        c=s.n('GeometryNodeMeshCylinder',rotulo,Vertices=64,Radius=r,Depth=h).outputs['Mesh']
        return s.n('GeometryNodeTransform',Geometry=c,Translation=pos,Rotation=rot).outputs[0]
    def cub(s,tam,pos,rotulo):
        c=s.n('GeometryNodeMeshCube',rotulo,Size=tam).outputs['Mesh'];return s.n('GeometryNodeTransform',Geometry=c,Translation=pos).outputs[0]
    def bol(s,op,a,bs,rotulo=''):
        q=s.n('GeometryNodeMeshBoolean',rotulo,p_operation=op);q.solver='EXACT'
        if op=='DIFFERENCE':s.g.links.new(a,q.inputs['Mesh 1'])
        else:bs=[a]+bs
        for b in bs:s.g.links.new(b,q.inputs['Mesh 2'])
        return q.outputs['Mesh']
    def fim(s,geo):s.g.links.new(geo,s.o.inputs[0]);s.o.location=(s.x+200,0);return s.g
def medidas(g):
    d=g.ent('Diâmetro do íman','Float',5.9,'Medido por Ricardo',1.);p=g.ent('Furo do íman, profundidade','Float',2.9,'Menos 0,1 mm do que o íman de 3: ficam de fora e tocam-se',.5)
    f=g.ent('Folga no raio','Float',.08,'Folga à volta do íman',0.);return d,p,f
def sinal(g):
    return g.ent('Fio, diâmetro do cobre','Float',.43,'Fio unifilar, sem isolamento',.1),g.ent('Fio, aperto','Float',.1,'Quanto o íman esmaga o fio contra a parede',0.),g.ent('Distância entre ímanes','Float',9.2,'De centro a centro',7.)
def furos(g,org,lado,d,p,f,fio,ap,dist,esp=0.):
    """dois furos de iman com o rasgo do fio de lado (em baixo). lado=+1: o furo entra para a direita (sonda); -1 para a esquerda (cabeca)"""
    ri=g.m('ADD',g.m('MULTIPLY',d,.5),f);rf=g.m('SUBTRACT',g.m('ADD',ri,fio),g.m('ADD',ap,g.m('MULTIPLY',f,2.)),'Fundo do rasgo');w=g.m('ADD',fio,.15);o=[]
    X0=org[0]+esp
    for s_,nome in((-1,'+'),(1,'-')):
        y=g.m('ADD',g.m('MULTIPLY',dist,.5*s_),org[1]);h=g.m('ADD',p,1.)
        o.append(g.cil(ri,h,g.v(g.m('ADD',g.m('MULTIPLY',g.m('SUBTRACT',p,1.),.5*lado),X0),y,org[2]+IZ),(0,math.pi/2,0),'Íman '+nome))
        if lado>0:
            o.append(g.cub(g.v(3.5,w,rf),g.v(X0+2.15,y,g.m('SUBTRACT',org[2]+IZ,g.m('MULTIPLY',rf,.5))),'Rasgo do fio '+nome))
            o.append(g.cub((.9,.9,3.2),g.v(X0+3.45,y,org[2]+98.4),'Descida do fio ao switch '+nome))
        else:
            c=g.m('SUBTRACT',p,.3)
            o.append(g.cub(g.v(c,w,rf),g.v(g.m('SUBTRACT',X0-.4,g.m('MULTIPLY',c,.5)),y,g.m('SUBTRACT',org[2]+IZ,g.m('MULTIPLY',rf,.5))),'Rasgo do fio '+nome))
            o.append(g.cil(.7,7.2,g.v(X0-5.2,y,org[2]+97.3),(0,math.pi/4,0),'Canal do fio '+nome))
    return o
def por(o,g):m=o.modifiers.new(g.name,'NODES');m.node_group=g;return m
def mat(f,n):
    with bpy.data.libraries.load(f,link=False) as(a,b):b.materials=[n]
    return b.materials[0]
def grava(f):
    for s in bpy.data.screens:
        for a in s.areas:
            for q in a.spaces:
                if q.type=='VIEW_3D':q.clip_start=100;q.clip_end=1e6
    bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=B+f,compress=True,relative_remap=True);bpy.ops.file.make_paths_relative();bpy.ops.wm.save_mainfile(compress=True)
def nova_peca(nome,f_stl,desl,modelo,material,faz_grupo,ficheiro,anexo):
    bpy.ops.wm.open_mainfile(filepath=B+modelo)
    M=bpy.data.materials[material]
    for c in list(bpy.data.collections):
        for o in list(c.objects):bpy.data.objects.remove(o)
        bpy.data.collections.remove(c)
    for q in list(bpy.data.node_groups):bpy.data.node_groups.remove(q)
    c=bpy.data.collections.new(nome);bpy.context.scene.collection.children.link(c);c['peca_tipo']='Imprimir';c.asset_mark() if False else None
    me=malha(nome,f_stl,desl);me.materials.append(M)
    for p in me.polygons:p.use_smooth=False
    o=bpy.data.objects.new(nome,me);c.objects.link(o);por(o,faz_grupo())
    t=bpy.data.texts.get('Anexo') or bpy.data.texts.new('Anexo');t.clear();t.write(anexo)
    bpy.ops.outliner.orphans_purge(do_recursive=True);grava(ficheiro)
def g_sonda():
    g=G('Sonda em berço - ímanes e fio');d,p,f=medidas(g);fio,ap,dist=sinal(g);k=furos(g,CABECA,1,d,p,f,fio,ap,dist,.2)
    r=g.m('ADD',g.m('MULTIPLY',d,.5),f);h=g.m('ADD',p,.3);k.append(g.cil(r,g.m('ADD',h,1.),g.v(g.m('SUBTRACT',CABECA[0]+10.3+.5,g.m('MULTIPLY',h,.5)),CABECA[1],CABECA[2]+IZ),(0,math.pi/2,0),'Íman para a doca'))
    return g.fim(g.bol('DIFFERENCE',g.i.outputs[0],k))
def g_doca():
    g=G('Doca em bloco - íman');d,p,f=medidas(g);r=g.m('ADD',g.m('MULTIPLY',d,.5),f);h=g.m('ADD',p,.2)
    return g.fim(g.bol('DIFFERENCE',g.i.outputs[0],[g.cil(r,g.m('ADD',h,1.),g.v(g.m('ADD',MAQ[0]+10.7-.5,g.m('MULTIPLY',h,.5)),MAQ[1],IZ),(0,math.pi/2,0),'Íman da doca')]))
FONTE='Forma feita em CAD (scripts/separacao/klicky_berco/pecas9.py, STEP na mesma pasta); os furos dos ímanes e os rasgos do fio são entradas do modificador.\nDesenho próprio, com a ideia do Klicky Probe, de jlas1 (GPL 3.0): https://github.com/jlas1/Klicky-Probe\nNada testado em peça impressa.\n'
if __name__=='__main__':
    nova_peca('Klicky - Sonda em berço','sonda_base.stl',CABECA,'pecas/klicky/sonda.blend','PEÇA IMPRESSA - Klicky',g_sonda,'pecas/klicky/sonda_berco.blend','Klicky - Sonda em berço (2027-01-01)\nAbraça a peça da cabeça do extrusor: fundo e dois braços, 0,25 mm de folga, aberta em cima. Coordenadas da cabeça (EXTRUSOR).\nÍmanes de 5,9 x 3: os da frente ficam 0,1 mm de fora. O cobre (0,43 mm) entra no rasgo, ao lado do íman, antes do íman. Não soldar nos ímanes.\nSwitch preso com dois M2x10 pelas costas.\n'+FONTE)
    nova_peca('Doca da sonda em bloco','doca_base.stl',MAQ,'pecas/klicky/doca.blend','PEÇA IMPRESSA - Doca',g_doca,'pecas/klicky/doca_bloco.blend','Doca da sonda em bloco (2027-01-01)\nPeça única, maciça, na chapa do motor Z direito. Aperta só com o M3x10 de trás; o M3x8 da frente fica com a anilha dele e a cabeça entra por baixo do bloco, a servir de guia.\n'+FONTE)
    # corpo do extrusor
    bpy.ops.wm.open_mainfile(filepath=B+'pecas/extrusor/dissed_corpo.blend')
    o=bpy.data.objects['DissEd - Corpo do extrusor'];mo=bpy.data.collections['Moldes']
    b=bpy.data.objects.new('Encaixe do berço - base',malha('Encaixe do berço - base','cab_base.stl',CABECA));mo.objects.link(b);b.hide_render=True
    g=G('Encaixe do berço');d,p,f=medidas(g);fio,ap,dist=sinal(g);ob=g.ent('Base do encaixe','Object')
    oi=g.n('GeometryNodeObjectInfo','Base do encaixe',p_transform_space='RELATIVE',_0=ob)
    u=g.bol('UNION',g.i.outputs[0],[oi.outputs['Geometry']],'Une ao corpo');k=furos(g,CABECA,-1,d,p,f,fio,ap,dist);J=g.bol('UNION',k[0],k[1:],'Furos')
    loc,rot,_=o.matrix_world.inverted().decompose();T=g.n('GeometryNodeTransform','Eixos da máquina para a peça',Geometry=J,Translation=tuple(loc),Rotation=tuple(rot.to_euler()))
    g.fim(g.bol('DIFFERENCE',u,[T.outputs[0]],'Ímanes e fio'));m=por(o,g.g)
    i=[x for x in g.g.interface.items_tree if x.name=='Base do encaixe'][0].identifier
    try:getattr(m.properties.inputs,i).value=b
    except AttributeError:m[i]=b
    a=o.modifiers['Encaixe do Klicky'];a.show_viewport=a.show_render=False
    o.modifiers.move(len(o.modifiers)-1,list(o.modifiers).index(a)+1)
    t=bpy.data.texts['Anexo'];t.write('\nEncaixe do berço (2027-01-01): peça do lado direito, em que a sonda em berço agarra por dois ímanes. Medidas do íman e do fio no modificador. O encaixe anterior (modificador "Encaixe do Klicky") está desligado, não apagado.\n');grava('pecas/extrusor/dissed_corpo.blend')
