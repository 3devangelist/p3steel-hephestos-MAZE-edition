# SPDX-License-Identifier: GPL-3.0-or-later
"""Lista de peças: conta tudo o que está VISÍVEL na montagem, diz como cada peça
se obtém (imprimir, chapa, comprar, ferragem) e a que grupo pertence, mostra a
tabela numa janela e exporta em CSV. Não altera o modelo.

Conta através de instâncias de coleções (ficheiros ligados, em qualquer número
de níveis) e de Geometry Nodes.

Instalar: Preferências > Add-ons > Install from Disk, ou abrir no editor de
texto e carregar em Run. Usar: Vista 3D, tecla N, separador "Peças".

Marcas (propriedades personalizadas, todas opcionais):
  peca_tipo   numa coleção: a coleção inteira é UMA peça, com o nome dela.
              num objeto: esse objeto é uma peça desse tipo.
              Valores: Imprimir, Chapa, Comprar, Ferragem, Ignorar.
              "Ignorar" num Empty da montagem deixa de fora tudo o que ele traz.
  peca_conjunto  numa coleção com peca_tipo: nome do conjunto comprado de que ela
              faz parte. Todas as que têm o mesmo nome contam juntas como UMA peça.
  peca_medida num objeto ou coleção: texto que substitui as medidas da caixa.
  peca_grupo  num Empty da montagem: nome do grupo (senão, o nome do Empty).
Sem marcas decide-se pelo nome e pelo material.

Nomes: o que vier depois de " | " é o sítio e não conta para a tabela
("Parafuso Bossard 3x10 | Fim de curso Y"), tal como o .001 no fim.
"""
bl_info = {
    "name": "Lista de peças e ferragens",
    "author": "P3Steel Hephestos Maze Edition",
    "version": (2, 2, 0),
    "blender": (4, 2, 0),
    "location": "Vista 3D > N > Peças",
    "description": "Conta as peças visíveis por tipo e por grupo e exporta em CSV",
    "category": "Object",
}

import csv
import os
import re
import traceback
from collections import Counter, defaultdict

import bmesh
import bpy
from bpy.app.handlers import persistent

TIPOS = {"Imprimir": "A imprimir", "Chapa": "Chapas", "Comprar": "A comprar",
         "Ferragem": "Ferragens", "?": "Por confirmar"}
ORDEM = list(TIPOS)

# Princípio do nome de cada ferragem (a ordem é a da tabela).
FERRAGENS = [r"parafuso|bossard", r"porca", r"anilha", r"inserto",
             r"perno|pino d[aeo]|cavilha", r"rolamento|LM\d+L?UU", r"íman", r"mola\b"]
COMPRAR = (r"nema|varão|guia [xyz]\b|correia|polia|rolo tensor|acoplador|tubo de ptfe"
           r"|filamento|fim de curso \w - placa|cama pcb|vidro|hotend|ventoinha \d"
           r"|.*\bturbina \d|tft|fonte ")
IGNORAR = r"cabo do|klicky - canal|referência"

# --- Só para o modelo antes da separação em ficheiros; as marcas mandam sempre ---
# coleções da montagem que são versões guardadas ou só para comparar
FORA = r"versão anterior|para comparar|área"
# objetos soltos que são uma só peça comprada
JUNTAR = [(r"BMG - ", "Extrusor Bondtech BMG"), (r"Switch\b", "Microswitch da sonda")]
SECCAO_GT2 = 5.838  # mm2
FICHEIROS_INTEIROS = {"bondtech_interior.blend": "Extrusor Bondtech BMG"}
# --------------------------------------------------------------------------------

MEDIDA = re.compile(r"(?<![\w,.])(M?)(\d+(?:[.,]\d+)?)\s?[x×]\s?(\d+(?:[.,]\d+)?)", re.I)
SITIO = re.compile(
    r"(?:(?<!do)(?<!da)\s+[XYZ])?(?:\s+(?:esquerd[ao]|direit[ao]|frente|trás|baixo|cima|[+-]))*$")


def sem_sitio(nome):
    # "PRINCIPAL_curve_.011" fica: ali o número é o que distingue as chapas
    return re.sub(r"(?<!_)\.\d{3,}$", "", nome.split(" | ")[0].strip())


