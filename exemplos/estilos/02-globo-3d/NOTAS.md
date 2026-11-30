# 02 · Globo 3D (Three.js dentro do HyperFrames)

`amostra.mp4`: 12 s, 1920×1080, 30 fps, H.264 yuv420p, 10,5 MB, sem som. `quadros.jpg`: folha 3×2 (0,8 · 3,6 · 5,8 · 7,0 · 8,6 · 11,2 s).

## Como foi feito
- **Composição HyperFrames** (`index.html`): um `<canvas>` WebGL ocupa a tela, e os rótulos HTML vão por cima (Sora, amarelo `#FACC15`).
  A timeline GSAP anima só os rótulos e o fecho. A cena 3D (`globo.js`, módulo) desenha **apenas no evento `hf-seek`**:
  `desenha(t)` é função pura do tempo, sem `requestAnimationFrame`, sem relógio e sem `Math.random` (sementes mulberry32).
  A preparação pesada fica atrás de `window.__hf.buildReady.globo`.
- **Three.js r170 local** (`lib/three.module.min.js`, tirado do `npm pack three@0.170.0`; licença MIT em `lib/three-LICENSE`).
- **Terra 100% procedural, assada na GPU uma vez** (ruído simplex 3D + fbm + domain warp, amostrado na direção da esfera, sem costura):
  - mapa 2048×1024 half-float: cor do bioma (floresta, campo, deserto por latitude e umidade, rocha, neve) + altura no alfa;
  - aux 2048×1024: nuvens, gelo polar, luzes de cidade; céu 2048×1024 com faixa de nebulosa bem fraca;
  - shader próprio da Terra: relevo (normal tirada da altura), oceano com cor por profundidade, brilho do sol na água com ondulação,
    sombra das nuvens, luzes no lado noturno, borda de atmosfera (fresnel). Halo da atmosfera numa casca BackSide aditiva.
- **"A água sai"**: o nível do mar do shader desce de 0,5 até abaixo do fundo (o oceano seca de verdade: aparecem plataformas,
  fundo molhado e salinas), o gelo polar some e as nuvens afinam. Ao mesmo tempo 14 mil partículas saem dos pontos de oceano
  (amostrados de uma cópia 256×128 da altura lida na CPU) e voam em curva até a esfera.
- **Esfera de água**: `MeshPhysicalMaterial` com transmissão, IOR 1,333, dispersão, atenuação azul, clearcoat, mapa de ambiente
  (PMREM de uma cena com sol e a Terra) e vértices ondulando (onBeforeCompile), mais casca de fresnel. Raio cresce com a raiz cúbica
  do volume que chega. **Água doce**: bolinha ciano no centro + brilho (sprite) pulsando.
- **Tamanhos certos**: Terra raio 1; água 1.385/12.742 = 0,1087; doce 273/12.742 = 0,0214. A espessura da refração foi baixada (0,45)
  para a lente da esfera não aumentar a bolinha: no quadro de 8,6 s a razão medida é ≈ 0,2 do diâmetro da esfera de água (certo: 0,197).
- **Câmera**: 8 chaves com spline de Hermite (alvo, log da distância, azimute, elevação); nunca para. Afasta da Terra, mergulha na
  esfera de água passando rente ao planeta, recua para o fecho.
- **Rótulos**: o JS projeta o ponto 3D (borda da Terra, borda da esfera, centro da bolinha) e move só o `.ancora`; o GSAP anima
  ponto, linha e texto. Fonte: "Fonte: USGS" fixo no canto.

## WebGL no render
Funcionou de primeira, **com GPU de verdade** (o HyperFrames 0.10.0 detecta a GPU sozinho; o log mostra mensagens do driver NVIDIA,
não SwiftShader). Não precisei de fallback. Se um dia a GPU não estiver disponível: `--no-browser-gpu` força SwiftShader
(determinístico, bem mais lento).

## Tempo e custo
- Render completo: **56 s** de relógio (360 quadros, `--quality standard`, workers automáticos), atrás da trava e do teto de memória.
- Cada snapshot de 6 quadros: ~10 s.
- Custo: **0 créditos**. Nenhuma API, nenhuma imagem gerada, nenhum modelo local; textura toda em código.
- Não rodei o "beacon" de telemetria da skill hyperframes (é envio para serviço externo).

## Pontos fortes
- É 3D de verdade: luz do sol com terminador, oceano com brilho, nuvens girando com sombra, atmosfera, refração na esfera de água.
- O "a água sai" tem física visível: o mar baixa, o fundo aparece, as partículas viajam; movimento contínuo do começo ao fim.
- Tudo é código determinístico e barato (56 s de render, 0 crédito); números e proporções saem de constantes, fácil de reaproveitar.

## Pontos fracos (honesto)
- Os continentes são inventados (ruído), não a Terra real: quem olhar com atenção vê que não é a América nem a África.
  Para isso seria preciso uma textura equirretangular (Codex image_gen) no lugar do mapa procedural.
- No mergulho e no recuo a câmera passa rente ao lado noturno: metade do quadro fica um arco escuro, que funciona como
  profundidade mas é pouco informativo. O céu de nebulosa ainda tem manchas visíveis em tela grande.
- A esfera de água lê como "bola de vidro azul" mais do que água em movimento (a ondulação é discreta); o fecho mostra a Terra
  seca/cinza, coerente com a história mas pouco convidativo; sem música.

## O que levar ao kit
- O padrão "canvas WebGL + `hf-seek` + `buildReady` + rótulos HTML projetados" (`globo.js`: `desenha`, `poeRotulos`, `hermite`).
- O shader da Terra com nível do mar variável (`uMar`): serve para qualquer tema de água, gelo, nível do mar, desertificação.
- A esfera física de água com ondulação (onBeforeCompile) e o fluxo de partículas em curva Bezier puramente no vertex shader.

## Refazer
```bash
cd ~/projetos/ciencia-ilustrada/exemplos/estilos/02-globo-3d
HF="node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs"
$HF check --json                                  # contrato
$HF snapshot --at 1,4,5.9,7.8,9,11.5 --no-end     # quadros de conferência
flock ~/.cache/ci-estilos-render.lock systemd-run --user --scope -q -p MemoryMax=12G timeout 1800 \
  $HF render --quality standard --quiet -o amostra.mp4 .
# folha 3x2:
ffmpeg -y $(for t in 0.8 3.6 5.8 7.0 8.6 11.2; do echo "-ss $t -i amostra.mp4"; done) -filter_complex \
 "[0:v]trim=end_frame=1,scale=480:-1[a];[1:v]trim=end_frame=1,scale=480:-1[b];[2:v]trim=end_frame=1,scale=480:-1[c];[3:v]trim=end_frame=1,scale=480:-1[d];[4:v]trim=end_frame=1,scale=480:-1[e];[5:v]trim=end_frame=1,scale=480:-1[f];[a][b][c][d][e][f]xstack=inputs=6:layout=0_0|w0_0|w0+w1_0|0_h0|w0_h0|w0+w1_h0" \
 -frames:v 1 -q:v 3 quadros.jpg
```
Arquivos: `index.html` (composição + rótulos + timeline), `globo.js` (cena 3D), `lib/` (three r170, gsap 3.15), `assets/fonts/` (Sora, Fredoka).
