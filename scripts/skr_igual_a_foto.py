"""eletronica/skr_e3_dip_v1.1.blend, feito a partir de skr_e3_dip.blend: deixa a SKR igual à placa de Ricardo (foto de 2026-12-30): texto V1.1, três TMC2208 V3.0 da BIGTREETECH em X, Y e Z
(extrusor vazio), dissipador azul no do Y, quatro dissipadores de alumínio, fusível amarelo de 20 A e jumpers na posição do extrusor.
Uso: python skr_igual_a_foto.py skr_e3_dip.blend textos_v1.1.png LiberationSans-Bold.ttf  (grava por cima do ficheiro indicado)"""
import bpy, bmesh, sys, os, math
from mathutils import Matrix, Vector
F, TXT, FONTE = sys.argv[1:4]
bpy.ops.wm.open_mainfile(filepath=F); D = bpy.data
placa = D.objects['SKR E3-DIP V1.1']; col = D.collections['SKR E3-DIP V1.1']
# texto V1.1
velha = next(i for i in D.images if i.name == 'skr_e3_dip_textos.png')
im = D.images.load(TXT, check_existing=False); im.name = 'SKR V1.1 - serigrafia'; im.colorspace_settings.name = velha.colorspace_settings.name; im.pack(); im.filepath = '//texturas/skr_e3_dip_v1.1_textos.png'
velha.user_remap(im); D.images.remove(velha)
def mat(n, cor, metal=0., rug=.5):
    m = D.materials.get(n)
    if not m:
        m = D.materials.new(n); p = m.node_tree.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value = (*cor, 1); p.inputs['Metallic'].default_value = metal; p.inputs['Roughness'].default_value = rug; m.diffuse_color = (*cor, 1)
    return m
PRETA = mat('Driver - placa preta', (.012, .012, .014), 0, .35); OURO = mat('Driver - cobre dourado', (.83, .56, .2), 1, .35); EST = mat('Driver - estanho', (.7, .7, .7), 1, .35)
BR = mat('Driver - textos', (.85, .85, .85)); AZUL = mat('Dissipador azul', (.01, .06, .45), .8, .35); ALU = mat('Dissipador de alumínio', (.8, .8, .81), 1, .35)
AM = mat('Fusível 20 A - amarelo', (.85, .8, .02), 0, .2); PL = mat('Jumper preto', (.01, .01, .01), 0, .4)
class M:                                    # junta caixas, cilindros e textos numa só malha
    def __init__(s, mats): s.b = bmesh.new(); s.m = mats
    def fim(s, antes, m):
        for f in s.b.faces:
            if f not in antes: f.material_index = s.m.index(m)
    def cx(s, x0, x1, y0, y1, z0, z1, m, ch=0):
        a = set(s.b.faces); r = bmesh.ops.create_cube(s.b, size=1, matrix=Matrix.Translation(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)) @ Matrix.Diagonal((x1-x0, y1-y0, z1-z0, 1)))
        if ch: bmesh.ops.bevel(s.b, geom=list({e for v in r['verts'] for e in v.link_edges}), offset=ch, segments=2, affect='EDGES', profile=.5)
        s.fim(a, m)
    def cil(s, x, y, z0, z1, r, m, n=32):
        a = set(s.b.faces); bmesh.ops.create_cone(s.b, cap_ends=True, segments=n, radius1=r, radius2=r, depth=z1-z0, matrix=Matrix.Translation((x, y, (z0+z1)/2))); s.fim(a, m)
    def txt(s, t, x, y, z, h, m, rot=0):
        c = D.curves.new('t', 'FONT'); c.body = t; c.size = h; c.font = fonte; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 4
        o = D.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
        me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, 'Z'))
        a = set(s.b.faces); s.b.from_mesh(me); s.fim(a, m); D.objects.remove(o); D.curves.remove(c); D.meshes.remove(me)
    def malha(s, n):
        me = D.meshes.new(n)
        for x in s.m: me.materials.append(x)
        s.b.normal_update(); s.b.to_mesh(me); s.b.free(); return me
fonte = D.fonts.load(FONTE)
def por(n, me, loc, rot=0):
    o = D.objects.get(n)
    if o: D.objects.remove(o)
    o = D.objects.new(n, me); o.location = loc; o.rotation_euler.z = rot; col.objects.link(o); return o
# --- TMC2208 V3.0: 20,3 x 15,3 mm, origem no centro, por baixo da barra de pinos
d = M([PRETA, OURO, EST, BR]); T = 4.1                     # T: face de cima da placa (barra de 2,5 mais placa de 1,6)
d.cx(-10.1, 10.1, -7.65, 7.65, 2.5, T, PRETA)
for y in (-6.35, 6.35):
    d.cx(-10.1, 10.1, y-1.25, y+1.25, 0, 2.5, PRETA)
    for i in range(8):
        x = -8.89 + 2.54*i; d.cil(x, y, T, T+.05, .85, EST); d.cil(x, y, -3, T+.9, .32, EST, 16)
