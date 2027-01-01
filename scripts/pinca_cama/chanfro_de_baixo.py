"""Base da pinça do cabo da cama: chanfro de 3 mm a 45° na aresta de baixo, do lado por onde sai o cabo (Ricardo, 2027-01-01, 22:21).
Uso: python chanfro_de_baixo.py pinca_cama_base.blend   (grava no mesmo ficheiro)"""
import bpy, sys, os, math
f = os.path.abspath(sys.argv[1]); bpy.ops.wm.open_mainfile(filepath=f); NOME = 'Chanfro por baixo, saída do cabo (mm)'
o = bpy.data.objects['Pinça do cabo da cama - Base']; m = o.modifiers[0]; g = m.node_group; I = g.interface; N = g.nodes; L = g.links
if any(i.name == NOME for i in I.items_tree): sys.exit('Já está feito.')
k = I.new_socket(NOME, in_out='INPUT', socket_type='NodeSocketFloat'); k.default_value = 3.; k.min_value = .1; k.max_value = 4.5; k.description = 'A 45°, na aresta da face de baixo com a face da saída do cabo'
getattr(m.properties.inputs, k.identifier).value = 3.
c = next(s for s in N['Group Input'].outputs if s.name == NOME); D = 20 / math.sqrt(2)
def M(a, b, k_):                                                    # a + b * c
    n = N.new('ShaderNodeMath'); n.operation = 'MULTIPLY_ADD'; L.new(c, n.inputs[0]); n.inputs[1].default_value = b; n.inputs[2].default_value = a; n.label = k_; return n.outputs[0]
v = N.new('ShaderNodeCombineXYZ'); v.inputs['X'].default_value = -47.; L.new(M(94. + D, -.5, 'Y do corte'), v.inputs['Y']); L.new(M(49.3 - D, .5, 'Z do corte'), v.inputs['Z'])
b = N.new('GeometryNodeMeshCube'); b.label = 'Chanfro de baixo'; b.inputs['Size'].default_value = (40., 40., 40.)
t = N.new('GeometryNodeTransform'); L.new(b.outputs['Mesh'], t.inputs['Geometry']); L.new(v.outputs[0], t.inputs['Translation']); t.inputs['Rotation'].default_value = (math.pi / 4, 0, 0)
L.new(t.outputs[0], N['Mesh Boolean'].inputs['Mesh 2'])
bpy.data.texts[0].write('\nCHANFRO POR BAIXO (2027-01-01, 22:21, pedido do Ricardo): 3 mm a 45° na aresta da face de baixo, do lado por onde sai o cabo. É uma entrada do modificador. Ficam 2,3 mm até ao canal.\n')
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f, compress=True, relative_remap=False); print('ok')