def limpar(texto):
    """Tira do nome o sítio e o número de cópia."""
    texto = sem_sitio(texto)
    # "Rolamento MR825 2" -> cópia 2; "DIN 84" fica como está.
    texto = re.sub(r"(?<!DIN)(?<!ISO)(?<!NP)(?<!EN)\s+\d{1,2}$", "", texto)
    texto = SITIO.sub("", texto)
    return re.sub(r"(M\d+x[\d.,]+)\s+(?:n[ao]|d[ao])\s.*$", r"\1", texto).strip()


def ferragem(nome):
    """Nome normalizado da ferragem, ou None."""
    for parte in sem_sitio(nome).split(" - "):
        if not any(re.match(p, parte, re.I) for p in FERRAGENS):
            continue
        peca = limpar(parte)
        m = MEDIDA.search(peca)
        if re.match(FERRAGENS[0], peca, re.I) and m and not m.group(1):
            peca = f"Parafuso Bossard {m.group(2)}x{m.group(3)}"
        elif re.match(r"LM\d", peca, re.I):
            peca = "Rolamento " + peca
        return peca[:1].upper() + peca[1:]
    return None


def com_medida(peca, dim):
    """"Mola de nivelamento" -> "Mola de nivelamento 7x10,4"."""
    peca = re.sub(r"\s*\(polo .*?\)", "", peca)
    if re.search(r"\d", peca) or not any(dim):
        return peca
    return f"{peca} {dim[0]:g}x{dim[-1]:g}".replace(".", ",")


def nome_comprado(nome, dim):
    """Varões com o comprimento, polias e correias sem o eixo."""
    comp = round(max(dim))
    if re.match(r"guia [xyz]\b", nome, re.I):
        return f"Varão liso {min(dim):g}x{comp}"
    if re.match(r"varão", nome, re.I) and not MEDIDA.search(nome):
        return f"Varão trapezoidal T8x{comp}"
    if re.match(r"fim de curso \w - placa", nome, re.I):
        return "Placa de fim de curso RepRap"
    m = re.match(r"(polia|rolo tensor)\b.* - (.*)", nome, re.I)
    if m:
        return f"{m.group(1)} {m.group(2)}"
    return limpar(nome.split(" - ")[0]) if re.match("nema|acoplador", nome, re.I) else nome


def marca(bloco, nome="peca_tipo"):
    valor = str(bloco.get(nome, "") or "").strip()
    if nome != "peca_tipo" or not valor:
        return valor
    for tipo in list(TIPOS) + ["Ignorar"]:
        if valor.lower().startswith(tipo.lower()):
            return tipo
    return "?"


def comprimento_gt2(malha):
    """Comprimento de uma correia GT2 de 6 mm, seja qual for a volta que dá:
    o volume a dividir pela secção média (a do Y mede 656,25 mm)."""
    bm = bmesh.new()
    bm.from_mesh(malha)
    volume = abs(bm.calc_volume())
    bm.free()
    return volume / SECCAO_GT2


def ficheiro(bloco):
    return os.path.basename(bloco.library.filepath.replace("\\", "/")) if bloco.library else ""


def conjuntos():
    """{objeto original: (tipo, nome, medida)} das coleções que são uma só peça."""
    mapa, instanciadas, inteiras = {}, set(), defaultdict(set)
    for ob in bpy.data.objects:
        if ob.instance_type == 'COLLECTION' and ob.instance_collection:
            instanciadas.add(ob.instance_collection)
    for col in bpy.data.collections:
        tipo, nome = marca(col), marca(col, "peca_conjunto") or sem_sitio(col.name)
        lib = col.library.filepath.replace("\\", "/") if col.library else ""
        if not tipo and col in instanciadas:
            if "/eletronica/" in lib:
                tipo = "Comprar"
        if tipo:
            inteiras[col.library].add(col)
            for ob in col.all_objects:
                mapa[ob.as_pointer()] = tipo, nome, marca(col, "peca_medida")
    # Num ficheiro com uma só peça, o que os Geometry Nodes dela vão buscar fora
    # da coleção (pinos de uma placa, por exemplo) também faz parte dela.
    de_outras = {ob.as_pointer() for c in instanciadas if c not in inteiras[c.library]
                 for ob in c.all_objects}
    for ob in bpy.data.objects:
        k = ob.as_pointer()
        if (ob.library and len(inteiras.get(ob.library, ())) == 1
                and k not in mapa and k not in de_outras):
            mapa[k] = "Ignorar", ob.name, ""
    return mapa


