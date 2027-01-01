exec(open('/tmp/w/m4a.py').read().split('# ---- biblioteca')[0])
import pickle
bpy.ops.wm.open_mainfile(filepath=B+'pecas/eixo_y/suporte_rolo_y.blend');D=bpy.data;o=D.objects['Suporte impresso do rolo Y'];ver(o,'antes')
V,T,AT,D1,D2=pickle.load(open('/tmp/w/sy4/a1.pkl','rb'));me=D.meshes.new('n');me.from_pydata(np.array(V).tolist(),[],T)
me.attributes.new('parte','INT','POINT').data.foreach_set('value',np.array(AT,np.int32))
for n,d in(('d_fora',D1),('d_abertura',D2)):me.attributes.new(n,'FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(d,np.float32).ravel())
for m in o.data.materials:me.materials.append(m)
old=o.data;o.data=me;nm=old.name;D.meshes.remove(old);me.name=nm
m=o.modifiers[0];g=m.node_group
for s in g.interface.items_tree:
    if s.name=='Furo do inserto Voron M3x5x4 (mm)':s.name='Furo do inserto M4x4 (mm)'
for n,v in(('Furo do inserto M4x4 (mm)',5.6),('Passagem do parafuso do eixo (mm)',4.4),('Caixa da cabeça (mm)',7.6)):
    sk(m,n,v);next(s for s in g.interface.items_tree if s.name==n).default_value=v
for n in g.nodes:
    if n.bl_idname=='GeometryNodeTransform' and abs(n.inputs['Translation'].default_value[2]-28.38)<.01:
        t=n.inputs['Translation'].default_value;t[2]=27.852
        if abs(t[0]+11.9)<.01:t[0]=-11.
ver(o,'depois')
D.texts[0].write('\nROLO DE 18 mm COM FURO DE 4 (2027-01-01, medidas do Ricardo): eixo M4x16 cilíndrico e inserto CNC Kitchen M4x4. Ponta com 10,6 de raio para tapar o rolo, caixa 1,6 mm mais funda e eixo a Z 27,852, 0,53 mais baixo, para o ramo preso à mesa ficar a direito.\n');bpy.ops.wm.save_mainfile(compress=True)
# ferragens do esticador e filamentos
bpy.ops.wm.open_mainfile(filepath=B+'eixo_x_extrusor.blend');D=bpy.data
with D.libraries.load('//biblioteca.blend',link=True,relative=True) as(a,b):b.objects=['Parafuso M4x16 embeber DIN 7991','Inserto M4x4']
for n,novo,peca in(('Esticador X - Parafuso M3x16 embeber','Esticador X - Parafuso M4x16 embeber',b.objects[0]),('Esticador X - Inserto M3x4 Voron','Esticador X - Inserto M4x4',b.objects[1])):
    w=D.objects[n];q=w.matrix_world@w.data.vertices[0].co;q.z=218.791;w.data.vertices[0].co=w.matrix_world.inverted()@q;w.name=w.data.name=novo;sk(w.modifiers[0],'Peça da biblioteca',peca);print(w.name,q)
for s in('esquerda','direita'):f=D.objects['Filamento 1,75 x 6,4 mm | correia X, '+s];f.location.z+=225.685-226.586;print(f.location)
t=next(t for t in D.texts if t.name.startswith('Anexo'));s=t.as_string();a='O eixo do rolo do esticador subiu 1,43 mm, para a altura do motor.';assert a in s;s=s.replace(a,'O rolo do esticador é o de Ricardo, liso, de 18 mm com furo de 4: eixo M4x16 de embeber e inserto M4x4, à altura da Bear. A prisão do carro acerta por ele.');t.clear();t.write(s)
bpy.ops.wm.save_mainfile(compress=True)
