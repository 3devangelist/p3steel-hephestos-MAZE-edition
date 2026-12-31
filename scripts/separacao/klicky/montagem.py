import bpy,sys
sys.argv=['x'];exec(open('/root/w/sp/cmp.py').read().split("if __name__")[0])
W='/root/w/sp/blender/'
import shutil;shutil.copy2('/root/w/repo/blender/P3Steel_montagem.blend',W+'P3Steel_montagem.blend')
bpy.ops.wm.open_mainfile(filepath=W+'P3Steel_montagem.blend');bpy.context.preferences.filepaths.save_version=0
# ---- linhas para religar a correia do Y ----
o=bpy.data.objects['CORREIA Y (acompanha a mesa)']
with bpy.data.libraries.load(bpy.path.abspath('//pecas/correias/correia_y.blend'),link=True,relative=True) as (a,b):
    b.meshes=['Correia Y GT2 6 mm']
o.data=b.meshes[0]
# --------------------------------------------
m=o.modifiers[0];print('Q',o.data.name,o.data.library.filepath,m.node_group.name,m.node_group.library.filepath)
bpy.ops.wm.save_as_mainfile(filepath=W+'P3Steel_montagem.blend',compress=True,relative_remap=False)
QS=[1,441,700]
A,_,_=lista('/root/w/repo/blender/P3Steel_montagem.blend',QS);B,ru,fa=lista(W+'P3Steel_montagem.blend',QS)
for k in QS:
    s,t=compara(A[k],B[k]);print('Q quadro',k,len(A[k]),len(B[k]),'por casar',len(s),len(t))
    if k==1 or len(s)+len(t)<60:
        for y,l in(('-',s),('+',t)):
            for x in l:print('Q   ',y,x[0],x[1],x[2].round(2),x[3].round(2),round(x[4],1),x[5])
# as peças mexem mesmo entre quadros?
print('Q diferentes 1->441',[len(x) for x in compara(B[1],B[441])],'1->700',[len(x) for x in compara(B[1],B[700])],'antes',[len(x) for x in compara(A[1],A[441])],[len(x) for x in compara(A[1],A[700])])
print('Q absolutos',ru,'em falta',fa)
