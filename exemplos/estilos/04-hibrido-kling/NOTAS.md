# 04 — híbrido Kling (clipes de IA + números em código)

Entrega: `amostra.mp4` (12,3 s, 1920×1080, 30 fps, H.264 yuv420p, sem áudio, 3,9 MB) · `quadros.jpg` (folha 3×2).

## Custo Kling (registrado antes e depois de gerar)
- Conta: `kling account` em 30/11/2026, plano Pro (SVIP). **Saldo antes: 2579,8 créditos.**
- A CLI não mostra o preço antes do envio. O custo vem do campo `creditsConsumed` do submit, conferido pelo saldo.
- Clipe 1: `kling-video-v3_0_turbo`, 1080p, 5 s, só o primeiro quadro. **50 créditos** (2579,8 → 2529,8).
- Clipe 2: `kling-video-v2_6`, 1080p, 5 s, primeiro quadro = Terra e último quadro = Terra + esfera,
  `enable_audio=false`. **25 créditos** (2529,8 → 2504,8).
  - Troquei de modelo porque o turbo não aceita quadro final, e o "a água sai" precisa de início e fim.
  - O v2.6 em 1080p com quadro final saiu mais barato que o turbo.
- **Total: 75 créditos. 2 clipes, nenhuma tentativa extra.** Saldo depois: 2504,8.
- Imagens: 2 quadros-chave pelo Codex `image_gen` (assinatura), custo 0 em créditos.

## Como foi feito
1. **Quadros-chave (Codex image_gen)** em `quadros-chave/`:
   - `k1-terra.png`: Terra fotográfica à esquerda, metade direita vazia.
   - `k2-agua.png`: feito como EDIÇÃO do k1 (`codex exec -i k1-terra.png`). É a mesma Terra no mesmo lugar, com fios de água
     formando a esfera. Ela saiu com 71 px para 625 px de Terra (11,4%, perto dos 10,9% da conta).
2. **Kling CLI**:
   - Comandos: `kling file_upload` dos PNGs → `kling image_to_video` → `kling query_tasks --poll`.
   - Respostas brutas guardadas em `clipes/*.json`.
   - O prompt pede câmera travada; a câmera é feita em código.
   - O clipe 2 ficou ótimo: a água brota da África e do Atlântico em duas gotas que se juntam numa esfera de água com
     textura real.
3. **Marca d'água**:
   - O campo `url` do `query_tasks` traz o vídeo com o logo "KlingAI" no canto.
   - O mesmo JSON traz `urlWithoutWatermark`, que é o que uso (baixar de novo não custa crédito).
   - Só converto para 30 fps sem áudio: `ffmpeg -an -vf fps=30 -crf 14 -g 30`. A 1ª versão cortava o canto com zoom de
     1,165×; deixei de usar.
4. **Montagem no HyperFrames** (`index.html` + `cena.js`):
   - **0–3 s**: clipe 1 com câmera lenta se aproximando, régua amarela no diâmetro e "Terra · 12.742 km" na tela por
     ~2,5 s.
   - **2,4 s**: dissolve para o clipe 2 (1,25×, até 6,65 s). A água brota da África e do Atlântico em duas gotas que se
     juntam na esfera. O rótulo "toda a água · 1.385 km" entra em 5,0 s.
   - **6,65 s**: anel em código no tamanho EXATO.
     - Ele só entra quando a esfera do Kling para (ela anda até o último quadro).
     - Diâmetro da Terra medido no quadro: 625 px. Esfera: 625 × 1.385/12.742 = 67,9 px.
     - O Kling fez ~70 px (11,2%), então o anel bate.
   - **6,7–10,1 s**: a câmera mergulha na esfera (4× → 4,4×).
     - O fundo (último quadro do clipe 2) desfoca 5 px.
     - A esfera do Kling continua nítida (mesma imagem recortada em círculo por cima).
     - Movimento em código: ondas no contorno, halo respirando, gotas orbitando (somem antes dos rótulos), grão animado.
   - **7,9 s**: anel amarelo fecha sobre a bolinha de água doce, com 273/12.742 × 625 = 13,4 px antes do zoom
     (2,1% da Terra). O rótulo "água doce líquida · 273 km" + "menos de 1%" fica inteiro de 8,6 a 10,1 s.
   - **10,1–12,3 s**: fecho com o clipe 1 de volta, desfocado e lento: "Sua pergunta de ciência vira desenho animado ·
     grátis no inema.club".
   - "Fonte: USGS" fica no canto o tempo todo. Fonte do texto: Sora, com amarelo #FACC15 do DESIGN.md.
5. **Render**: `npx hyperframes render --quality looks` atrás do `flock` + `systemd-run MemoryMax=12G timeout 1800`.
   - Leva 17–20 s por render (4 renders no total).
   - Depois, `ffmpeg -crf 18` para a entrega.

