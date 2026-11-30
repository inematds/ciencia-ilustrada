# 06 · Giz desenhado (lousa)

Amostra de 12 s, 1920×1080, 30 fps, sem som. Tudo em código num único `index.html` do HyperFrames (SVG + GSAP 3.15).
Nenhuma imagem gerada, nenhuma API, nenhum modelo. Custo: 0 créditos.

## Como foi feito
- **Lousa:** retângulo ardósia `#1d2a24` + textura `feTurbulence` (grão), luz de sala em degradê radial que passeia,
  manchas de apagador antigas e restos de giz de "outras aulas" (E = mc², H₂O, π r²) em camada com paralaxe (0,35×), vinheta.
- **Giz:** filtro SVG `#giz` = deslocamento por ruído (borda tremida) + máscara de ruído fino que fura o traço.
  O `seed` do ruído troca 8×/s (`steps(96)`), então todo traço "ferve" o tempo todo (line boil). Há uma cópia
  `#gizfino` com grão 4× menor para o que é visto no zoom de 4,3–4,6×.
- **Traços que se desenham:** todo `.desenha` usa `stroke-dashoffset`; os textos (fonte Caveat 700, local, OFL)
  são "escritos" por `clip-path: inset()` da esquerda para a direita, com estouro de pó de giz onde o giz passa.
- **Hachura colorida:** padrões de linhas (azul = água, verde/bege = terra) revelados por uma máscara em zigue-zague
  que se desenha, como quem rabisca o preenchimento.
- **Câmera:** proxy `{x, y, s}` tweenado o tempo todo (nunca para): Terra → desliza até a esfera → zoom 4,3× na
  esfera → apagador passa pela tela → desce para o fecho, mais abaixo na mesma lousa.
- **Movimento secundário:** nuvens de giz atravessam a Terra, hachura e ondas da esfera ondulam, corrente de pó azul
  corre pela seta da Terra até a esfera, pó de giz caindo na tela inteira (PRNG com semente).
- **Escala correta:** Terra r = 320; esfera de toda a água r = 34,8 (10,9%); água doce r = 6,86 (2,1%), dentro da esfera.
- **História:** o oceano da Terra é apagado (fica a mancha) enquanto a água corre pela seta e enche a esfera.

## Tempo de render
- `hyperframes render --quality looks`: **40 s** de parede para 12 s de vídeo (Chrome em software, sem GPU).
- Recompressão: `ffmpeg -crf 24 -preset slow` (o grão do giz pesa: o bruto CRF 16 saiu com 31,9 MB; final 11,3 MB).

## Pontos fortes
- Nada fica parado: o boil do giz, o pó e a câmera mantêm todo quadro vivo, sem custo de render.
- A linguagem de "professor explicando" serve direto para ciência: cotas, setas e números escritos à mão
  deixam a proporção 12.742 / 1.385 / 273 km clara e didática.
- 100% código, determinístico e rápido (40 s): dá para trocar a cena inteira só mexendo em números e textos.

## Pontos fracos (honesto)
- Continentes são manchas genéricas (não é o mapa real); quem conhece geografia percebe.
- Quando a câmera dá o zoom de 4,3×, a Terra sai de quadro: a comparação com o planeta some na fase 3.
- A passagem do apagador é só uma faixa lisa; não parece um apagador de verdade (sem objeto, sem mão).
- Sem som: um "risco de giz" sincronizado com cada traço faria muita diferença.
- O grão encarece o arquivo (CRF 24 para caber em 15 MB); em reel 9:16 com mais texto vai pesar mais.

## O que dá para levar ao kit
- Filtros `#giz`/`#gizfino` + boil por `seed` em `steps()` (qualquer estilo "desenhado à mão").
- Helpers `desenha()` (dashoffset), `escreve()` (clip-path) e `estouro()` (pó), e a câmera por proxy com paralaxe.
- Hachura revelada por máscara em zigue-zague.

## Refazer
```bash
cd ~/projetos/ciencia-ilustrada/exemplos/estilos/06-giz-desenhado
H=~/.claude/skills/hyperframes/scripts/plugin-cli.mjs
node $H check --json
node $H snapshot --at 1.2,3.2,5,6.3,8.9,11.9 --no-end
flock ~/.cache/ci-estilos-render.lock systemd-run --user --scope -q -p MemoryMax=12G timeout 1800 \
  node $H render --quality looks --quiet -o render-bruto.mp4
ffmpeg -y -i render-bruto.mp4 -c:v libx264 -preset slow -crf 24 -pix_fmt yuv420p -movflags +faststart -an amostra.mp4
ffmpeg -y -i amostra.mp4 -vf "select='eq(n\,30)+eq(n\,95)+eq(n\,160)+eq(n\,215)+eq(n\,270)+eq(n\,355)',scale=480:-1,tile=3x2" \
  -frames:v 1 -vsync 0 quadros.jpg && rm render-bruto.mp4
```
Fontes: `assets/fonts/` (Caveat, Sora; OFL). Números: `exemplos/agua/afirmacoes-e-fontes.md` (USGS).
