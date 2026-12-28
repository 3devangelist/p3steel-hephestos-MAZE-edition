# Modelo da impressora

Abre **`P3Steel_montagem.blend`** (Blender 5.3). Liga todos os outros ficheiros, por isso a pasta tem de se manter completa.

| Ficheiro | Conteúdo |
|---|---|
| `P3Steel_montagem.blend` | A máquina completa. Só tem ligações e o texto `Anexo`, com as notas. |
| `estrutura.blend` | Chapas da P3Steel, suportes das fontes (Anet A8 e LRS-350-24) e parafusos |
| `eixo_x_extrusor.blend` | Todo o eixo X, porcas T8, rolamentos do Z e extrusor |
| `eixo_y.blend`, `eixo_z.blend` | Eixos Y e Z |
| `ecra_e_caixa.blend` | Ecrã, conversor e placa da mesa |
| `biblioteca.blend` | Materiais comuns e parafusos M3 e M4. A cor das peças impressas muda-se aqui. |
| `eletronica/` | Placas (MKS Gen V1.4, SKR E3-DIP, RAMPS 1.4) e fontes. São duas máquinas: na montagem cada placa e cada fonte é uma opção que se liga e desliga, nas coleções `PLACAS` e `FONTES`. |
| `extrusor/` | Interior do extrusor Bondtech |

Cada peça altera-se no ficheiro do seu módulo. Unidades em milímetros.

O `P3STEEL.blend` de 14 de julho de 2024, de onde isto partiu, está no [histórico](https://github.com/3devangelist/p3steel-hephestos-MAZE-edition/tree/c612b9b/blender).

As licenças estão em [`LICENCAS.md`](LICENCAS.md).