Tempo total: ~50 min, quase tudo esperando o Codex (k1 ~2 min, k2 ~6 min) e o Kling (~4–5 min por clipe).

## Pontos fortes
- Visual de outro patamar em relação à demo vetorial: Terra fotográfica com nuvens girando, luz e reflexo do sol.
- A água sai do planeta e vira a esfera de verdade, com textura de líquido. Isso é o que vetor nenhum dá.
- Números e tamanhos continuam certos e nítidos, porque estão em código: anel exato de 10,9% e bolinha de 2,1%.
- Duração 12,3 s, 3,9 MB.
- A câmera nunca para e as transições têm motivo: dissolve no mesmo quadro, mergulho na esfera, a Terra volta no fecho.
- Barato e rápido: 75 créditos (~3% do saldo) e render de 18 s.

## Pontos fracos (honesto)
- O vídeo padrão do Kling vem com marca d'água. É preciso baixar pelo `urlWithoutWatermark`, senão aparece logo de
  terceiro.
- O dissolve do clipe 1 para o 2 volta a rotação da Terra alguns graus (o clipe 2 começa no mesmo quadro do 1).
  Num olhar atento dá para notar.
- Do zoom em diante, o fundo é uma foto parada. O movimento vem só da câmera e da camada em código. Funciona, mas um
  3º clipe (a esfera ondulando de perto) daria mais vida.
- No zoom de 4×, os fios de água ficam moles (vídeo de 1080p ampliado). O desfoque proposital disfarça isso.
- A IA não respeita escala sozinha. Os 10,9% só bateram porque pedi o tamanho em px e conferi. Em outro tema, a medida e
  a correção em código são obrigatórias.
- Sem música (o brief só aceita música feita em código; não fiz).

## O que dá para levar ao kit
- O padrão "IA faz a matéria, código faz a verdade":
  - clipe gerado para o fenômeno (água, fogo, nuvem);
  - medida do objeto no quadro (bbox do último quadro) e anel/régua/rótulo em código na escala exata.
- Quadro-chave 2 como EDIÇÃO do quadro 1 (`codex exec -i`) + Kling com primeiro e último quadro (`v2_6`, 1080p,
  `--input first_image=… --input tail_image=…`). Isso dá uma transição controlada barata (25 créditos).
- Baixar sempre pelo `urlWithoutWatermark`.
- A "esfera nítida sobre fundo desfocado": a mesma imagem com `clip-path: circle()`.

## Comandos para refazer
```bash
cd ~/projetos/ciencia-ilustrada/exemplos/estilos/04-hibrido-kling
# 1. quadros-chave (prompts completos no histórico; k2 com -i quadros-chave/k1-terra.png)
printf '%s' "$PROMPT" | timeout 900 codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox [-i quadros-chave/k1-terra.png] -
# 2. Kling (custa crédito!)
kling account
kling file_upload quadros-chave/k1-terra.png > clipes/upload-k1.json
kling image_to_video --model kling-video-v3_0_turbo --image "$URL_K1" --duration 5 --resolution 1080p --imageCount 1 "Locked-off static camera ... clouds drift ..." > clipes/submit-c1.json
kling image_to_video --model kling-video-v2_6 --input first_image="$URL_K1" --input tail_image="$URL_K2" --duration 5 --resolution 1080p --imageCount 1 --enable_audio false "Locked-off static camera ... streams of liquid blue water ... gathering into a small shimmering sphere ..." > clipes/submit-c2.json
kling query_tasks --poll 600 <generationId> > clipes/query-cN.json
# 3. baixar SEM marca d'água + 30 fps
for n in 1 2; do U=$(grep -o '"urlWithoutWatermark": "[^"]*"' clipes/query-c$n.json | head -1 | cut -d'"' -f4); curl -sL -o clipes/c$n-semmarca.mp4 "$U"
  ffmpeg -y -i clipes/c$n-semmarca.mp4 -an -vf fps=30 -c:v libx264 -crf 14 -g 30 -pix_fmt yuv420p clipes/c$n.mp4; done
ffmpeg -y -sseof -0.05 -i clipes/c2.mp4 -frames:v 1 -update 1 clipes/c2-ultimo.png
# 4. render + entrega
flock ~/.cache/ci-estilos-render.lock systemd-run --user --scope -q -p MemoryMax=12G timeout 1800 npx hyperframes render --quality looks --quiet -o build/render.mp4
ffmpeg -y -i build/render.mp4 -an -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -movflags +faststart amostra.mp4
ffmpeg -y -i amostra.mp4 -vf "select='eq(n\,36)+eq(n\,138)+eq(n\,192)+eq(n\,222)+eq(n\,270)+eq(n\,345)',scale=480:-1,tile=3x2" -frames:v 1 quadros.jpg
```