d.cx(-5.3, 4.9, -4.6, 4.6, T, T+.04, OURO)
for i in range(5):
    for j in range(5): d.cil(-1.6+.8*i, -1.6+.8*j, T+.04, T+.05, .13, PRETA, 16)
for x, y in ((-2, 2.6), (2.2, 2.6), (-4.4, -2.2)): d.cil(x, y, T+.04, T+.05, .5, PRETA)
d.cx(-9.6, -6.6, 1.2, 4.2, T, T+1, BR); d.cil(-8.1, 2.7, T+1, T+1.5, 1.25, EST); d.cx(-9, -7.2, 2.55, 2.85, T+1.5, T+1.51, PRETA); d.cx(-8.25, -7.95, 1.8, 3.6, T+1.5, T+1.51, PRETA)
for x, y in ((-9.1, -1.1), (-7.6, -2.3), (-9.1, -3.5)): d.cil(x, y, T, T+.04, .65, OURO); d.cil(x, y, T+.04, T+.05, .35, PRETA)
z = T+.05; q = -math.pi/2
d.cx(5.3, 6.8, -2, 1.6, T, T+.03, BR); d.txt('TOP', 6.05, -.2, z, 1.5, PRETA, q)
d.txt('TMC2208-V3.0', 7.55, 0, z, 1.25, BR, q); d.txt('BIGTREETECH', 8.95, 0, z, 1.35, BR, q); d.txt('VM', -9, 4.9, z, 1.1, BR); d.txt('EN', -7.6, -4.6, z, 1.2, BR)
drv = d.malha('Driver TMC2208 V3.0 BIGTREETECH')
Z = 8.5                                                   # topo das barras fêmeas
for e, x in (('X', 10.6), ('Y', 30.9), ('Z', 51.2)): por(f'Driver TMC2208 V3.0 | {e}', drv, (x, 53.35, Z))
# --- dissipador azul, 9 x 9, com 5 x 4 pinos
a = M([AZUL]); a.cx(-4.5, 4.5, -4.5, 4.5, 0, 1.5, AZUL)
for i in range(5):
    for j in range(4): a.cx(-4.5+2*i, -3.5+2*i, -4.5+2.5*j, -3+2.5*j, 1.5, 9, AZUL)
por('Dissipador azul | driver Y', a.malha('Dissipador azul 9x9x9'), (30.9-1.2, 53.6, Z+T+.05))
# --- dissipador de alumínio, 8,8 x 8,8 x 5, cinco aletas
k = M([ALU]); k.cx(-4.4, 4.4, -4.4, 4.4, 0, 1.2, ALU)
for i in range(5): k.cx(-4.4+1.95*i, -3.4+1.95*i, -4.4, 4.4, 1.2, 5, ALU)
me = k.malha('Dissipador de alumínio 8,8x8,8x5')
for n, x, y, z, r in (('Q3', 26.55, 18.6, 2.3, math.pi/2), ('Q1', 37.4, 18.2, 2.3, 0), ('U5', 50.56, 23.2, 1.1, 0), ('processador', 64.7, 32.2, 1.1, 0)): por('Dissipador de alumínio | '+n, me, (x, y, z), r)
# --- fusível de lâmina de 20 A, em cima do porta-fusível
f = M([AM, EST, BR]); f.cx(-9.5, 9.5, -2.5, 2.5, 7, 12.5, AM, .8); f.cx(-7, 7, -1.9, 1.9, 2, 7, AM, .4)
for s in (-1, 1): f.cx(s*4.8-2.6, s*4.8+2.6, -.35, .35, -4, 2, EST); f.cil(s*5.5, 0, 12.5, 12.52, .6, EST)
f.txt('20', 0, 0, 12.55, 3.6, BR)
por('Fusível de 20 A', f.malha('Fusível de lâmina 20 A'), (8.2, 17.5, 10))
# --- jumpers da posição do extrusor (os dos drivers montados não se veem na foto)
j = M([PL]); j.cx(-2.5, 2.5, -1.2, 1.2, 0, 6, PL, .25); me = j.malha('Jumper 2,54')
for i in range(4): por(f'Jumper do extrusor | {i+1}', me, (79.0, 57.2-2.54*i, 2.55))
for s in D.objects["Borne HE"].material_slots:                # na foto os parafusos do HE são prateados, como os outros
    if s.material.name == "Parafuso de latão": s.material = D.materials["Metal prateado"]
D.fonts.remove(fonte)
t = D.texts['Anexo']; nota = 'Placa igual à foto de Ricardo de 2026-12-30'
if nota not in t.as_string():
    t.write(f"\n{nota}: SKR E3-DIP V1.1 (texto corrigido de V1.0), três TMC2208 V3.0 da BIGTREETECH em X, Y e Z, lugar do extrusor vazio, dissipador azul no do Y, quatro dissipadores de alumínio, fusível de 20 A e quatro jumpers. Drivers, dissipadores e fusível com medidas tiradas da foto: alturas a olho. Script: scripts/skr_igual_a_foto.py\n")
t.use_fake_user = True
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=F, compress=True)
