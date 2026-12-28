# Licenças das peças do `P3STEEL.blend`

O ficheiro junta peças de vários projetos. **Cada peça mantém a licença do seu autor** e não há uma licença única para o ficheiro. Levantamento feito a 28 de dezembro de 2026, a partir dos nomes e das malhas no ficheiro, das ligações guardadas no texto `Links` dentro dele e das páginas de origem.

As páginas do Thingiverse não indicam a versão das licenças Creative Commons, por isso aqui também não se indica.

## Origem confirmada

Pelo nome exato do ficheiro publicado, pela comparação da malha ou pela ligação guardada no texto `Links`.

| Peças | Origem | Autor | Licença |
|---|---|---|---|
| Chapas do chassis (`PRINCIPAL_*`, `frente_*`) | [P3Steel](https://www.thingiverse.com/thing:157303), com o DXF da [página do RepRap](https://reprap.org/wiki/P3Steel). Versão exata por identificar | irobri, a partir da Prusa i3 redesenhada por twelvepro | CC BY-NC no Thingiverse, CC BY-NC-SA na página do RepRap (ver notas) |
| `P3Steel_Rod_Clamp` | [P3Steel Y Smooth Rod Clamp](https://www.thingiverse.com/thing:1089909) | Jayuk | CC BY |
| `Y-axis_belt_tensioner_v1_0` | [P3steel 2.x Y-axis belt tensioner](https://www.thingiverse.com/thing:1031592) | toolson | CC BY-NC |
| `cable_guide_back_a`, `cable_guide_back_b`, `extruder_body`, `extruder_cover`, `extruder_idler`, `filament_sensor_cover`, `filament_sensor_lever`, `hotend_collet_clip`, `nozzle_fan_duct`, `ptfe_cutter_50mm_60deg`, `x_carriage_back`, `x_end_idler`, `x_end_idler_tensioner`, `x_end_motor` | [BearExxa](https://www.thingiverse.com/thing:4362586) 1.0.0 ([GitHub](https://github.com/gregsaun/bear_extruder_and_x_axis)). As peças `x_end_*` têm cortes feitos neste projeto | Grégoire Saunier | GPL 3.0 ([texto](../firmware/LICENSE)) |
| Peças com `DissEd` no nome | [thing:3510052](https://www.thingiverse.com/thing:3510052). `Extruder_Body_DissEd_S` foi alterada neste projeto | drodfro | CC BY-NC-SA |

## Origem provável

| Peças | Origem provável | Licença dessa origem |
|---|---|---|
| `x-carriage-back` | [Original Prusa i3 MK3S](https://github.com/prusa3d/Original-Prusa-i3), da Prusa Research. As dimensões coincidem, a malha não | GPL 2.0 |
| `Fan_Shroud_Prusa` | [thing:3510052](https://www.thingiverse.com/thing:3510052), de drodfro, ou Prusa Research | CC BY-NC-SA ou GPL 2.0 |
| `TFT35 E3 V3.0 Model`, `path46` (placa SKR E3-DIP) | BIGTREETECH, importados dos ficheiros do fabricante | Não encontrada |

O texto `Links` refere também o [P3Steel Y Motor Spacer](https://www.thingiverse.com/thing:525851), de Psych0o, CC BY-SA. Não foi encontrada no ficheiro uma peça com esse nome.

## Por identificar

Sem origem confirmada, não se pode assumir que haja autorização para as reutilizar.

- `Igus_Clamprepaired`. É parecida com suportes de rolamentos igus para a P3Steel publicados no Thingiverse, mas nenhum dos ficheiros vistos tem este nome.
- `rh_back` e `rh_front_quarter_inch_bsp_fitting`
- `P3STEEL-Frame_Fonte` e `frame_fonte_fusos`
- `Hotend*`, `fan` e `pOWER_BUK_lm2596 dcdc`

## O que isto implica

- **Uso comercial:** o ficheiro completo não pode ser usado comercialmente, porque inclui peças com licenças não comerciais (NC).
- **Conflito entre licenças:** a GPL não aceita a restrição "não comercial" das licenças NC. Se o conjunto for considerado uma só obra derivada, não há uma licença que cumpra as duas. Uma forma de reduzir o problema é guardar as peças GPL e as peças NC em ficheiros separados.
- **P3Steel:** as duas páginas indicam licenças diferentes. A do RepRap defende ainda que a P3Steel, por derivar da Prusa i3 (GPL 3.0), devia continuar em GPL. A questão não está resolvida entre os autores.

Este levantamento não é um parecer jurídico.
