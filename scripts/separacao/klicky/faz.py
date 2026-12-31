import bpy,sys,os,shutil
exec(open('/root/w/sp/comum.py').read())
from mathutils import Matrix
SRC=OUT
D=lambda:bpy.data
PEC=OUT+'pecas/'
# (grupo, ficheiro, nome, tipo, origem em zero?, objetos de partida, modificadores a tirar)
P={
'eixo_y':[
 ('eixo_y','suporte_polia_y','Suporte da polia Y','Chapa',1,['Suporte da polia Y direita'],[]),
 ('eixo_y','guia_y_8mm','Guia Y 8 mm','Comprar',1,['Guia Y esquerda - 8 mm'],[]),
 ('comuns','nema17_42bygh','NEMA 17 42BYGHW811 48 mm','Comprar',1,['NEMA 17 42BYGHW811 - Y'],[]),
 ('eixo_y','batente_y','Y_stoper','Chapa',1,['Y_stoper'],['Cópia do outro lado','Par da frente']),
 ('eixo_y','espacador_motor_y_antigo','Espaçador do motor Y (antigo)','Ignorar',0,['Espaçador do motor Y - antigo'],[]),
 ('eixo_y','espacador_motor_y','Espaçador do motor Y','Imprimir',0,['Espaçador do motor Y'],[]),
 ('eixo_y','suporte_rolo_y','Suporte impresso do rolo Y','Imprimir',0,['Suporte impresso do rolo Y'],[]),
 ('eixo_y','carro_y','Carro do Y','Chapa',0,['WHITE_curve_.002'],[]),
 ('eixo_y','suporte_lm8uu_y_chapa','Suporte LM8UU Y (chapa, antigo)','Ignorar',1,['Suporte LM8UU Y direita'],[]),
 ('comuns','lm8uu','LM8UU','Comprar',1,['LM8UU Y direita'],[]),
 ('eixo_y','tensor_correia_y','Tensor da correia Y','Imprimir',0,['Y-axis_belt_tensioner_v1_0'],[]),
 ('eixo_y','suporte_lm8uu_y_plastico','Suporte plástico LM8UU Y','Imprimir',1,['Suporte plástico LM8UU Y direita'],[]),
 ('eixo_y','filamento_175_tensor_y','Filamento 1,75 x 6,4 mm','Ferragem',1,['Tensor Y - Filamento 1,75 (ponte)'],[])],
'eixo_z':[
 ('eixo_z','guia_z_8mm','Guia Z 8 mm','Comprar',1,['Guia Z esquerda - 8 mm'],[]),
 ('eixo_z','varao_t8_z','Varão T8 x 300 mm','Comprar',1,['Varão T8 Z esquerdo'],[]),
 ('eixo_z','aperto_varao_z','P3Steel_Rod_Clamp','Imprimir',1,['P3Steel_Rod_Clamp'],['Cópia do outro lado']),
 ('eixo_z','acoplador_5x8','Acoplador 5x8 D19 L25','Comprar',1,['Acoplador 5x8 - Z esquerdo'],[])],
'correias':[
 ('correias','correia_y','Correia Y GT2 6 mm','Comprar',0,['Correia Y GT2 6 mm'],['Correia Y - acompanha a mesa']),
 ('correias','correia_x','Correia X GT2 6 mm','Comprar',0,['Correia X GT2 6 mm'],[]),
 ('correias','correia_y_pontas_direitas','Correia Y GT2 6 mm (pontas a direito, antiga)','Ignorar',0,['Correia Y GT2 6 mm (pontas a direito)'],[]),
 ('comuns','polia_gt2_20t','Polia GT2 20T furo 5','Comprar',1,['Polia motor X - GT2 20T furo 5'],[]),
 ('comuns','rolo_tensor_gt2_20t','Rolo tensor GT2 20T furo 3','Comprar',1,['Rolo tensor X - GT2 20T furo 3'],[])],
'fins_de_curso':[('comuns','placa_fim_de_curso_reprap','Placa de fim de curso RepRap','Comprar',1,['Fim de curso Y - placa'],[])],
'klicky_sonda':[
 ('klicky','sonda','Klicky - Sonda','Imprimir',0,['Klicky - Sonda','Klicky - Canal do fio + (sonda)','Klicky - Canal do fio - (sonda)'],[]),
 ('klicky','microinterruptor_ss5','Microinterruptor SS-5 sem alavanca','Comprar',0,['Switch','Switch - Pino','Switch - Terminais'],[]),
 ('comuns','iman_6x3','Íman 6x3','Comprar',1,['Klicky - Íman da sonda -','Klicky - Íman da sonda +'],[])],
'doca_klicky':[
 ('klicky','doca','Doca da sonda','Imprimir',0,['Doca da sonda'],[]),
 ('klicky','tubo_ptfe_4x2','Tubo de PTFE 4x2 x 9,1 mm','Comprar',1,['Doca - Guia de PTFE 4x2'],[])],
'fim_de_curso_z':[
 ('fim_de_curso_z','suporte_fim_de_curso_z','Suporte do fim de curso Z','Imprimir',0,['Suporte do fim de curso Z'],[]),
 ('fim_de_curso_z','aperto_fim_de_curso_z','Aperto do fim de curso Z','Imprimir',0,['Aperto do fim de curso Z'],[])]}
