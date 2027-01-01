import bpy,math
exec(open('faz.py').read().split("if __name__=='__main__'")[0])
def liga(f,nome,tipo='collections'):
    with bpy.data.libraries.load(B+f,link=True,relative=False) as(a,b):setattr(b,tipo,[nome])
    return getattr(b,tipo)[0]
def inst(c,nome,col,M=Matrix.Identity(4)):
    o=bpy.data.objects.new(nome,None);o.instance_type='COLLECTION';o.instance_collection=col;o.empty_display_size=10;o.matrix_world=M;c.objects.link(o);return o
RY=lambda p,s:Matrix.Translation(p)@Matrix.Rotation(s*math.pi/2,4,'Y')
def distribui(c,nome,modelo,peca,pts,rot):
    """copia um objeto de pontos ja existente e troca pontos e peca"""
    o=bpy.data.objects[modelo].copy();o.name=nome;me=bpy.data.meshes.new(nome);me.from_pydata([tuple(p) for p in pts],[],[]);a=me.attributes.new('rot','FLOAT_VECTOR','POINT')
    for i in range(len(pts)):a.data[i].vector=rot
    o.data=me;c.objects.link(o);m=o.modifiers[0];i=[x for x in m.node_group.interface.items_tree if x.name=='Peça da biblioteca'][0].identifier
    q=bpy.data.objects.get(peca) or liga('biblioteca.blend',peca,'objects')
    try:getattr(m.properties.inputs,i).value=q
    except AttributeError:m[i]=q
    return o
def guarda(c,nome,objs,pai):
    g=bpy.data.collections.new(nome);pai.children.link(g)
    for o in objs:
        for k in list(o.users_collection):k.objects.unlink(o)
        g.objects.link(o)
    g.hide_viewport=g.hide_render=True;return g
IM=('pecas/comuns/iman_6x3.blend','Íman 6x3 (polo N à vista)','Íman 6x3 (polo S à vista)')
Z=Vector((0,0,IZ))
# ---- iman: diametro medido por Ricardo
bpy.ops.wm.open_mainfile(filepath=B+IM[0])
for me in bpy.data.meshes:
    for v in me.vertices:v.co.x*=5.9/6;v.co.y*=5.9/6
t=bpy.data.texts.get('Anexo') or bpy.data.texts.new('Anexo');t.write('\nDiâmetro 5,9 mm, medido por Ricardo (2027-01-01); nome de catálogo 6x3. Espessura 3 mm por confirmar.\n');grava(IM[0])
# ---- sonda
bpy.ops.wm.open_mainfile(filepath=B+'klicky_sonda.blend');c=bpy.data.collections['KLICKY - Sonda'];velhos=list(c.objects)
sw=bpy.data.objects['Microinterruptor SS-5 sem alavanca'].instance_collection
inst(c,'Klicky - Sonda em berço',liga('pecas/klicky/sonda_berco.blend','Klicky - Sonda em berço'))
n,s=(next(x for x in bpy.data.collections if x.library and x.name.startswith('Íman 6x3 (polo '+k)) for k in'NS')
inst(c,'Microinterruptor SS-5 sem alavanca | berço',sw,Matrix.Translation(CABECA+Vector((1.6+.0,-9.95,80.6))-Vector((15.5,-50.05,163.0))))
inst(c,'Íman 6x3 | berço, sonda +',s,RY(CABECA+Z+Vector((3.1,-4.6,0)),-1));inst(c,'Íman 6x3 | berço, sonda -',n,RY(CABECA+Z+Vector((3.1,4.6,0)),-1))
inst(c,'Íman 6x3 | berço, para a doca',s,RY(CABECA+Z+Vector((7.3,0,0)),1))
distribui(c,'Sonda em berço - Parafuso M2x10','Sonda - Parafuso M2x10','Parafuso M2x10',[CABECA+Vector((8.0,y,88.3)) for y in(-4.8,4.7)],(0,math.pi/2,0))
guarda(c,'Sonda anterior (guardada)',velhos,c)
bpy.data.texts['Anexo'].write('\n\nSONDA EM BERÇO (2027-01-01): a que se vê agora. Abraça a cabeça, ímanes na vertical, 31 mm à direita e 4 mm atrás do bico, atua 4,6 mm abaixo dele. Apanha-se a encostar à direita (bico X 111,5 e 12,7 mm acima do vidro do modelo) e larga-se a subir o Z. Liga C e NC, como antes. Encaixar com a mesa em qualquer sítio. A sonda anterior está na coleção escondida "Sonda anterior (guardada)".\n')
grava('klicky_sonda.blend')
# ---- doca
bpy.ops.wm.open_mainfile(filepath=B+'doca_klicky.blend');c=bpy.data.collections['DOCA DA SONDA'];velhos=list(c.objects)
n=next(x for x in bpy.data.collections if x.library and x.name.startswith('Íman 6x3 (polo N'))
inst(c,'Doca da sonda em bloco',liga('pecas/klicky/doca_bloco.blend','Doca da sonda em bloco'))
inst(c,'Íman 6x3 | doca em bloco',n,RY(MAQ+Z+Vector((13.6,0,0)),-1))
for nome,p,pt in(('M3x10','Parafuso M3x10',(149.85,-15.35,54.3)),('M3x8 do motor','Parafuso M3x8',(149.85,-46.25,51.8)),('Anilha M3 do motor','Anilha M3',(149.85,-46.25,51.3))):
    distribui(c,'Doca em bloco - '+(nome if nome[0]=='A' else 'Parafuso '+nome),'Doca - Parafuso M3x10',p,[pt],(0,0,0))
guarda(c,'Doca anterior (guardada)',velhos,c)
bpy.data.texts['Anexo'].write('\n\nDOCA EM BLOCO (2027-01-01): a que se vê agora. Peça única, maciça, com os topos redondos. Aperta com o M3x10 de trás; o parafuso da frente do motor volta a ser o M3x8 com anilha e fica tapado pelo bloco, a servir de guia. A sonda guardada fica 8 mm acima do vidro do modelo e pelo menos 2 mm acima do vidro mais alto (+6). A doca anterior está na coleção escondida "Doca anterior (guardada)".\n')
grava('doca_klicky.blend')
# ---- cabeca: imanes
bpy.ops.wm.open_mainfile(filepath=B+'eixo_x_extrusor.blend');a=bpy.data.objects['Íman 6x3 | extrusor +'];b=bpy.data.objects['Íman 6x3 | extrusor -'];c=a.users_collection[0]
for o,nome,y in((a,'Íman 6x3 | berço, extrusor +',-4.6),(b,'Íman 6x3 | berço, extrusor -',4.6)):
    inst(c,nome,o.instance_collection,RY(CABECA+Z+Vector((-2.9,y,0)),1));o.hide_viewport=o.hide_render=True;o.name=o.name+' (anterior)'
bpy.data.texts['Anexo'].write('\n\nEncaixe da sonda em berço (2027-01-01): os dois ímanes do lado direito são os de agora; os anteriores estão escondidos. O resto do caminho dos fios na cabeça está por desenhar.\n')
grava('eixo_x_extrusor.blend')
