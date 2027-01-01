"""Pé da doca até ao outro parafuso da frente do motor Z direito (1/1/2027)."""
import bpy,bmesh
exec(open('faz.py').read().split("if __name__=='__main__'")[0])
P=Vector((180.8,-46.3,0))
bpy.ops.wm.open_mainfile(filepath=B+'pecas/klicky/doca_bloco.blend');o=bpy.data.objects['Doca da sonda em bloco'];v=o.data
me=malha('Doca da sonda em bloco','doca_base.stl',MAQ);me.materials.append(v.materials[0]);o.data=me;bpy.data.meshes.remove(v);me.name='Doca da sonda em bloco'
bpy.data.texts['Anexo'].write('\n2027-01-01, pedido de Ricardo: a base vai até ao outro parafuso da frente do motor (X 180,8), na mesma peça, a contornar o acoplador com 1 mm. Aperta com dois M3x10 (trás e frente direita); o M3x8 da frente esquerda continua tapado pelo bloco.\n')
grava('pecas/klicky/doca_bloco.blend')
bpy.ops.wm.open_mainfile(filepath=B+'doca_klicky.blend');me=bpy.data.objects['Doca em bloco - Parafuso M3x10'].data
me.vertices.add(1);me.vertices[-1].co=P+Vector((0,0,54.3));me.attributes['rot'].data[-1].vector=(0,0,0);me.update();print('P',[tuple(v.co) for v in me.vertices],[tuple(a.vector) for a in me.attributes['rot'].data])
bpy.data.texts['Anexo'].write('\n2027-01-01: a doca aperta também no parafuso da frente do motor do lado do varão, com um M3x10 no lugar do M3x8 com anilha (saíram do eixo_z.blend).\n');grava('doca_klicky.blend')
bpy.ops.wm.open_mainfile(filepath=B+'eixo_z.blend')
for n in('Z - Parafuso M3x8','Z - Anilha M3'):
    me=bpy.data.objects[n].data;b=bmesh.new();b.from_mesh(me);x=[v for v in b.verts if (v.co.xy-P.xy).length<.05];assert len(x)==1;bmesh.ops.delete(b,geom=x,context='VERTS');b.to_mesh(me);b.free();print('P',n,len(me.vertices))
bpy.data.texts['Anexo'].write('\n2027-01-01: o parafuso da frente do motor direito, do lado do varão, passou para doca_klicky.blend (M3x10, sem anilha), porque aperta também a doca da sonda.\n');grava('eixo_z.blend')
