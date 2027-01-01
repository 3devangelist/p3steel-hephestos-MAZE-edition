import bpy,numpy as np,manifold3d as mf,sys,pickle
R={}
for k,f,n in(('sonda','pecas/klicky/sonda_berco.blend','Klicky - Sonda em berço'),('doca','pecas/klicky/doca_bloco.blend','Doca da sonda em bloco'),('corpo','pecas/extrusor/dissed_corpo.blend','DissEd - Corpo do extrusor')):
    bpy.ops.wm.open_mainfile(filepath='/root/w/k17/blender/'+f);o=bpy.data.objects[n];dg=bpy.context.evaluated_depsgraph_get();m=o.evaluated_get(dg).to_mesh();m.calc_loop_triangles();M=np.array(o.matrix_world)
    v=np.array([x.co for x in m.vertices])@M[:3,:3].T+M[:3,3];t=np.array([x.vertices for x in m.loop_triangles])
    q=mf.Mesh(v.astype(np.float32),t.astype(np.uint32));q.merge()
    try:Q=mf.Manifold(q);print('Q',k,len(v),round(Q.volume(),1),len(Q.decompose()),v.min(0).round(2),v.max(0).round(2),[(x.name,x.show_viewport) for x in o.modifiers],[s.material and s.material.name for s in o.material_slots])
    except Exception as e:print('Q',k,len(v),'NAO MANIFOLD',e,v.min(0).round(2),v.max(0).round(2))
    R[k]=(v,t)
pickle.dump(R,open('pecas.pkl','wb'))
