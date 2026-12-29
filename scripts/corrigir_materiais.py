# Poe "PECAS IMPRESSAS" na entrada Material dos 4 modificadores que tinham outro material.
import sys
import bpy

ALVOS = {
    "DissEd - Corpo do extrusor": "METALIC",
    "DissEd - Tampa do extrusor": "METALIC",
    "x_end_motor": "Material.001",
    "x_end_idler": "Material.001",
}
NOVO = "PEÇAS IMPRESSAS"


def entrada_material(obj):
    for mod in obj.modifiers:
        if mod.type != "NODES" or not mod.node_group:
            continue
        for item in mod.node_group.interface.items_tree:
            if (item.item_type == "SOCKET" and item.in_out == "INPUT"
                    and item.socket_type == "NodeSocketMaterial"):
                return getattr(mod.properties.inputs, item.identifier)
    return None


novo = next(m for m in bpy.data.materials if m.name == NOVO)
entradas = {}
for nome, antigo in ALVOS.items():
    obj = bpy.data.objects[nome]
    ent = entrada_material(obj)
    atual = ent.value.name if ent and ent.value else None
    if atual != antigo:
        print(f"PARADO: {nome} tem {atual}, esperava {antigo}. Nada foi gravado.")
        sys.exit(1)
    entradas[nome] = (obj, ent)

for obj, ent in entradas.values():
    ent.value = novo
    obj.update_tag()
bpy.context.view_layer.update()

dg = bpy.context.evaluated_depsgraph_get()
for nome, (obj, ent) in entradas.items():
    malha = obj.evaluated_get(dg).data
    usados = {malha.materials[p.material_index].name for p in malha.polygons}
    print(f"{nome}: entrada = {ent.value.name}, faces = {usados}")
    if usados != {NOVO}:
        print("PARADO: a malha final nao ficou certa. Nada foi gravado.")
        sys.exit(1)

bpy.ops.wm.save_mainfile()
print("GRAVADO:", bpy.data.filepath)