import json
def abre(f):
    bpy.ops.wm.open_mainfile(filepath=SRC+f+'.blend');bpy.context.preferences.filepaths.save_version=0
def mostra():
    def v(l):
        l.exclude=False;l.hide_viewport=False
        for x in l.children:v(x)
    v(bpy.context.view_layer.layer_collection)
    for c in bpy.data.collections:
        if not c.library:c.hide_viewport=False
def limpa():
    for k in('node_groups','meshes','materials','collections','curves'):
        for i in getattr(bpy.data,k):
            if not i.library and i.use_fake_user:i.use_fake_user=False
    for _ in range(3):bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    for l in list(bpy.data.libraries):
        if not l.users_id:bpy.data.libraries.remove(l)
def nota(t):
    for x in list(bpy.data.texts):bpy.data.texts.remove(x)
    a=bpy.data.texts.new('Anexo');a.use_fake_user=True;a.write(t)
def peca(src,e):
    g,slug,nome,tipo,zero,objs,mods=e;abre(src);s=bpy.context.scene;mostra()
    O=[bpy.data.objects[n] for n in objs]
    for o in O:o.hide_viewport=o.hide_render=False
    for m in mods:O[0].modifiers.remove(O[0].modifiers[m])
    bpy.context.view_layer.update();M0=O[0].matrix_world.copy()
    if slug=='iman_6x3':pares=[(f'Íman 6x3 (polo {p} à vista)',[o]) for o,p in zip(O,('N','S'))]
    else:pares=[(nome,O)]
    moldes=[o for o in O if o.type=='CURVE' and o!=O[0]]
    P=Matrix.Identity(4) if zero else M0.copy();v=malha(O[0]);cen=(v.min(0)+v.max(0))/2
    if zero and np.linalg.norm(cen)>60:P=Matrix.Translation([-round(float(x),3) for x in cen])
    for o in O:
        if zero:o.matrix_world=(P if slug=='iman_6x3' else P@M0.inverted()@o.matrix_world)
    for o in list(bpy.data.objects):
        if not o.library and o not in O:bpy.data.objects.remove(o)
    for x in list(bpy.data.collections):
        if not x.library:bpy.data.collections.remove(x)
    cs=[]
    for n,oo in pares:
        c=bpy.data.collections.new(n);c['peca_tipo']=tipo;s.collection.children.link(c);cs.append(c);assert c.name==n,(c.name,n)
        for o in oo:
            if o not in moldes:c.objects.link(o)
        if sum(o not in moldes for o in oo)==1:
            oo[0].name=n
            if not oo[0].data.library and slug!='iman_6x3':oo[0].data.name=n
    if moldes:
        c=bpy.data.collections.new('Moldes');s.collection.children.link(c);c.hide_viewport=c.hide_render=True
        for o in moldes:c.objects.link(o)
    limpa()
    nota(f'{nome}\nPeça singular, tipo "{tipo}". '+('Está na origem do ficheiro; a posição é dada em cada montagem que a usa.' if zero else 'Está nas coordenadas da máquina.')+f'\nAs notas do desenho estão no Anexo da montagem {src}.blend.\n')
    os.makedirs(PEC+g,exist_ok=True);f=PEC+g+'/'+slug+'.blend';bpy.context.view_layer.update()
    os.makedirs('ref',exist_ok=True)
    np.savez('ref/'+slug,v=malha(O[0]),P=np.array(O[0].matrix_world),cols=[c.name for c in cs],g=g,zero=zero)
    bpy.ops.wm.save_as_mainfile(filepath=f,compress=True,relative_remap=True)
    print('Q',g+'/'+slug,[(c.name,[o.name for o in c.objects]) for c in bpy.data.collections if not c.library],'libs',[l.filepath for l in bpy.data.libraries],P.to_translation()[:],len(v),os.path.getsize(f)//1024,'KB')
if __name__=='__main__':
    for src in(sys.argv[1:] or P):
        for e in P[src]:peca(src,e)
