# 05 · papel recortado (stop-motion artesanal)

## Como foi feito
- Uma composição HyperFrames (`index.html`), tudo desenhado num `<canvas>` 2D a partir do tempo `t`
  (protocolo `hf-seek` + timeline GSAP registrada). Sem imagem gerada, sem modelo, sem API.
- **12 quadros/s segurados**: o tempo é quantizado em `floor(t·12)/12`; cada peça ganha um tremor
  (±1 px, ±0,2°) com semente pelo número do quadro, como peças reposicionadas à mão.
- **Papel**: textura gerada uma vez com semente (grão + manchas de polpa + 520 fibras) e aplicada por
  cima de cada peça; bordas irregulares por contorno com ruído; continentes com "alma" branca de papel rasgado.
- **Profundidade**: sombra projetada real do canvas entre as camadas (fundo → nebulosa → estrelas → Terra →
  faixas → continentes → nuvens → etiquetas), sombra maior para o que está "mais alto".
- **Cena**: oceanos = 9 tiras azuis ondulando; elas são puxadas para fora da Terra (revela o fundo do mar
  em papel kraft), voam como fitas e viram a bola de papel azul amassado (facetas com luz do alto à esquerda,
  "respira" a cada 2 quadros). Gelo também encolhe e voa. Câmera mergulha 5× na bola; a bolinha doce entra
  com "carimbo" de 3 quadros e anel tracejado amarelo. Etiquetas de papel com fita adesiva e barbante.
  Fecho em cartão amarelo #FACC15 com tira preta "grátis no inema.club". Vinheta + oscilação de exposição.
- Escala real: R Terra 330 → água 35,87 (10,9%) → doce 7,07 (2,1%). Números só os do brief.

## Render
- Render: **19 s** (`hyperframes render`, 360 quadros, software GL) + ~5 s de recompressão.
- Saída `amostra.mp4`: 1920×1080, 30 fps, 12,0 s, H.264 yuv420p, 4,8 MB. Sem som.
- Custo: **0 créditos**.

## Pontos fortes
- Textura de papel e sombra entre camadas leem bem; parece maquete fotografada, não vetor chapado.
- Movimento o tempo todo (ondas, nuvens, tremor por quadro, estrelas piscando); o 12 q/s dá o charme artesanal.
- A transformação água → fitas → bola amassada conta a ideia sozinha; render muito rápido e determinístico.

## Pontos fracos (honesto)
- A bola "amassada" ainda lembra um poliedro facetado mais que papel amassado de verdade.
- As nuvens de papel cinza sobre os continentes ficam meio sujas; a Terra ainda é ilustrativa (continentes genéricos).
- O zoom de 5× a 12 q/s dá trancos (intencional, mas pode cansar); sem trilha/SFX (papel farfalhando cairia bem).

## O que levar ao kit
- `texturaPapel()` + `papel()` (cor + sombra + textura) e `etiqueta()` (papel com fita e barbante) são reutilizáveis.
- O passo de 12 q/s com tremor por semente serve a qualquer cena para dar "feito à mão".

## Refazer
```bash
cd ~/projetos/ciencia-ilustrada/exemplos/estilos/05-papel-recortado
H=~/.claude/skills/hyperframes/scripts/plugin-cli.mjs
node $H check --json
flock ~/.cache/ci-estilos-render.lock systemd-run --user --scope -q -p MemoryMax=12G timeout 1800 \
  node $H render --quiet -o render-bruto.mp4
ffmpeg -y -i render-bruto.mp4 -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p -movflags +faststart -an amostra.mp4
ffmpeg -y -i amostra.mp4 -vf "select='eq(n\,30)+eq(n\,130)+eq(n\,175)+eq(n\,230)+eq(n\,265)+eq(n\,335)',scale=480:-1,tile=3x2" -frames:v 1 -vsync vfr quadros.jpg
```