def decidir(orig, malha, dim):
    """(tipo, nome) de um objeto solto."""
    nome, tipo = sem_sitio(orig.name), marca(orig)
    materiais = " ".join(m.name for m in malha.materials if m).upper()
    if not tipo:
        if ficheiro(orig) in FICHEIROS_INTEIROS:
            return "Comprar", FICHEIROS_INTEIROS[ficheiro(orig)]
        for padrao, junto in JUNTAR:
            if re.match(padrao, nome, re.I):
                return "Comprar", junto
        if re.match(IGNORAR, nome, re.I):
            return "Ignorar", nome
    if tipo in ("", "Ferragem"):
        peca = ferragem(orig.name)
        if orig.data and (not peca or not re.search(r"\d", peca)):
            # sem medida no objeto: talvez a malha a tenha ("Íman 6x3")
            outra = ferragem(orig.data.name)
            if outra and (tipo or peca) and re.search(r"\d", outra):
                peca = outra
        if peca or tipo:
            return "Ferragem", com_medida(peca or limpar(nome), dim)
    if not tipo and not re.match(COMPRAR, nome, re.I) and re.match(COMPRAR, orig.data.name, re.I):
        return "Comprar", sem_sitio(orig.data.name)
    if re.match("correia", nome, re.I) and tipo in ("", "Comprar"):
        return "Comprar", f"Correia GT2 6 mm x{comprimento_gt2(malha):.0f}"
    if tipo == "Comprar" or not tipo and re.match(COMPRAR, nome, re.I):
        return "Comprar", nome_comprado(nome, dim)
    if not tipo:
        tipo = ("Imprimir" if re.search("PEÇAS? IMPRESSA", materiais)
                else "?" if re.match(r"(plane|cube|cylinder|circle|mesh)\b", nome, re.I)
                else "Chapa" if "METALIC" in materiais else "?")
    return tipo, nome


def aviso(tipo, peca, medidas, espelhadas):
    """O que não bate certo entre o nome e a malha, ou convém saber."""
    notas = []
    if tipo == "Imprimir" and espelhadas:
        notas.append(f"{espelhadas} em espelho")
    if tipo == "Ferragem":
        if len(medidas) > 1:
            notas.append("mesmo nome, medidas diferentes")
        if re.match(r"mola\b", peca, re.I):
            notas.append("comprimento já montada")
        m = MEDIDA.search(peca)
        if m and re.match(FERRAGENS[0], peca, re.I):
            d, comp = (float(m.group(i).replace(",", ".")) for i in (2, 3))
            # a malha mede o comprimento, mais a cabeça quando não é de embeber
            if any(not comp - 0.5 <= t[-1] <= comp + d + 0.6 for t in medidas):
                notas.append("comprimento diferente do nome")
    return "; ".join(notas)


def grupo_de(inst):
    """Nome do grupo, ou None se for para deixar de fora."""
    topo = (inst.parent if inst.is_instance and inst.parent else inst.object).original
    colecoes = [c.name for c in topo.users_collection]
    if marca(topo) == "Ignorar":
        return None
    if not marca(topo) and any(re.search(FORA, n, re.I) for n in colecoes + [topo.name]):
        return None
    if marca(topo, "peca_grupo"):
        return marca(topo, "peca_grupo")
    if topo.type == 'EMPTY':
        return sem_sitio(topo.name)
    return colecoes[0] if colecoes else "Montagem"


def comum(nomes):
    """Nome para peças iguais com nomes diferentes: o princípio comum."""
    nomes = sorted(set(nomes))
    limpos = {limpar(n) for n in nomes}
    if len(nomes) == 1:
        return nomes[0]
    if len(limpos) == 1:
        return limpos.pop()
    fins = {limpar(n.split(" - ")[-1]) for n in nomes}
    if len(fins) == 1:
        return fins.pop()
    return " = ".join(nomes)


