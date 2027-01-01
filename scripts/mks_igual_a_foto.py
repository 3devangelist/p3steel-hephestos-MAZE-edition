"""eletronica/mks_gen_v1.4.blend igual à placa de Ricardo (foto de 2026-12-30): quatro TMC2208 V2.0 da MKS em X, Y, Z e E0 (E1 vazio), dissipadores pretos nos quatro (pedido de Ricardo; na foto só no X e no Y),
letras "MKS Gen V1.4" como as da foto e os componentes pequenos (resistências, condensadores, LED, díodos, fusíveis).
Uso: python mks_igual_a_foto.py mks_gen_v1.4.blend DejaVuSansMono.ttf LiberationSerif-Bold.ttf  (grava por cima do ficheiro indicado)"""
import bpy, bmesh, sys, os, math, numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
F, FONTE, SERIFA = sys.argv[1:4]
bpy.ops.wm.open_mainfile(filepath=F); D = bpy.data
col = D.collections['MKS Gen V1.4']; assert 'Driver TMC2208 V2.0 | X' not in D.objects, 'já está feito'
def mat(n, cor, metal=0., rug=.5):
    m = D.materials.get(n)
    if not m:
        m = D.materials.new(n); p = m.node_tree.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value = (*cor, 1); p.inputs['Metallic'].default_value = metal; p.inputs['Roughness'].default_value = rug; m.diffuse_color = (*cor, 1)
    return m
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

# --- textos: o nome da placa na foto é "MKS(R) Gen V1.4", em letra com serifa
T0 = os.path.join(os.path.dirname(F), 'texturas', 'mks_gen_v1.4_textos.png'); T1 = T0.replace('_textos', '_foto_textos')
K = 18.                                                    # pixeis por mm; imagem com X para a direita e Y para cima
im = Image.open(T0).convert('RGB'); d_ = ImageDraw.Draw(im); H = im.height
px = lambda x, y: (x*K, H-y*K)
d_.rectangle([*px(78.2, 31.2), *px(110.8, 23.7)], fill=(0, 0, 0))
f1 = ImageFont.truetype(SERIFA, 81); f2 = ImageFont.truetype(SERIFA, 46); x, y = px(78.6, 24.3)
L = f1.getlength('MKS') ; d_.text((x, y), 'MKS', font=f1, fill='white', anchor='ls'); d_.text((x+L+2, y-30), '\u00ae', font=f2, fill='white', anchor='ls')
d_.text((x+L+f2.getlength('\u00ae')+6, y), 'Gen V1.4', font=f1, fill='white', anchor='ls')
B_ = np.asarray(im).copy(); B_[abs(B_.astype(int)-np.array([212, 160, 55])).sum(2) < 90] = (176, 176, 172); Image.fromarray(B_).save(T1)   # na foto os contactos são estanhados
velha = D.images['mks_gen_v1.4_textos.png']; nova = D.images.load(T1); nova.colorspace_settings.name = velha.colorspace_settings.name
nova.name = 'mks_gen_v1.4_foto_textos.png'; nova.filepath = '//texturas/mks_gen_v1.4_foto_textos.png'; velha.user_remap(nova); D.images.remove(velha)
# --- TMC2208 V2.0 da MKS: 20,3 x 15,3 mm, branca, pinos ao longo de X, origem no centro, por baixo da barra de pinos
BRANCA = mat('Driver MKS - placa branca', (.78, .78, .8), 0, .4); VERDE = mat('Driver MKS - lado da placa', (.05, .16, .08), 0, .5); PT = mat('Driver MKS - textos', (.012, .012, .014)); EST = mat('Driver - estanho', (.7, .7, .7), 1, .35)
PL = mat('Jumper preto', (.01, .01, .01), 0, .4)
d = M([BRANCA, VERDE, PT, EST, PL]); T = 4.1; z = T+.02; q = -math.pi/2
d.cx(-10.15, 10.15, -7.65, 7.65, 2.5, T-.03, VERDE); d.cx(-10.15, 10.15, -7.65, 7.65, T-.03, T, BRANCA)
esq = ['GND', '2B', '2A', '1A', '1B', 'VDD', 'GND']; dir_ = ['EN', 'MS1', 'MS2', None, 'UART', 'NC', 'STEP', 'DIR']
for y in (-6.36, 6.36):
    d.cx(-10.1, 10.1, y-1.25, y+1.25, 0, 2.5, PL)
    for i in range(8):
        x = -8.89+2.54*i
        if (y > 0 and i == 0) or (y < 0 and i == 7): d.cx(x-.8, x+.8, y-.8, y+.8, T, T+.05, EST)
        else: d.cil(x, y, T, T+.05, .85, EST)
        d.cil(x, y, -3, T+.7, .32, EST, 16)
