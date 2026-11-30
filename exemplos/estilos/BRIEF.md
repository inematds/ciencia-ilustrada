# Amostras de estilo — mesma cena, 6 estilos (pedido do Nei, 30/11/2026)

O Nei achou o visual da demo `exemplos/agua` "muito pobre" (vetor chapado, quadros parados, cenas vazias, Terra parecendo
biscoito). Pediu "faça um de cada como exemplos". Cada estilo vira UMA amostra curta da MESMA cena, para ele comparar.

## A cena (igual em todos)
~10–12 s, 1920×1080 (16:9), 30 fps, sem voz. Música opcional (só se feita em código; nada baixado).
1. Abre na Terra inteira (rótulo "Terra · 12.742 km").
2. Toda a água do planeta "sai" e se junta numa esfera azul ao lado (rótulo "toda a água · 1.385 km").
3. Dentro dela aparece uma bolinha minúscula: "água doce líquida · 273 km — menos de 1%".
4. Fecho curto: "Sua pergunta de ciência vira desenho animado · grátis no inema.club".
Fonte no canto: "Fonte: USGS". Esses números são os únicos permitidos (vêm de `exemplos/agua/afirmacoes-e-fontes.md`).
Tamanhos relativos corretos: esfera de água = 1.385/12.742 ≈ 10,9% do diâmetro da Terra; doce = 273/12.742 ≈ 2,1%.

## Meta de qualidade
O ponto é ser MUITO melhor que `exemplos/agua/final/video-final.mp4`: movimento contínuo (nada parado > 1 s),
profundidade, luz, textura, movimento secundário (nuvem, água ondulando, partículas), câmera viva, transições
com motivo. Para estes testes as proibições "sem brilho / sem degradê" do ESTILO.md NÃO valem — o estilo é livre.
Valem: texto legível (≥ 32 px), números certos, sem logo de terceiros (NASA, USGS só como texto da fonte),
sem a palavra "morte", tipografia Sora/Fredoka do kit (em `exemplos/agua/componentes/fontes/`) ou outra livre.
Ler `~/projetos/inema-design/DESIGN.md` (amarelo #FACC15, preto #0c0c10).

## Entrega (cada estilo na sua pasta `exemplos/estilos/<NN-nome>/`)
- `amostra.mp4` (H.264, yuv420p, ≤ 15 MB) · `quadros.jpg` (folha 3×2 de 6 quadros, 480 px cada)
- `NOTAS.md`: como foi feito, ferramentas, tempo de render, custo (créditos), pontos fortes/fracos, o que daria para
  levar ao kit. Comandos para refazer.
- Olhe os quadros você mesmo (Read na imagem) e refaça o que estiver feio ANTES de entregar. Seja honesto nas notas.

## Travas (todas valem)
- Não commitar, não dar push, não publicar, não mandar nada para Telegram/YouTube. Só arquivos na sua pasta.
- Não mexer em `exemplos/agua` nem em outra pasta de estilo. Copie dela o que precisar.
- Nenhum modelo local novo (ollama, hf, torch, diffusers…) e nenhuma API. Imagem = Codex pela assinatura:
  `printf '%s' "$prompt" | timeout 900 codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox -`
  pedindo "Use sua ferramenta de geração de imagem (image_gen) para criar UMA imagem horizontal 16:9 e salve o PNG em <caminho>".
  Kling só no estilo 04, pela CLI `kling` (assinatura do Nei, já logada).
- Render pesado (hyperframes render, ffmpeg longo, Blender/three headless) atrás da trava compartilhada:
  `flock ~/.cache/ci-estilos-render.lock <comando>` e com teto: `systemd-run --user --scope -p MemoryMax=12G timeout 1800 …`.
- HyperFrames: skill `hyperframes` / `hyperframes-cli`; exemplo de projeto em `exemplos/agua` (index.html, hyperframes.json,
  componentes/lib/gsap.min.js). Render: `npx hyperframes render` (ver `ferramentas/render.py`).
