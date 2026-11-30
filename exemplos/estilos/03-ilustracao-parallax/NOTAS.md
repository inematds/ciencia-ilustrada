# 03 · Ilustração pintada + parallax 2.5D

Saída: `amostra.mp4` (12,8 s, 1920×1080, 30 fps, H.264 yuv420p, 12,7 MB, sem som) · `quadros.jpg` (3×2, 480 px).

## Como foi feito
1. **4 pinturas pelo Codex `image_gen` (assinatura)**, prompts em `prompts/`, originais em `img/`:
   - `a-fundo` espaço/nebulosa (fundo, sem planeta) · `b-terra` Terra inteira sobre preto liso ·
     `d-agua` esfera de água sobre preto liso · `c-terra-seca` a MESMA Terra sem oceanos (gerada com `-i b-terra.png`
     como referência: saiu no mesmo lugar e com os mesmos continentes, deu para fazer fusão direta).
   - Estilo comum nos prompts: livro ilustrado / concept art, guache digital, luz dourada da esquerda. Nenhum texto na imagem.
2. **Camadas por recorte em código** (`recorte.py`, sem modelo de segmentação): esfera sobre preto → limiar de brilho +
   projeções acham centro e raio → alfa circular com borda suave + halo da atmosfera. A Terra seca usa o centro/raio da azul (`--ref`).
3. **Parallax e câmera no HyperFrames** (`index.html`, um só arquivo): 5 planos — fundo pintado (desloca 3,5% da câmera),
   estrelas em canvas (8%, cintilando), plano da câmera com Terra/água/água doce, canvas com o fluxo de 1.400 gotas e poeira
   dourada (22%, plano mais próximo), e por cima luz quente, vinheta e grão de filme (semente por quadro).
   Câmera = função do tempo (5 chaves, escala interpolada em log) + flutuação senoidal: nunca para.
   Movimento secundário: esfera de água gira 9°/s e ondula; reflexo de sol passeia na Terra; desfoque de profundidade na Terra
   quando a câmera mergulha; anéis de ping na água doce.
4. **Rótulos e números em código**, presos aos objetos (posição recalculada a cada quadro, sem escalar a letra): Fredoka 40–52 px,
   CTA em Sora 58–66 px, amarelo `#FACC15`. Fonte: "Fonte: USGS" 32 px no canto.
5. Tamanhos: Terra r = 370 px; água r = 370·1.385/12.742 = 40,2 px (10,9%); água doce r = 370·273/12.742 = 7,9 px (2,1%),
   todos no mesmo plano da câmera — o zoom 4× mantém as proporções certas.

pixflow: está instalado e o Depth-Anything já está em cache (não baixaria nada), mas o spec dele é "1 imagem por cena + câmera +
legenda em fade"; esta cena precisa de objetos que se movem entre si com tamanho exato, rótulos presos e partículas. Por isso o
parallax foi feito à mão no HyperFrames, com camadas separadas (2.5D por planos, não por mapa de profundidade).

## Tempos e custo
- Imagens: 81 s, 89 s, 107 s (3 em paralelo) + 157 s (Terra seca, depende da Terra) ≈ 4,4 min de parede.
- Render HyperFrames: 78 s (384 quadros, CPU/llvmpipe, trava `ci-estilos-render.lock`) + 7 s de compressão 2 passadas (8,5 Mbit/s).
- Total de parede da sessão (do primeiro prompt ao mp4 final, com revisão de quadros e 2 renders): ~9,5 min.
- Custo: 0 crédito pago (Codex pela assinatura, ~180 mil tokens nas 4 imagens). Nenhuma API, nenhum modelo local novo.

## Pontos fortes
- Visual de livro ilustrado de verdade, muito acima do vetor chapado; a Terra que seca enquanto a água sai é uma transição com motivo.
- Tudo se mexe o tempo todo (câmera, estrelas, poeira, água girando, grão) e as proporções 10,9% / 2,1% estão exatas.
- Barato e reproduzível: depois das 4 imagens, mudar texto/tempo é só editar `index.html` e renderizar em ~1,5 min.

## Pontos fracos (honesto)
- A Terra não gira (é uma pintura chapada); o "vivo" vem de luz, câmera e partículas. Rotação real pediria textura equiretangular.
- No zoom 4× a Terra fica ampliada além da resolução: escondi com desfoque de profundidade — funciona, mas é um disfarce.
- A água doce é uma bolinha desenhada em CSS (gradiente), não pintada; destoa um pouco das pinturas. Sem som.
- A CTA final fica ~2,4 s na tela (o `check` pede 2,85 s); dá para alongar para 13,2 s se o limite de 12 s não for rígido.
- A esfera de água pintada lembra um pouco "planeta azul"; no quadro largo, sem o rótulo, poderia ser confundida.

## O que levar ao kit
- `recorte.py` (esfera sobre preto → PNG com alfa, sem modelo) e o truque do `codex exec -i <imagem>` para gerar o "depois"
  no mesmo enquadramento (antes/depois que funde sem costura).
- O padrão "câmera = função de t com chaves em log-escala + rótulos presos ao mundo em espaço de tela".
- Grão por canvas com semente por quadro e partículas em canvas desenhadas por `renderAt(t)` (determinístico).

## Refazer
```bash
D=~/projetos/ciencia-ilustrada/exemplos/estilos/03-ilustracao-parallax; cd $D
# imagens (até 3 em paralelo; c-terra-seca depois de b-terra)
for p in a-fundo b-terra d-agua; do timeout 900 codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox - < prompts/$p.txt & done; wait
timeout 900 codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox -i img/b-terra.png - < prompts/c-terra-seca.txt
# camadas
python3 recorte.py img/b-terra.png assets/terra.png
python3 recorte.py img/c-terra-seca.png assets/terra-seca.png --ref img/b-terra.png
python3 recorte.py img/d-agua.png assets/agua.png
python3 -c "from PIL import Image; Image.open('img/a-fundo.png').convert('RGB').resize((1920,1080),Image.LANCZOS).save('assets/fundo.jpg',quality=90)"
# render + compressão + folha
HF="node $HOME/.claude/skills/hyperframes/scripts/plugin-cli.mjs"
flock ~/.cache/ci-estilos-render.lock systemd-run --user --scope -q -p MemoryMax=12G timeout 1800 $HF render --quality looks --quiet -o .render/bruto.mp4
cd .render && for p in 1 2; do o=/dev/null; [ $p = 2 ] && o=../amostra.mp4; ffmpeg -v error -y -i bruto.mp4 -c:v libx264 -preset slow -b:v 8500k -maxrate 11M -bufsize 16M -pass $p -passlogfile x264 -pix_fmt yuv420p -movflags +faststart -an -f mp4 $o; done; cd ..
ffmpeg -v error -y -i amostra.mp4 -vf "select='eq(n\,15)+eq(n\,102)+eq(n\,150)+eq(n\,219)+eq(n\,270)+eq(n\,360)',scale=480:-1,tile=3x2" -frames:v 1 -vsync vfr quadros.jpg
```