def contar(context):
    """Lista de dicionários: tipo, peca, quantidade, grupos, medidas, nota."""
    grafo = context.evaluated_depsgraph_get()
    grafo.update()
    unidades = context.scene.unit_settings
    escala = 1.0 if unidades.system == 'NONE' else unidades.scale_length * 1000

    # 1. o que há: por objeto, malha e grupo
    vistos, info = defaultdict(Counter), {}
    for inst in grafo.object_instances:
        ob = inst.object
        if not inst.show_self or ob.type != 'MESH' or not ob.data.vertices:
            continue  # malha vazia = objeto que só espalha instâncias
        grupo = grupo_de(inst)
        if grupo is None:
            continue
        orig = ob.original
        k = orig.as_pointer(), ob.data.as_pointer()
        espelho = inst.matrix_world.determinant() < 0
        vistos[k][grupo, espelho] += 1
        if k not in info:
            esc = inst.matrix_world.to_scale()
            cantos = ob.bound_box
            dim = tuple(sorted(round((max(c[i] for c in cantos) - min(c[i] for c in cantos))
                                     * abs(esc[i]) * escala, 1) for i in range(3)))
            info[k] = orig, len(ob.data.vertices), dim, ob.data

    # 2. um objeto que gera várias malhas é uma peça só: vale a maior
    maior = {}
    for k, (_, n, _, _) in info.items():
        if k[0] not in maior or n > info[maior[k[0]]][1]:
            maior[k[0]] = k

    # 3. objetos -> peças
    mapa = conjuntos()
    quantas = Counter(mapa[k[0]] for k in maior.values() if k[0] in mapa)
    soltas, juntas = {}, defaultdict(list)
    for k in maior.values():
        orig, _, dim, malha = info[k]
        junto = mapa.get(k[0])
        tipo, nome = junto[:2] if junto else decidir(orig, malha, dim)
        if junto and tipo in ("Comprar", "Ferragem") and quantas[junto] == 1:
            # rolamentos, ímanes e porcas são ferragens, mesmo marcados "Comprar"
            peca = ferragem(nome)
            if peca:
                tipo, nome = "Ferragem", com_medida(peca, dim)
            elif re.match("correia", nome, re.I):
                nome = f"Correia GT2 6 mm x{comprimento_gt2(malha):.0f}"
            elif tipo == "Comprar" and re.match(r"guia [xyz]\b", nome, re.I):
                nome = nome_comprado(nome, dim)
        if tipo == "Ignorar":
            continue
        if junto or nome in {n for _, n in JUNTAR}:
            texto = junto[2] if junto else ""
            if not texto and nome.startswith("Correia GT2"):
                texto = "comprimento " + nome.split("x")[-1]
            juntas[junto or (tipo, nome), tipo, nome].append((vistos[k], dim, texto))
            continue
        # ferragens e compras: o nome chega; o resto junta-se pela malha igual
        if tipo in ("Ferragem", "Comprar"):
            chave = tipo, nome
        else:
            chave = tipo, orig.data.as_pointer(), dim
            for c in soltas:  # a mesma malha rodada pode medir umas décimas a mais
                if c[:2] == chave[:2] and all(abs(a - b) < 0.5 for a, b in zip(c[2], dim)):
                    chave = c
        p = soltas.setdefault(chave, {"tipo": tipo, "nomes": [], "medidas": set(),
                                      "n": Counter(), "texto": ""})
        p["texto"] = p["texto"] or marca(orig, "peca_medida")
        if nome.startswith("Correia GT2"):
            p["texto"] = "comprimento " + nome.split("x")[-1]
        p["nomes"].append(nome)
        p["medidas"].add(dim)
        p["n"].update(vistos[k])
    pecas = list(soltas.values())
    for (_, tipo, nome), membros in juntas.items():
        # cada peça tem todas as malhas: quantas há é o mínimo entre elas
        n = Counter()
        if len(membros) == 1:
            n.update(membros[0][0])
            membros_grupos = []
        else:
            membros_grupos = membros
        for grupo in {g for c, *_ in membros_grupos for g, _ in c}:
            totais = [sum(v for (g, _), v in c.items() if g == grupo) for c, *_ in membros]
            n[grupo, False] = min(t for t in totais if t)
        pecas.append({"tipo": tipo, "nomes": [nome], "n": n, "texto": membros[0][2],
                      "medidas": {membros[0][1]} if len(membros) == 1 else set()})

    # a mesma compra ou ferragem por dois caminhos (instância e Geometry Nodes)
    unicas = {}
    for i, p in enumerate(pecas):
        k = (p["tipo"], comum(p["nomes"])) if p["tipo"] in ("Comprar", "Ferragem") else i
        if k in unicas:
            unicas[k]["n"].update(p["n"])
            unicas[k]["medidas"] |= p["medidas"]
        else:
            unicas[k] = p

    linhas = []
    for p in unicas.values():
        nome = comum(p["nomes"])
        grupos = Counter()
        for (g, _), v in p["n"].items():
            grupos[g] += v
        varias = p["tipo"] == "Ferragem" and len(p["medidas"]) > 1
        medidas = () if varias else max(p["medidas"], default=())
        linhas.append({
            "tipo": p["tipo"], "peca": nome, "quantidade": sum(grupos.values()),
            "grupos": dict(sorted(grupos.items())),
            "medidas": p.get("texto") or " x ".join(f"{d:g}".replace(".", ",") for d in reversed(medidas)),
            "nota": aviso(p["tipo"], nome, p["medidas"],
                          sum(v for (_, e), v in p["n"].items() if e))})

    def ordem(l):
        nome = l["peca"]
        familia = next((i for i, p in enumerate(FERRAGENS) if re.match(p, nome, re.I)), 99)
        numeros = [float(n.replace(",", ".")) for n in re.findall(r"\d+(?:[.,]\d+)?", nome)]
        if l["tipo"] != "Ferragem":
            return ORDEM.index(l["tipo"]), 0, min(l["grupos"]).lower(), [], nome.lower()
        return ORDEM.index(l["tipo"]), familia, re.split(r"\d", nome)[0], numeros, nome

    return sorted(linhas, key=ordem)