for i, t in enumerate(esq): d.txt(t, -6.35+2.54*i, 5.3-.5*len(t), z, 1.75, PT, q)
for i, t in enumerate(dir_):
    if t: d.txt(t, -8.89+2.54*i, -5.3+.5*len(t), z, 1.75, PT, q)
d.txt('TMC2208 V2.0', 2.2, 1.45, z, 2.6, PT); d.txt('MKS', -3.9, -.75, z, 2.9, PT); d.txt('M-D-X-J-01008', 5.2, -.75, z, 1.45, PT); d.txt('001', 8.8, -2.05, z, 1.4, PT); d.txt('-R8-', -.1, -4., z, 1.3, PT, q)
d.cx(-8.9, -6.3, 1.25, 3.85, T, T+.9, EST); d.cil(-7.6, 2.55, T+.9, T+1.5, 1.1, EST); d.cx(-8.5, -6.7, 2.45, 2.75, T+1.5, T+1.51, PT); d.cx(-7.75, -7.45, 1.7, 3.5, T+1.5, T+1.51, PT)
for x, y in ((-7.2, -2.4), (-8.85, -1.05), (-9., -2.9)): d.cil(x, y, T, T+.04, .75, EST); d.cil(x, y, T+.04, T+.05, .45, PT)
drv = d.malha('Driver TMC2208 V2.0 MKS'); Z = 8.5; CX = {'X': 39.59, 'Y': 61.93, 'Z': 84.27, 'E0': 106.62}
for e, x in CX.items(): por(f'Driver TMC2208 V2.0 | {e}', drv, (x, 67.71, Z))
# --- dissipador preto de 9 x 9, com 4 x 5 pinos
AL = float(os.environ.get('ALT', '9')); PRD = mat('Dissipador preto', (.012, .012, .013), .6, .45); a = M([PRD]); a.cx(-4.5, 4.5, -4.5, 4.5, 0, 1.6, PRD)
for i in range(4):
    for j in range(5): a.cx(-4.5+2.5*i, -3+2.5*i, -4.5+2*j, -3.5+2*j, 1.6, AL, PRD)
dis = a.malha('Dissipador preto 9x9')
for e in CX: por(f'Dissipador preto | driver {e}', dis, (CX[e]+{'X': .5, 'Y': -.5}.get(e, 0), 67.31, Z+T+.05))
# --- valores das bobinas
t = M([PT, mat('Driver - textos', (.85, .85, .85))]); CL = t.m[1]
t.txt('150', 44.1, 39.65, 6.83, 3.2, CL, q); t.txt('220', 19.6, 34., 6.83, 3.2, CL); por('Valores das bobinas', t.malha('Valores das bobinas'), (0, 0, 0))
# --- componentes pequenos, pelos contactos livres da serigrafia
A = np.asarray(im).astype(int); ouro = (abs(A-np.array([212, 160, 55])).sum(2) < 60); lab, n = ndimage.label(ouro); P = []
for k, s in enumerate(ndimage.find_objects(lab)):
    h, w = s[0].stop-s[0].start, s[1].stop-s[1].start
    if 11 <= min(h, w) and max(h, w) <= 24 and (lab[s] == k+1).mean() > .93: P.append(((s[1].start+w/2)/K, (H-s[0].start-h/2)/K, w/K, h/K))
