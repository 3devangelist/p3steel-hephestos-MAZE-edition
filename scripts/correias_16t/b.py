exec(open('/tmp/w/m4a.py').read().split('# ---- biblioteca')[0].replace('/z1/','/s1/'))
import pickle
bpy.ops.wm.open_mainfile(filepath=B+'pecas/comuns/polia_gt2_20t.blend');D=bpy.data;o=D.objects[0]
if sys.argv[-1]=='k':
    V=np.array([v.co[:] for v in o.data.vertices]);print('furos',[v for v in V if 7.9<v[2]<8.1]);q=V[abs(V[:,2]+3.65)<1e-3][:,:2];q=q[np.hypot(*q.T)<7];pickle.dump(q,open('/tmp/w/t16/k.pkl','wb'));sys.exit()
N='Polia GT2 16T furo 5';c=next(c for c in D.collections if c.library is None and o.name in c.objects);o.name=c.name=N;V,F=pickle.load(open('/tmp/w/t16/p.pkl','rb'));me=D.meshes.new(N);me.from_pydata(V,[],F)
me.materials.append(o.data.materials[0]);b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-4);bmesh.ops.dissolve_limit(b,angle_limit=.002,verts=b.verts,edges=b.edges);bmesh.ops.recalc_face_normals(b,faces=b.faces)
for e in b.edges:e.smooth=e.calc_face_angle()<.4
for f in b.faces:f.smooth=True
b.to_mesh(me);u=o.data;o.data=me;D.meshes.remove(u);ver(o,'polia')
t=D.texts[0];t.name='Anexo '+N;t.clear();t.write(N+'\nPeça singular, tipo "Comprar": polia do motor da máquina com as peças da Anet (16 dentes, 100 passos/mm). Está na origem do ficheiro; a posição é dada em cada montagem que a usa.\nDiâmetro primitivo 10,19 mm. Sulco igual ao da polia de 20 dentes. Abas e cubo de 13 mm e comprimento de 16 mm são valores habituais de catálogo, ASSUMIDOS: falta medir a peça do Ricardo.\n')
bpy.ops.wm.save_as_mainfile(filepath=B+'pecas/comuns/polia_gt2_16t.blend',compress=True,relative_remap=False)
