# Acrescenta à montagem aberta a correia do X que acompanha o carro (correr com P3Steel_montagem.blend aberta e as bibliotecas já substituídas). Não grava.
import bpy
NOME='Correia X - acompanha o carro';OBJ='CORREIA X (acompanha o carro)';D=bpy.data
if OBJ not in D.objects:
    inst=D.objects['CORREIA X'];ex=D.objects['EIXO X'];l=inst.instance_collection.library
    with D.libraries.load(l.filepath,link=True,relative=l.filepath.startswith('//')) as(a,b):b.objects=['Correia X GT2 6 mm'];b.node_groups=[NOME]
    lo=b.objects[0];g=b.node_groups[0]
    o=D.objects.new(OBJ,lo.data);inst.users_collection[0].objects.link(o);o.parent=ex          # sobe com o eixo X
    o.location=lo.location;o.rotation_euler=lo.rotation_euler
    m=o.modifiers.new(NOME,'NODES');m.node_group=g
    for i in g.interface.items_tree:
        if i.item_type=='SOCKET' and i.in_out=='INPUT' and i.name in('Seguir o carro','Carro'):getattr(m.properties.inputs,i.identifier).value=True if i.name=='Seguir o carro' else D.objects['EXTRUSOR']
    t=D.texts['Anexo'];s=t.as_string().rstrip();t.clear();t.write(s+'\n\nCORREIA DO X: o objeto "'+OBJ+'" lê a posição de "EXTRUSOR" e é filho de "EIXO X"; basta mover o extrusor ou o eixo. A polia e o rolo rodam com ela.\n');t.use_fake_user=True
