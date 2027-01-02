# P3Steel Hephestos Maze Edition

Impressora 3D P3Steel, com a Prusa i3 Hephestos da BQ como ponto de partida.

## O que está em cada pasta

| Pasta | Conteúdo |
|---|---|
| `blender/` | O modelo da máquina, dividido em módulos. Abre-se `P3Steel_montagem.blend`; a lista está em [`blender/README.md`](blender/README.md). |
| `scripts/` | Scripts do Blender já usados no extrusor; ver [`scripts/README.md`](scripts/README.md). |
| `export/` | Os 3MF prontos a imprimir, para o OrcaSlicer, por máquina, com a lista e a posição na mesa. |
| `hephestos/` | Ficheiros originais da BQ (STL, STEP, FreeCAD, OpenSCAD), só com a licença acrescentada, para servirem de referência. |
| `config/` | A configuração do Marlin, com uma pasta por impressora: `ramps/` e `skr/`. A impressora escolhe-se em `impressora.h`. |
| `firmware/` | Marlin 2.1.3 completo. Lê a configuração da pasta `config/`. |

## Firmware

Há duas impressoras, e a configuração de cada uma está à parte do firmware:

| | RAMPS | SKR |
|---|---|---|
| Configuração | `config/ramps/` | `config/skr/` |
| Placa | RAMPS 1.4 (hotend, ventoinha e cama) com Arduino Mega 2560 | BIGTREETECH SKR E3-DIP V1.1, **modelo por confirmar** |
| Linha a ativar em `config/impressora.h` | `P3STEEL_RAMPS` | `P3STEEL_SKR` |
| Ambiente no PlatformIO | `mega2560` | `STM32F103RC_btt` |
| Ecrã | RepRapDiscount Smart Controller (2004) | TFT35 E3 por série, ou em modo 12864 |

Para compilar:

1. Em `config/impressora.h`, deixa ativa só a linha da impressora.
2. Abre a pasta `firmware/` no VS Code com a extensão PlatformIO.
3. Compila com o ambiente da tabela.

Não uses o Arduino IDE, porque não encontra a pasta `config/`.

As duas configurações partem do exemplo oficial do Marlin para a BQ Hephestos, com cama aquecida, drivers TMC2209 e EEPROM ligada. Com a EEPROM, passos/mm, PID e acelerações gravam-se com `M500`, sem recompilar.

**Estado:** a configuração da RAMPS já compilou sem erros. A da SKR ainda não foi compilada. Nenhuma foi testada numa máquina.

### Confirmar antes de ligar a máquina

Os restantes valores são os da Hephestos e não foram medidos nestas máquinas.

| Opção | Valor atual | O que confirmar |
|---|---|---|
| Drivers | `TMC2209_STANDALONE` | Drivers só encaixados, sem UART. A corrente regula-se no potenciómetro. |
| Micropassos | 1/16 | Os passos/mm contam com 1/16. No TMC2209 sem UART isso pede MS1 e MS2 ligados. Sem jumpers fica em 1/8. |
| `DEFAULT_AXIS_STEPS_PER_UNIT` | `80, 80, 400, 100.47` | O Z a 400 é para varão trapezoidal T8 com avanço de 8 mm por volta. Se o teu avançar 2 mm por volta, o valor é 1600. O extrusor tem de ser calibrado. |
| `INVERT_X_DIR`, `INVERT_Y_DIR`, `INVERT_Z_DIR`, `INVERT_E0_DIR` | os da Hephestos | Os TMC2209 costumam rodar ao contrário dos A4988. Testa cada eixo com a mão no botão de desligar. |
| `TEMP_SENSOR_0` e `TEMP_SENSOR_BED` | `1` | Tipo de termístor do hotend e da cama. |
| PID do hotend | o da Hephestos | Faz `M303 E0 S200 C8` e grava com `M500`. |
| `X_BED_SIZE`, `Y_BED_SIZE`, `Z_MAX_POS` | `215, 210, 180` | Área de impressão. |
| `X_MIN_ENDSTOP_HIT_STATE` e os outros eixos | `LOW` | Tipo de fim de curso. Confirma com `M119`. |

## Origem e licenças

Cada pasta mantém a licença do projeto em que se baseia. O resumo está em [`LICENSE.md`](LICENSE.md).

- `hephestos/`: [bq/prusa-i3-hephestos](https://github.com/bq/prusa-i3-hephestos), commit `e98ca89`, CC BY-SA 4.0, com alguns `.scad` em GPL. Os autores estão em [`hephestos/README.md`](hephestos/README.md).
- `firmware/`: [MarlinFirmware/Marlin](https://github.com/MarlinFirmware/Marlin), versão 2.1.3, GPL 3.0. Alteração: `Marlin/Configuration.h` e `Marlin/Configuration_adv.h` apontam para `config/`.
- `config/`: [MarlinFirmware/Configurations](https://github.com/MarlinFirmware/Configurations), `release-2.1.3`, exemplo `BQ/Hephestos`, GPL 3.0. Alterações: EEPROM, cama aquecida, drivers TMC2209 e, na SKR, a placa, as portas série e o ecrã.
- `blender/`: baseado na [P3Steel](https://www.thingiverse.com/thing:157303) de irobri, com peças de outros projetos. Cada peça tem a sua licença, em [`blender/LICENCAS.md`](blender/LICENCAS.md). O conjunto não permite uso comercial.
