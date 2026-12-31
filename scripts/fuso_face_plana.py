"""Fuso do rasgo: a face de fora da aba fica plana. O corpo do encaixe começava sempre 1 mm acima da chapa e, com a aba de 0,8 mm, saía 0,2 mm. Passa a começar a meio da aba. Já foi corrido. Uso: python fuso_face_plana.py <pasta blender>"""
import bpy, sys
P = sys.argv[-1].rstrip('/') + '/'; bpy.ops.wm.open_mainfile(filepath=P + 'biblioteca.blend'); g = bpy.data.node_groups['Fuso do rasgo']
if 'Meio da aba' not in g.nodes:
    m = g.nodes.new('ShaderNodeMath'); m.name = m.label = 'Meio da aba'; m.operation = 'MULTIPLY'; m.inputs[1].default_value = -.5; c = g.nodes['Combine XYZ.003']; m.location = (c.location.x - 180, c.location.y)
    g.links.new(g.nodes['Group Input'].outputs['Espessura da aba'], m.inputs[0]); g.links.new(m.outputs[0], c.inputs['Z'])
o = bpy.data.objects['Fuso do rasgo']; bpy.context.view_layer.update(); b = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
import bmesh; q = bmesh.new(); q.from_mesh(b); print('# altura', min(v.co.z for v in b.vertices), max(v.co.z for v in b.vertices), 'arestas abertas', sum(not e.is_manifold for e in q.edges), 'volume', round(q.calc_volume(), 1), 'em -0,8:', sorted({round((v.co.x ** 2 + v.co.y ** 2) ** .5, 2) for v in b.vertices if abs(v.co.z + .8) < .01})[:4])
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=P + 'biblioteca.blend', compress=True)
