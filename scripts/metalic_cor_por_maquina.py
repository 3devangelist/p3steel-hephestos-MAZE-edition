"""biblioteca.blend: o material METALIC passa a aceitar outra cor por máquina. Lê a propriedade "cor_metalic" do objeto que está na montagem
(ESTRUTURA, mesa, barras). Sem essa propriedade fica o preto de sempre. Uso: python metalic_cor_por_maquina.py biblioteca.blend (grava)"""
import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); m = bpy.data.materials['METALIC']; t = m.node_tree; N = t.nodes
if 'Cor da máquina' not in N:
    p = N['Principled BSDF']; b = p.inputs['Base Color']
    a = N.new('ShaderNodeAttribute'); a.name = a.label = 'Cor da máquina'; a.attribute_type = 'INSTANCER'; a.attribute_name = 'cor_metalic'; a.location = (-900, 500)
    g = N.new('ShaderNodeMath'); g.name = g.label = 'Tem cor?'; g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .001; g.location = (-680, 560)
    x = N.new('ShaderNodeMix'); x.name = x.label = 'Preto ou cor da máquina'; x.data_type = 'RGBA'; x.location = (-440, 500)
    me = N.new('ShaderNodeMath'); me.name = me.label = 'Brilho de metal da cor'; me.operation = 'MULTIPLY'; me.inputs[1].default_value = .85; me.location = (-440, 250)
    A = [s for s in x.inputs if s.type == 'RGBA']; A[0].default_value = b.default_value[:]
    L = t.links.new
    L(a.outputs['Fac' if 'Fac' in a.outputs else 'Factor'], g.inputs[0]); L(g.outputs[0], x.inputs[0]); L(a.outputs['Color'], A[1]); L(next(s for s in x.outputs if s.type == 'RGBA'), b)
    L(g.outputs[0], me.inputs[0]); L(me.outputs[0], p.inputs['Metallic'])
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[1], compress=True)
