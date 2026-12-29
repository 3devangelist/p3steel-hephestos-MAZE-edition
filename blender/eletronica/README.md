# Placas eletrónicas

Cada placa tem o seu ficheiro `.blend`, para se ligar na montagem com File > Link.

| Ficheiro | Origem | Licença |
|---|---|---|
| `placas.npz`: RAMPS 1.4, Arduino Mega e drivers | Montagem STEP da [Prusa i3 Hephestos da bq](https://github.com/bq/prusa-i3-hephestos), simplificada | CC BY-SA 4.0 |
| `texturas/ramps_1.4_textos.png` | Desenho KiCad da RAMPS 1.4.1 (RepRap, conversão de Matthieu Masson) | GPL 3.0 |
| `texturas/skr_e3_dip_textos.png` | PDF da face de cima da [SKR E3-DIP V1.0 da BIGTREETECH](https://github.com/bigtreetech/BIGTREETECH-SKR-E3-DIP-V1.0) | Não indicada no repositório deles |
| `fichas_kicad.npz`: mini USB e borne de 2 polos | [KiCad Libraries](https://gitlab.com/kicad/libraries/kicad-packages3D) | CC BY-SA 4.0, com a exceção do KiCad |

`placas.npz` guarda os triângulos que os ficheiros `.blend` usam como ponto de partida.

## Referências

- Fonte Mean Well LPV-60-24 (24 V, 2,5 A, 60 W): medidas e furos da [ficha técnica da Mean Well](https://www.meanwell.com/Upload/PDF/LPV-60/LPV-60-SPEC.PDF), caixa 976A.
- `texturas/lpv-60-24_etiqueta.png`: etiqueta tirada da foto do produto na [Mauser, ref. 035-0426](https://mauser.pt/035-0426/mean-well-lpv-60-24-fonte-de-alimentacao-24vdc-2-5a-60w-ip67).
- Fonte Lemlux ST60-24VC (24 V, 2,5 A, 60 W): medidas exteriores, foto e textos (`texturas/lemlux_st60_textos.png`) da página da [Mauser, ref. 306-7416](https://mauser.pt/306-7416/lemlux-st60-24vc-fonte-de-alimentacao-para-leds-24vdc-2-5a-60w-ip20). Furos medidos na foto.
- Fonte Mean Well LRS-350-24 (24 V, 14,6 A): medidas e furos da [ficha técnica da Mean Well](https://www.meanwell.com/Upload/PDF/LRS-350/LRS-350-SPEC.PDF), caixa 207A. Etiquetas (`texturas/lrs-350-24_*.png`) tiradas de uma foto da fonte do projeto.
- MKS Gen V1.4: medidas, posições e textos dos [ficheiros da Makerbase](https://github.com/makerbase-mks/MKS-GEN/tree/master/hardware) (sem licença indicada). Fichas e componentes do [KiCad](https://gitlab.com/kicad/libraries/kicad-packages3D) (CC BY-SA 4.0, com a exceção do KiCad), em `mks_gen_v1.4.npz`.
- MOSFET da cama (`mosfet_cama.blend`): medidas de paquímetro e foto da placa do projeto. Distância entre furos (63,8 x 38 mm) estimada, por confirmar.
- Tomada IEC C14 com interruptor e fusível (`tomada_iec_c14_011-3635.blend`): medidas do desenho cotado e das fotos da [Mauser, ref. 011-3635](https://mauser.pt/011-3635/ficha-iec-60320-c14-macho-3pin-10a-de-painel-com-interruptor-fusivel). Ligações por confirmar com o multímetro.
