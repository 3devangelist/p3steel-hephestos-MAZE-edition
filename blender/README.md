# Modelo da impressora

Abre **`P3Steel_montagem.blend`** (Blender 5.3). Liga todos os outros ficheiros, por isso a pasta tem de se manter completa.

| Ficheiro | Conteúdo |
|---|---|
| `P3Steel_montagem.blend` | A máquina completa. Só tem ligações e o texto `Anexo`, com as notas. |
| `estrutura.blend` | Chapas da P3Steel e parafusos |
| `suporte_fonte_anet.blend`, `suporte_fonte_lrs350.blend` | Suportes impressos das duas fontes, com os fusos e os parafusos. O da LRS-350 tem duas versões, chapa e moldura |
| `eixo_x_extrusor.blend` | Todo o eixo X, porcas T8, rolamentos do Z e extrusor. O carro X à vista é o da Bear; o anterior (DissEd e Prusa) está escondido, como opção. |
| `eixo_y.blend`, `eixo_z.blend` | Eixos Y e Z |
| `cama_mk2b.blend` | Cama aquecida MK2B (vermelha, 214 x 214 mm), vidro, parafusos e molas |
| `caixa_mks.blend` | Caixa impressa para a MKS Gen V1.4 e o MOSFET da cama, com tampa, duas ventoinhas e apertos à chapa |
| `tampa_230v.blend` | Tampa impressa dos bornes de 230 V, com a tomada, o interruptor e o fusível. Uma versão para a fonte da Anet A8 e outra para a LRS-350-24 |
| `correias.blend` | Correias GT2 do X e do Y, polias dos motores e rolos tensores, para a posição atual do carro e da mesa |
| `fins_de_curso.blend` | Fins de curso com a placa vermelha RepRap. O do X vai num clipe entre os varões; o do Y vai atrás, à direita, entre o motor e o varão |
| `klicky_sonda.blend`, `doca_klicky.blend` | Sonda do Z que se encaixa por ímanes no extrusor, e a doca dela. Proposta, na coleção `DOCA DA SONDA (proposta)` |
| `fim_de_curso_z.blend` | Fim de curso do Z, atrás da máquina, preso ao recorte de cima da chapa principal, do lado esquerdo; toca-lhe o motor do X. Está na mesma coleção da doca |
| `ecra_e_caixa.blend` | Ecrã e placa da mesa |
| `biblioteca.blend` | Materiais comuns e parafusos M3 e M4. A cor das peças impressas muda-se aqui. O `Fuso do rasgo`, que prende os suportes das fontes, a tampa dos 230 V e a caixa da MKS à chapa, também está aqui: muda-se uma vez e muda em todos. |
| `eletronica/` | Placas (MKS Gen V1.4, SKR E3-DIP, RAMPS 1.4), fontes e tomada de 230 V. As duas máquinas estão lado a lado na montagem: a dourada com a MKS e a LRS-350-24, a preta com a SKR, outra LRS-350-24 e polias de 16 dentes. A fonte da Anet fica nas opções guardadas. |
| `hdri/` | Imagem de ambiente que ilumina a montagem |
| `extrusor/` | Interior do extrusor Bondtech |

## Como está dividido

São três níveis, como num CAD:

1. `pecas/<grupo>/<peça>.blend`: uma peça por ficheiro. É aqui que se altera a peça.
2. Os ficheiros da tabela acima são as submontagens. Só juntam peças e ferragens.
3. `P3Steel_montagem.blend` junta as submontagens.

Peças repetidas são um só ficheiro, posto várias vezes. As ferragens vêm todas de `biblioteca.blend`.

 Unidades em milímetros (1 unidade = 1 mm); vista 3D com clipping de 100 a 1 000 000 mm.

## Materiais das peças impressas

`PEÇAS IMPRESSAS` é para as peças a imprimir em PET. `SLS PRETO` fica só nas caixas BMG e na alavanca da Bondtech.

Cada furo de 2 mm onde um parafuso Bossard rosca no plástico leva um filete de 1 mm na entrada (grupo `Filete de entrada Bossard`, em `biblioteca.blend`).

## Por resolver

- **Turbina de camada (BQ Hephestos, 50x50x15):** alinhada pelo furo do suporte DissEd. Já não toca na ventoinha do hotend nem na tampa; sobra um toque de 8 mm³ na conduta da Prusa. Os dois parafusos Bossard dela já estão no modelo; no de cima há só 4 mm de plástico.
- **Suporte da fonte da Anet:** o entre-eixos dos furos (86 x 126 mm) vem de um STL. Confirmar na fonte real antes de imprimir.
- **Suporte da fonte LRS-350-24:** há duas versões em `suporte_fonte_lrs350.blend`, a de chapa e a em moldura, mais próxima do suporte original. Falta escolher.
- **Caixa da MKS, versão 1.5 (30 mm mais abaixo):** falta imprimir e testar. Os furos do MOSFET (63 x 38 mm) foram medidos por Ricardo na placa real (44,88 x 70,6 mm).
- **Tampa dos 230 V:** falta imprimir e testar. Confirmar na fonte da Anet a posição e a rosca do furo M3, e as ligações da tomada com o multímetro, com a ficha fora da tomada.
- **Correia do Y paralela:** falta imprimir e testar o suporte do rolo e o tensor com a ponte à frente. Os suportes metálicos do rolo estão escondidos em `eixo_y.blend`.
- **Fins de curso do X, do Y e do Z:** as medidas da placa vermelha vêm do modelo da Hephestos; confirmar na placa real, incluindo a altura a que a alavanca dispara, antes de imprimir os suportes.
- **Doca da sonda:** é uma proposta, por imprimir e testar. A sonda só sobe e desce, em dois tubos de PTFE 4x2 presos com M2x12, e o switch liga-se em normalmente fechado (C e NC): apanha-se por cima e larga-se com a cabeça a deslizar 5 mm para a esquerda. Na montagem a cabeça, o eixo X e a mesa estão na posição de acoplar. A doca usa dois M3x10 no motor Z direito, no lugar de dois M3x8.
- **SKR E3-DIP V1.1:** confirmada pela foto da placa. Falta a caixa e o sítio do MOSFET da cama na máquina preta.

## Origem e licenças

O `P3STEEL.blend` de 14 de julho de 2024, de onde isto partiu, está no [histórico](https://github.com/3devangelist/p3steel-hephestos-MAZE-edition/tree/c612b9b/blender).

As licenças estão em [`LICENCAS.md`](LICENCAS.md).