print('contactos', len(P)); COND = [(650,909),(512,1001),(512,1131),(640,1184),(898,822),(974,458),(804,1115),(944,1256),(869,1384),(1051,1361),(1051,1402),(920,1493),(698,1515),(768,1598),(780,1806),(574,1602),(595,1602)]+[(674, y) for y in (709,667,624,581,538,496)]
LED = [(1103, y) for y in (1777,1798,1819,1840)]; g = lambda a: ((2000-a[1])*143/2000, 84-a[0]*84/1175)
RES = mat('Resistência SMD', (.015, .015, .017), 0, .4); CER = mat('Condensador cerâmico', (.36, .27, .18), 0, .5); LB = mat('LED branco', (.8, .8, .75), 0, .3); c = M([RES, CER, LB, EST]); usado = set(); nr = 0
for i, p in enumerate(P):
    if i in usado: continue
    v = sorted((math.hypot(p[0]-r[0], p[1]-r[1]), j) for j, r in enumerate(P) if j != i and j not in usado and min(abs(p[0]-r[0]), abs(p[1]-r[1])) < .12)
    if not v or not .9 < v[0][0] < 2.1: continue
    r = P[v[0][1]]; usado |= {i, v[0][1]}; x, y = (p[0]+r[0])/2, (p[1]+r[1])/2; aoX = abs(p[0]-r[0]) > abs(p[1]-r[1]); nr += 1
    m = CER if min(math.dist((x, y), g(o)) for o in COND) < .7 else RES
    for u0, u1, mm, e in ((-.5, .5, m, 0), (-.8, -.5, EST, .01), (.5, .8, EST, .01)):
        b = (x+u0, x+u1, y-.4-e, y+.4+e) if aoX else (x-.4-e, x+.4+e, y+u0, y+u1); c.cx(*b, 0, (.5 if m is not CER else .75)+e, mm)
print('pequenos', nr)
def caixa(a, lx, ly, h, m): x, y = g(a); c.cx(x-lx/2, x+lx/2, y-ly/2, y+ly/2, 0, h, m)
for a in ((275,1620),(375,1553),(375,1596),(489,822),(489,896),(443,995),(443,1127),(443,1252),(1033,717)): caixa(a, *((1.6, 3.2) if a in ((275,1620),(375,1553),(375,1596),(1033,717)) else (3.2, 1.6)), .5, RES)
for a, lx, ly, h in (((485,1346),4.6,3.2,.9),((877,1473),4.6,3.2,.9),((1110,1731),3.2,4.6,.9),((714,1901),2.6,3.4,.8),((957,1804),2.6,3.4,.8),((945,1749),2.8,4.6,2.1),((1017,1777),4.6,2.8,2.1),((622,1483),2.8,4.6,2.1),((895,1559),4.2,3.6,3.)): caixa(a, lx, ly, h, RES)
caixa((839,1072), 3.2, 1.6, .9, EST); caixa((811,1450), 2.9, 1.5, 1., RES)
por('Componentes pequenos', c.malha('Componentes pequenos'), (0, 0, 0))
D.materials['Borne azul'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.012, .27, .55, 1)
o = D.objects['Botão RESET']; vs = [o.matrix_world@v.co for v in o.data.vertices]; cx, cy, cz = [(min(v[k] for v in vs)+max(v[k] for v in vs))/2 for k in range(3)]; zt = max(v.z for v in vs)
for s in o.material_slots:
    if s.material.name == 'Plástico preto': s.material = D.materials['Metal prateado']
b = M([EST, D.materials['Botão vermelho']]); b.cx(-3, 3, -3, 3, 0, 3.4, EST); b.cil(0, 0, 3.4, zt+.1, 1.7, b.m[1], 64); por('Botão RESET - corpo', b.malha('Botão RESET - corpo'), (cx, cy, 0))
D.fonts.remove(fonte)
t = D.texts['Anexo']; s = t.as_string().replace(' Os drivers não estão incluídos.', ''); t.clear()
t.write(s.rstrip()+'\n\nPlaca igual à foto de Ricardo de 2026-12-30: quatro TMC2208 V2.0 da MKS (X, Y, Z e E0), lugar do E1 vazio. Dissipadores pretos nos quatro, a pedido de Ricardo (2027-01-01); na foto só o X e o Y os têm. Drivers e dissipadores feitos à mão pela foto; altura do dissipador (%g mm) estimada.\n' % AL); t.use_fake_user = True
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=F, compress=True)
