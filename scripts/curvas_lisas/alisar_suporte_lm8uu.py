"""Suporte plástico LM8UU Y com curvas lisas (Ricardo: pelo menos 64 vértices por volta).
O berço (raio 7,5) e o corpo (raio 10,5) vinham da malha original com 24 lados por volta; passam a 192.
Filetes dos cantos: 128 por volta. Furos: 96. Raios, posições e malha original não mudam.
Uso: python alisar_suporte_lm8uu.py <suporte_lm8uu_y_plastico.blend> [saida.blend]"""
import bpy, sys, math, os
a=[x for x in sys.argv if x.endswith('.blend')]
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0]))
g=bpy.data.node_groups['Suporte LM8UU - insertos']; N=g.nodes
assert not any(n.label=='Alisar arcos' for n in N), 'já aplicado'
def no(t,**k):
    x=N.new(t)
    for c,v in k.items(): setattr(x,c,v)
    return x
L=g.links.new
def M(op,x,y=None):
    m=no('ShaderNodeMath',operation=op)
    for s,v in zip(m.inputs,(x,y)):
        if v is None: continue
        if isinstance(v,(int,float)): s.default_value=v
        else: L(v,s)
    return m.outputs[0]
def xyz(v): s=no('ShaderNodeSeparateXYZ'); L(v,s.inputs[0]); return s.outputs
def raio(x,z,c): return M('SQRT',M('ADD',M('MULTIPLY',x,x),M('POWER',M('SUBTRACT',z,c),2.)))
def perto(v,r): return M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',v,r)),.02)
# (raio, cota Z do centro) dos dois arcos, na malha original
ARCOS=((7.5,0.),(10.5,.694))
de=next(n for n in N if n.bl_idname=='GeometryNodeDeleteGeometry'); mg=de.outputs[0].links[0].to_node; assert mg.bl_idname=='GeometryNodeMergeByDistance'
sp=mg.outputs[0].links[0].to_node; assert sp.bl_idname=='GeometryNodeSetPosition'
# só o contorno do perfil
viz=no('GeometryNodeInputMeshEdgeNeighbors'); d=no('GeometryNodeDeleteGeometry',domain='EDGE',mode='EDGE_FACE')
L(mg.outputs[0],d.inputs['Geometry']); L(M('GREATER_THAN',viz.outputs[0],1.5),d.inputs['Selection'])
ev=no('GeometryNodeInputMeshEdgeVertices'); p1,p2=xyz(ev.outputs['Position 1']),xyz(ev.outputs['Position 2'])
arco=[M('MULTIPLY',perto(raio(p1[0],p1[2],c),r),perto(raio(p2[0],p2[2],c),r)) for r,c in ARCOS]
sg=no('GeometryNodeSeparateGeometry',domain='EDGE'); L(d.outputs[0],sg.inputs[0]); L(M('ADD',*arco),sg.inputs['Selection'])
sb=no('GeometryNodeSubdivideMesh',label='Alisar arcos'); L(sg.outputs[0],sb.inputs[0]); sb.inputs['Level'].default_value=3
# projeta cada ponto novo no círculo do seu arco
p=xyz(no('GeometryNodeInputPosition').outputs[0]); dentro=M('LESS_THAN',raio(p[0],p[2],ARCOS[0][1]),8.5)
def esc(i): return M('ADD',M('MULTIPLY',dentro,ARCOS[0][i]),M('MULTIPLY',M('SUBTRACT',1.,dentro),ARCOS[1][i]))
r,c=esc(0),esc(1); k=M('DIVIDE',r,raio(p[0],p[2],c)); v=no('ShaderNodeCombineXYZ')
L(M('MULTIPLY',p[0],k),v.inputs[0]); L(p[1],v.inputs[1]); L(M('ADD',c,M('MULTIPLY',M('SUBTRACT',p[2],c),k)),v.inputs[2])
s=no('GeometryNodeSetPosition'); L(sb.outputs[0],s.inputs['Geometry']); L(v.outputs[0],s.inputs['Position'])
j=no('GeometryNodeJoinGeometry'); L(s.outputs[0],j.inputs[0]); L(sg.outputs[1],j.inputs[0])
w=no('GeometryNodeMergeByDistance'); L(j.outputs[0],w.inputs['Geometry']); w.inputs['Distance'].default_value=.003
# fecha o perfil: deita-o, enche e volta a pô-lo em Y = -9
def tr(x,rx=0.,y=0.):
    t=no('GeometryNodeTransform'); L(x,t.inputs['Geometry']); t.inputs['Rotation'].default_value=(rx,0,0); t.inputs['Translation'].default_value=(0,y,0); return t.outputs[0]
mc=no('GeometryNodeMeshToCurve'); L(tr(w.outputs[0],-math.pi/2),mc.inputs[0])
fc=no('GeometryNodeFillCurve'); L(mc.outputs[0],fc.inputs[0]); fc.inputs['Mode'].default_value='N-gons'
L(tr(fc.outputs[0],math.pi/2,-9.),sp.inputs['Geometry'])
for n in N:
    if n.bl_idname=='GeometryNodeMeshCylinder': n.inputs['Vertices'].default_value=96
    if n.bl_idname=='GeometryNodeFilletCurve': n.inputs['Count'].default_value=32
novos=list(N)[list(N).index(viz):]
for i,n in enumerate(novos): n.location=(i%10*190,900+(i//10)*240)
t=bpy.data.texts['Anexo']; t.write('\nCurvas lisas (31 de dezembro, regra do Ricardo): berço e corpo com 192 vértices por volta, cantos 128, furos 96. Raios e furos iguais.\n')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[-1]),compress=True,relative_remap=False)
