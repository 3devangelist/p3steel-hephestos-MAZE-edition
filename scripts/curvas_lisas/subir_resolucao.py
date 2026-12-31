"""Sobe para 96 lados por volta os cilindros e para 24 divisões por quadrante os filetes que estavam abaixo de 64 por volta.
Só mexe nos nós da própria peça (não na biblioteca). Hexágonos e outros polígonos com menos de 12 lados ficam. Uso: python subir_resolucao.py <peca.blend>..."""
import bpy,sys,os,bmesh
def medir():
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();r={}
    for o in bpy.data.objects:
        if o.type=='MESH' and not o.library and any(m.type=='NODES' for m in o.modifiers):
            b=bmesh.new();b.from_mesh(o.evaluated_get(dg).data);r[o.name]=(b.calc_volume(),sum(not e.is_manifold for e in b.edges));b.free()
    return r
bpy.context.preferences.filepaths.save_version=0
for f in sys.argv[1:]:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f));n=0;antes=medir()
    for g in bpy.data.node_groups:
        if g.library:continue
        for x in g.nodes:
            for t,s,mn,mx,v in(('GeometryNodeMeshCylinder','Vertices',12,64,96),('GeometryNodeMeshCone','Vertices',12,64,96),('GeometryNodeCurvePrimitiveCircle','Resolution',12,64,96),('GeometryNodeFilletCurve','Count',2,16,24)):
                if x.bl_idname==t:
                    q=x.inputs[s]
                    if not q.is_linked and mn<=q.default_value<mx:q.default_value=v;n+=1
    t=bpy.data.texts.get('Anexo')
    dep=medir();mau=[k for k in antes if abs(dep[k][0]-antes[k][0])>.005*abs(antes[k][0])+.5 or dep[k][1]>antes[k][1]]
    if mau:print('@',os.path.basename(f),'NÃO GRAVADO, a malha estraga-se:',[(k,antes[k],dep[k]) for k in mau]);continue
    if n:
        if t:t.write('\nCurvas lisas (31 de dezembro, regra do Ricardo): furos e filetes com pelo menos 64 vértices por volta. Medidas iguais.\n')
        bpy.ops.wm.save_mainfile(compress=True)
    print('@',os.path.basename(f),n,'nós')
