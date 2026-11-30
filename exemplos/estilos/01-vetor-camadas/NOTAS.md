# 01 · vetor em camadas (100% código)

`amostra.mp4`: 12 s, 1920×1080, 30 fps, H.264 yuv420p, 7,3 MB, sem som. `quadros.jpg`: folha 3×2 (t = 0,5 · 3,5 · 5,5 · 6,7 · 8 · 11 s).

## Como foi feito
- Um único `index.html` no HyperFrames: um `<canvas>` desenhado como função pura do tempo (`hf-seek` + tween GSAP com `onUpdate`), com rótulos e fecho em HTML (Sora) por cima. Não usa imagem gerada, modelo nem API.
- **Terra:** cada pixel do globo é calculado em JS (projeção ortográfica, eixo inclinado 23,4°, girando 3,2°/s), e o laço fica restrito ao retângulo visível. Os continentes são reais: contorno Natural Earth 1:50m (world-atlas 2.0.2, domínio público, já estava em `~/projetos/biblioteca-mapas`), convertido por `prep/terra.mjs` em `assets/terra-aneis.js`. Cores em classes de clima (gelo, tundra, boreal, temperado, savana, deserto, floresta), com borda orgânica dada por ruído. O oceano tem cor variada: fica raso e turquesa perto da costa (o mapa é borrado para medir a distância até ela), fica profundo e índigo longe dela, e tem reflexo do sol.
- **Luz:** a luz difusa é em faixas suaves, que dão o ar de vetor. O terminador tem um tom quente, o lado da noite mostra luzes de cidade (só de longe) e o limbo, a atmosfera azul. As nuvens são um mapa próprio que gira mais rápido que a Terra e projeta sombra no chão.
- **História:** cerca de 1.700 gotas saem de pontos de **oceano** e fazem um arco até a esfera. Quais pontos são oceano se decide pela semente e pelo instante em que a gota nasce. Enquanto isso, o mar da Terra seca e vira fundo marinho exposto. A esfera cresce pelo volume acumulado (raio = raiz cúbica), com borda ondulando, cáusticas, bolhas, brilho e halo. Depois aparece a bolinha de água doce, que pulsa em anéis. Uma onda que sai dela leva ao fecho.
- **Escala certa:** `RW = RE·1385/12742` e `RF = RE·273/12742`, calculados no código, sem raio digitado à mão.
- **Profundidade e movimento:** são 3 camadas de estrelas em parallax, com cintilância, mais nebulosas, a luz do sol fora de quadro, poeira em primeiro plano (que corre mais rápido que a câmera), vinheta e grão. A câmera segue uma spline Catmull-Rom em x, y e log(zoom), com flutuação e leve rolagem, e nunca para. O zoom vai de 0,84× a 6,7×, e a borda da Terra passa pela esquerda.

## Render
- Render no HyperFrames, atrás da trava compartilhada e com MemoryMax=12G, mais a recodificação para CRF 21: **29 s no total** (o bruto ocupa 17,7 MB, por isso passa pela recodificação). Montar os mapas leva cerca de 1 s no carregamento da página.
- Custo: **0 créditos** (nenhuma API, nenhum modelo, nenhuma imagem gerada).

## Pontos fortes
- A Terra é reconhecível (América do Sul e África de frente), com oceano de vários tons, nuvens que se movem, terminador e luzes noturnas. Não tem cara de "biscoito".
- O movimento é contínuo e tem motivo: as gotas saem do mar, o mar seca e a esfera se forma com o volume certo. A câmera entra na esfera, e a onda da água doce abre o fecho.
- É barato e determinístico: 29 s para renderizar, 0 crédito, e qualquer cor, tempo ou número muda no código.

## Pontos fracos (honesto)
- As cores do mapa são procedurais (faixas de clima e ruído), não a vegetação real. De perto, a textura de 2048 px fica mole, e por isso as luzes noturnas somem no zoom.
- As gotas que partem do lado esquerdo cruzam o disco da Terra como riscos retos. É legível, mas parece um pouco "chuva" por cima do planeta.
- A esfera de água é bonita, mas ainda tem cara de ícone (realce especular e anéis). Falta refração de verdade. O fundo marinho seco é só uma troca de cor, sem relevo.
- Não tem som.

## O que levar ao kit
- O globo em JS por pixel (`drawEarth`) com o contorno real do Natural Earth: serve para qualquer cena "planeta".
- As partículas determinísticas por semente e instante de nascimento, ao longo de uma bézier.
- A câmera em spline com zoom em escala log e flutuação.
- As escalas derivadas das constantes do brief.

## Refazer
```bash
cd ~/projetos/ciencia-ilustrada/exemplos/estilos/01-vetor-camadas
node prep/terra.mjs                                   # (só se trocar o mapa) gera assets/terra-aneis.js
HF="node $HOME/.claude/skills/hyperframes/scripts/plugin-cli.mjs"
$HF check --json && $HF snapshot --at 0.5,4,6.6,8,11 --no-end -o snaps
flock ~/.cache/ci-estilos-render.lock systemd-run --user --scope -p MemoryMax=12G timeout 1800 \
  $HF render --quality looks --workers 4 --quiet -o render-bruto.mp4
ffmpeg -y -i render-bruto.mp4 -an -c:v libx264 -preset slow -crf 21 -pix_fmt yuv420p -movflags +faststart amostra.mp4
ffmpeg -y -i amostra.mp4 -vf "select='eq(n\,15)+eq(n\,105)+eq(n\,165)+eq(n\,200)+eq(n\,240)+eq(n\,330)',scale=480:-1,tile=3x2" -frames:v 1 -vsync 0 quadros.jpg
```
Sobras que podem ser apagadas: `render-bruto.mp4`, `snaps/`, `snaps2/`, `snaps.json`, `.hyperframes/`.