def fora_da_conta(context):
    """(grupos escondidos à mão, opções desligadas pela coleção)."""
    ligadas, desligadas = set(), set()

    def ver(lc, ativa):
        ativa = ativa and not (lc.exclude or lc.hide_viewport or lc.collection.hide_viewport)
        (ligadas if ativa else desligadas).update(lc.collection.objects)
        for filha in lc.children:
            ver(filha, ativa)

    ver(context.view_layer.layer_collection, True)

    def interessa(ob):
        nomes = [ob.name] + [c.name for c in ob.users_collection]
        return (ob.instance_type == 'COLLECTION' and marca(ob) != "Ignorar"
                and not any(re.search(FORA, n, re.I) for n in nomes))

    mao = [ob.name for ob in ligadas if interessa(ob) and (ob.hide_viewport or ob.hide_get())]
    return sorted(mao), sorted(ob.name for ob in desligadas - ligadas if interessa(ob))


def por_grupo(linhas):
    """Uma linha por peça em cada grupo."""
    r = [dict(l, quantidade=n, grupos={g: n}) for l in linhas for g, n in l["grupos"].items()]
    return sorted(r, key=lambda l: min(l["grupos"]).lower())  # mantém a ordem dentro do grupo


def onde(l):
    g = l["grupos"]
    return next(iter(g)) if len(g) == 1 else ", ".join(f"{n} ({q})" for n, q in g.items())


def resumo(linhas):
    totais = Counter()
    for l in linhas:
        totais[l["tipo"]] += l["quantidade"]
    return [f"{TIPOS[t]}: {totais[t]}" for t in ORDEM if totais[t]]


