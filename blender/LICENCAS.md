# Licenças das peças do modelo

O modelo junta peças de vários projetos. **Cada peça mantém a licença do seu autor** e não há uma licença única para o conjunto. Levantamento feito a 28 de dezembro de 2026, a partir dos nomes e das malhas, das ligações guardadas no texto `Anexo` (antes `Links`) e das páginas de origem.

As tabelas usam os nomes do ficheiro antigo, `P3STEEL.blend`. A correspondência com os nomes atuais está no fim, e o nome antigo também está guardado em cada objeto, na propriedade `nome_original`.

As páginas do Thingiverse não indicam a versão das licenças Creative Commons, por isso aqui também não se indica.

## Origem confirmada

Pelo nome exato do ficheiro publicado, pela comparação da malha ou pela ligação guardada no texto `Links`.

| Peças | Origem | Autor | Licença |
|---|---|---|---|
| Chapas do chassis (`PRINCIPAL_*`, `frente_*`) | [P3Steel](https://www.thingiverse.com/thing:157303), com o DXF da [página do RepRap](https://reprap.org/wiki/P3Steel). Versão exata por identificar | irobri, a partir da Prusa i3 redesenhada por twelvepro | CC BY-NC no Thingiverse, CC BY-NC-SA na página do RepRap (ver notas) |
| `P3Steel_Rod_Clamp` | [P3Steel Y Smooth Rod Clamp](https://www.thingiverse.com/thing:1089909) | Jayuk | CC BY |
| `Y-axis_belt_tensioner_v1_0` | [P3steel 2.x Y-axis belt tensioner](https://www.thingiverse.com/thing:1031592) | toolson. Alterada aqui em Geometry Nodes (insertos, reforços e posição) | CC BY-NC |
| `cable_guide_back_a`, `cable_guide_back_b`, `extruder_body`, `extruder_cover`, `extruder_idler`, `filament_sensor_cover`, `filament_sensor_lever`, `hotend_collet_clip`, `nozzle_fan_duct`, `ptfe_cutter_50mm_60deg`, `x_carriage_back`, `x_end_idler`, `x_end_idler_tensioner`, `x_end_motor` | [BearExxa](https://www.thingiverse.com/thing:4362586) 1.0.0 ([GitHub](https://github.com/gregsaun/bear_extruder_and_x_axis)). As peças `x_end_motor` e `x_end_idler` à vista são as da versão MK2.5S, copiadas e adaptadas neste projeto em Geometry Nodes; as `(anterior)` são os originais com cortes, e as `(de raiz)` foram desenhadas de novo a partir das medidas deles | Grégoire Saunier | GPL 3.0 ([texto](../firmware/LICENSE)) |
| Peças com `DissEd` no nome | [thing:3510052](https://www.thingiverse.com/thing:3510052). `Extruder_Body_DissEd_S` foi alterada neste projeto | drodfro | CC BY-NC-SA |

## Origem provável

| Peças | Origem provável | Licença dessa origem |
|---|---|---|
| `x-carriage-back` | [Original Prusa i3 MK3S](https://github.com/prusa3d/Original-Prusa-i3), da Prusa Research. As dimensões coincidem, a malha não | GPL 2.0 |
| `Fan_Shroud_Prusa` | [thing:3510052](https://www.thingiverse.com/thing:3510052), de drodfro, ou Prusa Research | CC BY-NC-SA ou GPL 2.0 |
| `TFT35 E3 V3.0 Model`, `path46` (placa SKR E3-DIP) | BIGTREETECH, importados dos ficheiros do fabricante | Não encontrada |

O texto `Links` refere também o [P3Steel Y Motor Spacer](https://www.thingiverse.com/thing:525851), de Psych0o, CC BY-SA. Corresponde provavelmente ao `Espaçador do motor Y - antigo`, em `eixo_y.blend` (objeto `Plane` no ficheiro original), que está escondido e já não é usado; por confirmar. O `Espaçador do motor Y` em uso é desenho próprio.

## Acrescentado em dezembro de 2026

| Peças | Origem | Licença |
|---|---|---|
| `P3Steel - Esquadro diagonal direito` e `esquerdo` | Desenho de corte da P3Steel V2.0 de irobri, em [jbabio/P3Steel](https://github.com/jbabio/P3Steel) | A da P3Steel (ver notas) |
| `NEMA 17 42BYGHW811 - X`, `Y`, `Z` e `NEMA 17 Bondtech 25 mm - Extrusor` | Motor da [Prusa i3 Hephestos da bq](https://github.com/bq/prusa-i3-hephestos), simplificado. O do extrusor foi encurtado para 25 mm | CC BY-SA 4.0 |
| `BQ Hephestos - Turbina 50x50x15` (e `scripts/turbina.stl`) | Peça `Extruder-Blower-50x50` da [Prusa i3 Hephestos da bq](https://github.com/bq/prusa-i3-hephestos) | CC BY-SA 4.0 |
| `Bear - Carro X`, `Bear - Traseira do carro X` (as duas versões), `Bear - Guia de cabos A` e `B` | [bear_extruder_and_x_axis](https://github.com/gregsaun/bear_extruder_and_x_axis), de Grégoire Saunier. O carro é o `bondtech_mosquito_x_carriage_mk3s`, adaptado ao corpo DissEd em Geometry Nodes | GPL 3.0 |
| Interior do extrusor (`extrusor/bondtech_interior.blend`) | [BondtechAB/Bondtech_Prusa_i3](https://github.com/BondtechAB/Bondtech_Prusa_i3), espelhado | GPL 3.0 |
| Placas (`eletronica/ramps_1.4.blend` e `skr_e3_dip.blend`) | Ver [`eletronica/README.md`](eletronica/README.md) | Uma por peça, nesse ficheiro |
| `fonte_anet_a8_12v.blend` | Desenho próprio. Medidas da caixa do [NopSCADlib](https://github.com/nophead/NopSCADlib), medidas das chapas e dos furos do modelo [50467 do MyMiniFactory](https://www.myminifactory.com/object/50467), sem incluir a malha dele | Por escolher |
| `fonte_meanwell_lpv60_24v.blend` | Desenho próprio, pela ficha técnica da Mean Well | Referências em [`eletronica/README.md`](eletronica/README.md) |
| `fonte_lemlux_st60_24v.blend` | Desenho próprio, pelas medidas e fotos da Mauser | Referências em [`eletronica/README.md`](eletronica/README.md) |
| `fonte_meanwell_lrs350_24v.blend` | Desenho próprio, pela ficha técnica da Mean Well e fotos da fonte | Referências em [`eletronica/README.md`](eletronica/README.md) |
| `mks_gen_v1.4.blend` | Ficheiros da [Makerbase](https://github.com/makerbase-mks/MKS-GEN) e modelos do KiCad | Makerbase: não indicada. KiCad: CC BY-SA 4.0, com a exceção do KiCad |
| `hdri/forest.exr` (luz da montagem) | [Ninomaru Teien](https://polyhaven.com/a/ninomaru_teien), de Greg Zaal, Poly Haven, na versão que vem com o Blender | CC0 |
| `Acoplador 5x8 - Z esquerdo` e `direito`, em `eixo_z.blend` | [Flexible Helical Beam Coupling 5x8 mm D19 L25](https://grabcad.com/library/flexible-helical-beam-coupling-5x8-mm-d19-l25-step-stl-1), de mikaillbayramm, GrabCAD, publicado a 2026-12-23 e descarregado a 2026-12-29. Malha tirada do STEP; só mudaram a posição e o material | Sem licença própria. [Regras do GrabCAD](https://help.grabcad.com/article/246-how-can-models-be-used-and-shared): uso público não comercial com crédito e ligação |
| `correias.blend` (correias, polias e rolos tensores GT2) | Desenho próprio, com medidas de catálogo do perfil GT2 | Por escolher |
| `cama_mk2b.blend` | Placa lida de `MK2B.PcbDoc`, em [asensar/OpenElectronics](https://github.com/asensar/OpenElectronics/tree/master/PCBHeatedBedMK2B), desenho de Josef Prusa e Reprapdiscount conforme a serigrafia. Vidro, molas e fixação são desenho próprio | GPL 2.0 (a placa) |
| `mosfet_cama.blend` | Desenho próprio, pela foto e medidas da placa do projeto | Por escolher |
| `caixa_mks.blend` | Feito neste projeto, em Geometry Nodes. As medidas da saída dos cabos seguem o `Einsy-base.scad` da Prusa MK3 (GPL 3.0), sem usar a malha nem o código. A letra da versão é a DejaVu Sans Bold, incluída no ficheiro ([licença livre própria](https://dejavu-fonts.github.io/License.html)) | Por escolher |
| `tampa_230v.blend` | Feito neste projeto. O furo do parafuso na fonte da Anet segue o modelo [50467 do MyMiniFactory](https://www.myminifactory.com/object/50467), sem usar a malha | Por escolher |
| `tomada_iec_c14_011-3635.blend` | Desenho próprio, pelo desenho cotado e fotos da Mauser | Referências em [`eletronica/README.md`](eletronica/README.md) |
| `Suporte impresso do rolo Y`, em `eixo_y.blend` | Feito neste projeto, em Geometry Nodes | Por escolher |
| `fins_de_curso.blend`: clipe e suportes | Feitos neste projeto, em Geometry Nodes | Por escolher |
| Placa vermelha, em `fins_de_curso.blend`, `fim_de_curso_z.blend` e `doca_klicky.blend` | Medidas do modelo da [Prusa i3 Hephestos da bq](https://github.com/bq/prusa-i3-hephestos) | CC BY-SA 4.0 |
| Suporte, em `fim_de_curso_z.blend` | Feito neste projeto, em Geometry Nodes | Por escolher |
| `klicky_sonda.blend` e `doca_klicky.blend` | Desenho próprio, com a ideia do [Klicky Probe](https://github.com/jlas1/Klicky-Probe), de jlas1 | Por escolher |
| Microinterruptor, em `klicky_sonda.blend` | `microswitch-ESS05-EGE.step`, da [FreeCAD-library](https://github.com/FreeCAD/FreeCAD-library), sem a alavanca | CC BY 3.0 |
| `Espaçador do motor Y` | Feito neste projeto, em Geometry Nodes | Por escolher |
| `Área real do bico` e `Contorno do vidro`, em `cama_mk2b.blend` | Feito neste projeto, em Geometry Nodes | Por escolher |
| `Suporte da fonte LRS-350`, `Fuso do rasgo` e `Calço do rasgo` | Feitos neste projeto, em Geometry Nodes | Por escolher |
| Parafusos, porcas, anilhas, insertos, varões T8, porcas T8, rolamentos e guias | Feitos neste projeto, em Geometry Nodes. O parafuso 3x12 para plástico segue o [Bossard ecosyn plast BN 2043](https://www.bossard.com/us-en/eshop/direct-assembly-screws-for-plastics/ecosyn-plast/p/2043/) | Por escolher |

## Por identificar

Sem origem confirmada, não se pode assumir que haja autorização para as reutilizar.

- `Suporte plástico LM8UU Y` (era `Igus_Clamprepaired`), em `eixo_y.blend`: feita por Ricardo, base por confirmar. Alterada aqui em Geometry Nodes (insertos em vez das porcas, filetes). É parecida com suportes de rolamentos igus para a P3Steel publicados no Thingiverse, mas nenhum dos ficheiros vistos tem o nome antigo.
- `rh_back` e `rh_front_quarter_inch_bsp_fitting`
- `P3STEEL-Frame_Fonte` e `frame_fonte_fusos`. Alteradas aqui em Geometry Nodes (furos, escareado, aba e largura da moldura). O suporte que está à vista é uma moldura nova, feita em Geometry Nodes a partir dos furos da fonte; a malha original fica guardada
- `Hotend*` e `fan`

## O que isto implica

- **Uso comercial:** o conjunto não pode ser usado comercialmente, porque inclui peças com licenças não comerciais (NC).
- **Conflito entre licenças:** a GPL não aceita a restrição "não comercial" das licenças NC. Se o conjunto for considerado uma só obra derivada, não há uma licença que cumpra as duas. Uma forma de reduzir o problema é guardar as peças GPL e as peças NC em ficheiros separados.
- **P3Steel:** as duas páginas indicam licenças diferentes. A do RepRap defende ainda que a P3Steel, por derivar da Prusa i3 (GPL 3.0), devia continuar em GPL. A questão não está resolvida entre os autores.

## Nomes atuais

| Nome atual | Nome antigo |
|---|---|
| `BMG - Caixa frontal (rh_front 1-4 BSP)` | `rh_front_quarter_inch_bsp_fitting` |
| `BMG - Caixa traseira (rh_back)` | `rh_back` |
| `DissEd - Carro X` | `X_Carriege_DissEd_S` |
| `DissEd - Corpo do extrusor` | `Extruder_Body_DissEd_S` |
| `DissEd - Suporte da ventoinha` | `Fan_Holdert_DissEd_S` |
| `DissEd - Tampa do extrusor` | `Extruder_Cover_DissEd_S` |
| `Hotend - Conjunto` | `Hotend` |
| `Prusa - Conduta da ventoinha` | `Fan_Shroud_Prusa` |
| `Prusa - Traseira do carro X` | `x-carriage-back` |
| `Ventoinha 40x40x20 do hotend` | `fan` |
| `Suporte da polia Y direita` e `esquerda` | `PRINCIPAL_curve_.003` e `.004` |
| `Suporte LM8UU Y` (três) | `PRINCIPAL_curve_.020` e `.021` |
| `SKR E3-DIP V1.1` | `path46` |

Este levantamento não é um parecer jurídico.
