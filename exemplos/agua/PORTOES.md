# Registro dos portões — exemplo "agua"

Neste exemplo não havia uma pessoa nos portões: quem construiu o kit julgou cada portão olhando os arquivos
(as imagens foram abertas e vistas, não só geradas) e registrou a decisão aqui, com data.

## Portão 1 — roteiro + storyboard (29/11/2026)
- Arquivos: `roteiro.json` (7 blocos, 15 frases, 141 palavras), `storyboard.md` (7 cenas).
- Conferido: a 1ª frase é a pergunta do título (formato `pergunta` do bloco CHAMADA); sem "Imagine…/Neste vídeo…";
  todo número da fala tem algarismo no campo `tela` e um id de afirmação; CTA "grátis no inema.club", sem pedir comentário;
  a câmera só se afasta (copo → casa → cidade → planeta → esfera), sem aproximar a mesma imagem.
- Ajuste antes de aprovar: a capa e a cena do copo passaram a ter o MESMO enquadramento (antes a cena do copo seria um
  close, o que exigiria aproximar a câmera depois da capa).
- Decisão: **APROVADO**.

## Portão 2 — afirmações e fontes (29/11/2026)
- `python3 ferramentas/validar_afirmacoes.py exemplos/agua` → "afirmações OK: todo número da tela tem fonte".
- Os números vieram da página da USGS lida em 29/11/2026 (1.386 milhões de km³, esfera de 1.385 km, 96,5% nos oceanos)
  e da ficha da NASA (raio médio 6.371,0 km). A esfera de água doce e líquida (273 km) e o "menos de 1%" são CÁLCULO
  sobre a tabela da USGS, com a conta escrita. Nenhum número nas cenas copo/casa/cidade.
- Decisão: **APROVADO**.

## Portão 3 — três quadros de estilo + amostra animada (29/11/2026)
- Quadros: `estilo/quadro-1.png` (capa, 2 s), `estilo/quadro-2.png` (casa, 12,6 s), `estilo/quadro-3.png` (esfera em
  escala, 35,6 s). Amostra: `amostra.mp4` (23,3–33,3 s, a cena em que a água sai do planeta e vira a esfera).
- Primeira rodada (prévia, não guardada) REPROVADA em 4 pontos, corrigidos um a um:
  1. o rótulo "Terra: 12.742 km" encostava no selo de escala → selo encurtado para "em escala" e rótulo movido;
  2. o cartão do CTA passava da área de ação (90%) à direita → movido para x = 1060;
  3. a legenda repetia o título no quadro 0 → frase "abre" com `"legenda": false`;
  4. um anel de sombra no planeta parecia uma faixa → retirado.
- Celular (`estilo/celular-400px.png`, os 3 quadros reduzidos a 400 px): título, legenda e rótulos principais legíveis;
  selo, fonte e a 2ª linha dos rótulos ficavam pequenos demais → subiram para 34 / 32 / 38 px no `tokens.css`/`base.css`.
- Amostra olhada quadro a quadro (1 por segundo): as gotas saem ANTES do mar secar e da esfera crescer (causa → consequência),
  a esfera para no tamanho em escala, sem quique.
- `checar-leitura.mjs`: achou "represa" 1,4 s (precisa 1,5 s) → segurada até `afaste+0.5`; depois 28 textos, 0 curtos.
- Decisão: **APROVADO** para o render completo.

## Portão 4 — render completo + conferência (29/11/2026)
- 1ª versão (58,0 s) passou na conferência, mas uma revisão de fora achou **2 s de silêncio** depois de "A casa puxa da
  caixa d'água": o Whisper ouviu "d 'água" separado, a última palavra ficou sem par e o tempo dela foi esticado até o fim
  do arquivo (respiração/ruído do TTS). Correção: `_alinhar.py` não estica mais a palavra do fim; voz da frase refeita
  (`voz.py --refazer --frase casa1`), respiro de 1,1 s depois dela (`pausa_depois`) para a câmera terminar de afastar;
  rótulo "caixa d'água" segurado até a próxima frase. Quadros de estilo, amostra e vídeo refeitos.
- `python3 ferramentas/render.py --projeto exemplos/agua`: 5 trechos de 12 s (cada um com `systemd-run -p MemoryMax=12G` +
  `timeout`, na fila `fila-vaga render`), imagem emendada sem o som dos trechos, som final posto uma vez.
- `python3 ferramentas/conferir.py --projeto exemplos/agua` → **PRONTO** (8 de 8 itens; ver `final/conferencia.json`):
  56,9 s · 1920×1080 · 30 fps (1707 quadros) · −14,0 LUFS, pico −1,4 dBTP · 28 textos com tempo de leitura ·
  53 caixas de texto dentro da área segura · nenhum arquivo faltando.
- `final/folha-final.jpg` e `final/folha-celular.jpg` (um quadro do meio de cada cena, tirado do MP4) olhadas: as 7 cenas
  aparecem na ordem do storyboard, com o selo certo e a fonte nas cenas com número; legíveis a 400 px. Quadro extra a
  15,8 s conferido: "rio" e "represa" no lugar.
- Decisão: **PRONTO**.
