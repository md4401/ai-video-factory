# Modo LOW-POLY 3D EXPLAINER (motor `lowpoly`)

Three.js (WebGL) renderizado quadro a quadro em Chrome headless pelo toolkit do Lemo-Opuscar; ~1 min para um reel de 23 s nesta máquina (GPU integrada).
Escolhido pelo Video Engine Director quando o briefing cita casa/construção/low-poly/arquitetura/explicativo 3D; Blender continua opcional (3D real/simulação).

## Biblioteca reutilizável (`SYSTEM/LIBRARY/lowpoly/lib.js`, genérica, somente leitura)
house (fundação→paredes→telhado→porta→janelas→chaminé, cada parte "pop" com overshoot), tree (redonda/pinheiro), car (rodas giram), person (capacete),
hammer, crane, cloud, fence, lamp, ground (grama+rua+faixas), arrow3d. Paleta vibrante, flat shading, sombras.
Para adicionar objetos: nova função em `lib.js` + entrada em `CATALOGO`.

## Spec de cena (`visual.lowpoly`) — ver `SYSTEM/TEMPLATES/lowpoly_casa_explainer.json`
- `camera`: `orbita` (a0,a1,r0,r1,h0,h1) | `crane`/`push`/`pan` (de→para), `alvo`.
- `objetos`: `tipo`, `pos`, `rot`, `escala`, `args`, `constroi` (fração da cena em que cada parte aparece; **negativo = já construída em cena anterior → continuidade**),
  `aparece`, `anda`, `martela`, `flutua`, `deriva`, `pulsa`.
- `textos`: `texto`, `t`/`dur` (frações da cena), `pos` (topo|meio|baixo), `cor`, `icone` (check|seta|estrela) — contorno grosso, entrada com pop.

## Isolamento
O render copia `lib.js`/`runtime.js` para a pasta de trabalho do projeto (`PRODUCTION/`): cada vídeo tem seus próprios assets; a biblioteca é só leitura.
Uso: `python SYSTEM/SCRIPTS/run_in_project.py VIDEO_NNN --pedido "..." --cenas SCRIPT/cenas.json --formato vertical`.

## Limitações conhecidas
Sincronia texto↔narração por frações da cena (não por palavra). Câmera e enquadramento são definidos na spec (sem autoenquadramento).
Modelos são primitivas combinadas (estilo "videogame"), não modelos esculpidos.
