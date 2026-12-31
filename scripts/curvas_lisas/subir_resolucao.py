"""Sobe para 96 lados por volta os cilindros e para 24 divisões por quadrante os filetes que estavam abaixo de 64 por volta.
Só mexe nos nós da própria peça (não na biblioteca). Hexágonos e outros polígonos com menos de 12 lados ficam. Uso: python subir_resolucao.py <peca.blend>..."""
import bpy,sys,os
bpy.context.preferences.filepaths.save_version=0
for f in sys.argv[1:]:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f));n=0
    for g in bpy.data.node_groups:
        if g.library:continue
        for x in g.nodes:
            for t,s,mn,mx,v in(('GeometryNodeMeshCylinder','Vertices',12,64,96),('GeometryNodeMeshCone','Vertices',12,64,96),('GeometryNodeCurvePrimitiveCircle','Resolution',12,64,96),('GeometryNodeFilletCurve','Count',2,16,24)):
                if x.bl_idname==t:
                    q=x.inputs[s]
                    if not q.is_linked and mn<=q.default_value<mx:q.default_value=v;n+=1
    t=bpy.data.texts.get('Anexo')
    if n:
        if t:t.write('\nCurvas lisas (31 de dezembro, regra do Ricardo): furos e filetes com pelo menos 64 vértices por volta. Medidas iguais.\n')
        bpy.ops.wm.save_mainfile(compress=True)
    print('@',os.path.basename(f),n,'nós')
