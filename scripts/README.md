# Scripts do Blender

Usados uma vez no `blender/eixo_x_extrusor.blend`. O resultado já está gravado nesse ficheiro, por isso não é preciso voltar a corrê-los. Cada um para sem gravar se o trabalho já estiver feito.

| Ficheiro | O que faz |
|---|---|
| `corrigir_materiais.py` | Põe o material `PEÇAS IMPRESSAS` no corpo e na tampa do extrusor, no `x_end_motor` e no `x_end_idler` |
| `colocar_turbina.py` | Junta a turbina ao extrusor e mede as colisões |
| `virar_turbina.py` | Vira a turbina com a hélice para baixo e centra a saída na conduta |
| `turbina.stl` | `Extruder-Blower-50x50` da [Prusa i3 Hephestos da bq](https://github.com/bq/prusa-i3-hephestos), CC BY-SA 4.0 |

Para correr: `blender -b blender/eixo_x_extrusor.blend --python scripts/nome.py`

## Animação do home

`animar_home.py` corre com a `P3Steel_montagem.blend` aberta, no separador Scripting. Anima o home completo, com a sonda a ser apanhada e largada. Para tirar a animação, põe `TIRAR = True` numa linha antes de `TIRAR = globals()...` e corre outra vez: tudo volta à posição de acoplar.

## Filetes nos furos Bossard

`filetes_bossard.py` põe um filete de 1 mm na boca de cada furo de 2 mm onde um Bossard rosca no plástico. Já foi corrido: cada peça tem o modificador `Filetes Bossard`, com a posição dos furos nas entradas. Se um furo mudar de sítio, muda também a entrada dele. Para refazer tudo: `python scripts/filetes_bossard.py blender`.

## Correia do Y

`correia_y_mesa.py` fez a correia do Y que acompanha a mesa. Já foi corrido. Na montagem basta mover `EIXO Y - MESA (anda no Y)`: as pontas presas andam com a mesa e o rolo e a polia rodam.

## Ventiladores, fusos e suportes das fontes

Já foram corridos, por esta ordem, e ficam aqui como registo: `furos_ventiladores.py` (furos de 2 mm e parafusos Bossard dos dois ventiladores), `tampa_rasgos.py` (passa-fios da tampa dos 230 V), `suportes_e_fusos.py` (fuso único na biblioteca e moldura da Anet a partir dos furos da fonte), `separar_suportes.py` (suportes das fontes em ficheiros próprios) e `fuso_face_plana.py` (face de fora do fuso toda plana).

## Pontas do X

`acertar_pontas_x.py` fez o batente do rolamento e o anel de 6 mm da porca T8. Já foi corrido.

## Lista de peças

`lista_pecas.py` é um add-on do Blender. Conta as peças e as ferragens visíveis na montagem, pelos nomes, e grava duas tabelas em CSV ao lado dela. Instala-se em Preferences > Add-ons > Install from Disk e aparece no separador `Peças` da vista 3D (tecla N).

`biblioteca_ferragens.py` pôs na `biblioteca.blend` as ferragens que faltavam, com a designação no nome. Já foi corrido.

## Separação por peças

`separar_pecas.py` separou a estrutura, os suportes das fontes e a tampa em peças. `comparar_submontagens.py antes.blend depois.blend` diz se tudo ficou igual e no mesmo sítio. Os scripts dos outros grupos estão em `separacao/`.
- `curvas_lisas/`: aumentar a resolução das curvas das peças e verificar a regra de 16 vértices por quadrante. Não correr `subir_resolucao.py` nas propostas escondidas dos fins de curso: estraga-as.
