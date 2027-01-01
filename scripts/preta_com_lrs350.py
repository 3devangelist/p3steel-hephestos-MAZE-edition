"""Montagem aberta: a máquina preta passa a ter a fonte LRS-350-24, com o suporte e a tampa de 230 V, iguais aos da dourada (instâncias das mesmas peças).
A fonte, o suporte e a tampa da Anet ficam em OPÇÕES GUARDADAS, sem se apagar. Não abre, não grava, não recarrega. Pode correr duas vezes."""
import bpy, os
D = bpy.data; O = D.objects; C = D.collections; SUF = ' (preta)'; NOVA = 'Fonte LRS-350-24 + suporte' + SUF
def faz():
    s = D.scenes['Scene']; raiz = O['MÁQUINA 2 - PRETA']; m2 = C['MÁQUINA 2 - PRETA (SKR, peças da Anet)']; opc = C['OPÇÕES GUARDADAS (escondidas)']; anet = C['Fonte Anet A8 12 V + suporte']
    sup = [C[n] for n in ('Suporte LRS-350 - A, chapa', 'Suporte LRS-350 - B, moldura')]; vis = [c for c in sup if not c.hide_viewport] or sup[1:]
    origem = [O['Mean Well LRS-350-24 - 24 V'], O['Tampa 230 V - LRS-350']] + [o for c in vis[:1] for o in c.objects]
    n = C.new(NOVA); m2.children.link(n)
    for o in origem:
        x = o.copy(); x.name = o.name + SUF; x.parent = raiz; x.matrix_parent_inverse.identity(); x.hide_viewport = x.hide_render = False; n.objects.link(x)
    for p in list(C):
        if anet.name in p.children and p != opc: p.children.unlink(anet)
    if anet.name not in opc.children: opc.children.link(anet)
    t = D.texts['Anexo']; t.write("\nMÁQUINA PRETA (Ricardo, 2027-01-01, 16:19): fonte LRS-350-24 de 24 V, com o suporte e a tampa de 230 V, iguais aos da dourada. As peças da fonte da Anet estão em OPÇÕES GUARDADAS.\n")
    s.view_layers[0].update(); return [o.name for o in n.objects]
assert os.path.basename(D.filepath) == 'P3Steel_montagem.blend', D.filepath
result = {'feito': False, 'motivo': 'a preta já tem a LRS-350'} if NOVA in C else {'feito': True, 'postas': faz()}
print(result)