def escrever_csv(linhas, caminho, fora=((), ())):
    """CSV para o Excel em português: ponto e vírgula, UTF-8 com BOM."""
    with open(caminho, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Tipo", "Peça", "Quantidade", "Grupo", "Medidas (mm)", "Nota"])
        for l in linhas:
            w.writerow([TIPOS[l["tipo"]], l["peca"], l["quantidade"], onde(l),
                        l["medidas"], l["nota"]])
        for nomes, nota in zip(fora, ("escondido à mão", "opção desligada")):
            for nome in nomes:
                w.writerow(["Fora da conta", "", "", nome, "", nota])


def exportar(linhas):
    """Grava dois CSV ao lado do .blend: lista total e lista por grupo.
    Se o Excel tiver um deles aberto, usa outro nome."""
    blend = bpy.data.filepath
    pasta = os.path.dirname(blend) if blend else os.path.expanduser("~")
    nome = os.path.splitext(os.path.basename(blend))[0] or "sem_nome"
    feitos = []
    for parte, dados in (("pecas", linhas), ("pecas_por_grupo", por_grupo(linhas))):
        for sufixo in ("", "_2", "_3", "_4"):
            caminho = os.path.join(pasta, f"{nome}_{parte}{sufixo}.csv")
            try:
                escrever_csv(dados, caminho, _fora)
                feitos.append(caminho)
                break
            except PermissionError:
                continue
        else:
            raise PermissionError(f"Não consigo gravar em {pasta}")
    return feitos


def encher(wm, linhas):
    wm.pecas.clear()
    for l in linhas:
        it = wm.pecas.add()
        it.name, it.quantidade, it.tipo = l["peca"], l["quantidade"], l["tipo"]
        it.onde, it.nota, it.medidas = onde(l), l["nota"], l["medidas"]
    wm.pecas_indice = 0


_linhas, _fora = [], ([], [])


def mudar_vista(self, context):
    encher(self, por_grupo(_linhas) if self.pecas_por_grupo else _linhas)


def atualizar(context):
    global _linhas, _fora
    _linhas, _fora = contar(context), fora_da_conta(context)
    mudar_vista(context.window_manager, context)
    return _linhas


class PecaItem(bpy.types.PropertyGroup):
    quantidade: bpy.props.IntProperty()
    tipo: bpy.props.StringProperty()
    onde: bpy.props.StringProperty()
    nota: bpy.props.StringProperty()
    medidas: bpy.props.StringProperty()


def colunas(layout):
    s = layout.split(factor=0.08)
    a = s.column()
    s = s.split(factor=0.55)
    b = s.column()
    s = s.split(factor=0.36)
    return a, b, s.column(), s.column()


class PECAS_UL_tabela(bpy.types.UIList):
    def draw_item(self, context, layout, data, item, icon, active_data, active_prop, index):
        a, b, c, d = colunas(layout)
        a.label(text=str(item.quantidade))
        b.label(text=item.name, icon='ERROR' if item.nota else 'NONE')
        c.label(text=TIPOS.get(item.tipo, item.tipo))
        d.label(text=item.onde)

    def filter_items(self, context, data, prop):
        itens = getattr(data, prop)
        texto = self.filter_name.lower()
        tipo = data.pecas_tipo
        return [self.bitflag_filter_item
                if (tipo == 'TUDO' or i.tipo == tipo) and texto in (i.name + i.onde).lower()
                else 0 for i in itens], []


def desenhar_fora(layout):
    if _fora[0]:
        col = layout.box().column(align=True)
        col.label(text="Escondidos à mão, fora da conta:", icon='ERROR')
        for i in range(0, len(_fora[0]), 4):
            col.label(text=", ".join(_fora[0][i:i + 4]))


def desenhar(layout, wm, linhas):
    desenhar_fora(layout)
    layout.row(align=True).prop(wm, "pecas_tipo", expand=True)
    layout.prop(wm, "pecas_por_grupo")
    for coluna, titulo in zip(colunas(layout), ("Qtd.", "Peça", "Tipo", "Grupo")):
        coluna.label(text=titulo)
    layout.template_list("PECAS_UL_tabela", "", wm, "pecas", wm, "pecas_indice", rows=linhas)
    if 0 <= wm.pecas_indice < len(wm.pecas):
        it = wm.pecas[wm.pecas_indice]
        col = layout.column(align=True)
        col.label(text=it.name + (f"  ({it.medidas} mm)" if it.medidas else ""))
        for sitio in it.onde.split(", "):
            col.label(text=sitio, icon='OBJECT_DATA')
        if it.nota:
            col.label(text=it.nota, icon='ERROR')
    layout.label(text="   ".join(resumo(_linhas)))
    if _fora[1]:
        layout.label(text=f"Opções desligadas, fora da conta: {len(_fora[1])} (ver no CSV)")


class PECAS_OT_contar(bpy.types.Operator):
    """Conta as peças visíveis e grava logo os CSV ao lado do .blend"""
    bl_idname = "pecas.contar"
    bl_label = "Contar e exportar CSV"

    def execute(self, context):
        linhas = atualizar(context)
        wm = context.window_manager
        try:
            caminhos = exportar(linhas)
        except OSError as e:
            wm.pecas_csv = ""
            self.report({'WARNING'}, f"Tabela feita, mas o CSV não foi gravado: {e}")
            return {'FINISHED'}
        wm.pecas_csv = caminhos[0]
        if _fora[0]:
            self.report({'WARNING'}, "Fora da conta, por estarem escondidos: " + ", ".join(_fora[0]))
        self.report({'INFO'}, f"{', '.join(resumo(linhas))}. CSV: {caminhos[0]}")
        return {'FINISHED'}


class PECAS_OT_janela(bpy.types.Operator):
    """Conta, grava os CSV e mostra a tabela numa janela"""
    bl_idname = "pecas.janela"
    bl_label = "Lista de peças"

    def invoke(self, context, event):
        bpy.ops.pecas.contar()
        return context.window_manager.invoke_props_dialog(self, width=820)

    def draw(self, context):
        wm = context.window_manager
        desenhar(self.layout, wm, 20)
        if wm.pecas_csv:
            self.layout.label(text=wm.pecas_csv, icon='FILE_TICK')

    def execute(self, context):
        return {'FINISHED'}


class PECAS_PT_painel(bpy.types.Panel):
    bl_label = "Lista de peças"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Peças"

    def draw(self, context):
        wm = context.window_manager
        col = self.layout.column(align=True)
        col.operator("pecas.janela", text="Abrir a lista numa janela", icon='WINDOW')
        col.operator("pecas.contar", icon='FILE_REFRESH')
        self.layout.prop(context.scene, "pecas_ao_gravar")
        desenhar_fora(self.layout)
        for texto in resumo(_linhas):
            self.layout.label(text=texto)
        if wm.pecas_csv:
            self.layout.label(text=os.path.basename(wm.pecas_csv), icon='FILE_TICK')


@persistent
def ao_gravar_pecas(*_):
    if bpy.context.scene and bpy.context.scene.pecas_ao_gravar:
        try:
            bpy.context.window_manager.pecas_csv = exportar(atualizar(bpy.context))[0]
        except Exception:  # nunca estragar a gravação do .blend
            traceback.print_exc()


CLASSES = (PecaItem, PECAS_UL_tabela, PECAS_OT_contar, PECAS_OT_janela, PECAS_PT_painel)
PROPS = ("pecas", "pecas_indice", "pecas_csv", "pecas_tipo", "pecas_por_grupo")


def register():
    for c in CLASSES:
        bpy.utils.register_class(c)
    WM = bpy.types.WindowManager
    WM.pecas = bpy.props.CollectionProperty(type=PecaItem)
    WM.pecas_indice = bpy.props.IntProperty(name="Peça", description="Clicar para ver onde está")
    WM.pecas_csv = bpy.props.StringProperty()
    WM.pecas_tipo = bpy.props.EnumProperty(
        name="Mostrar", items=[('TUDO', "Tudo", "")] + [(t, n, "") for t, n in TIPOS.items()])
    WM.pecas_por_grupo = bpy.props.BoolProperty(
        name="Separar por grupo", update=mudar_vista,
        description="Uma linha por peça em cada grupo, em vez do total da máquina")
    bpy.types.Scene.pecas_ao_gravar = bpy.props.BoolProperty(
        name="Atualizar o CSV ao gravar",
        description="Volta a contar e a gravar os CSV sempre que o .blend é gravado")
    bpy.app.handlers.save_post.append(ao_gravar_pecas)


def unregister():
    for h in [h for h in bpy.app.handlers.save_post if h.__name__ == "ao_gravar_pecas"]:
        bpy.app.handlers.save_post.remove(h)
    del bpy.types.Scene.pecas_ao_gravar
    for p in PROPS:
        delattr(bpy.types.WindowManager, p)
    for c in reversed(CLASSES):
        bpy.utils.unregister_class(c)


if __name__ == "__main__":
    try:
        unregister()
    except Exception:
        pass
    register()
