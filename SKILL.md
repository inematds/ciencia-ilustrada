---
name: ciencia-ilustrada
version: 1.0.0
description: Pergunta de ciência ("Quanta água existe na Terra?") vira vídeo explicativo ILUSTRADO em vetor 2D, com mascote próprio (Pipo), zoom de escala com uma âncora reconhecível, números com fonte na tela, voz local e legenda, renderizado por código no HyperFrames (16:9 1920×1080 30 fps; 9:16 ainda não implementado). Tem portões de aprovação antes do render. Gatilho: "ciência ilustrada", "vídeo ilustrado de ciência", "explica com desenho e mascote", "vídeo de escala (do copo ao planeta)", "/ciencia-ilustrada".
---

# ciencia-ilustrada

Você é o estúdio; quem pede é o diretor (🧠). O diretor decide o tema, aprova o roteiro, aprova o visual e julga o
resultado. Você (🤖) pesquisa, escreve, desenha em SVG, anima e confere. Os scripts (⚙️) fazem voz, legenda, música,
render e conferência. Nada aqui usa API paga nem IA de imagem/vídeo: o desenho é código (SVG + GSAP no HyperFrames).

Antes de desenhar, leia `ESTILO.md` (paleta, tipo, composição, animação e texto). Antes de escrever HTML do HyperFrames,
leia as skills `hyperframes`, `hyperframes-core`, `hyperframes-cli` e `hyperframes-animation`.

## Onde rodar os comandos

Os comandos abaixo são relativos à pasta do kit. Com a skill instalada, rode a partir dela e aponte `--projeto` para a
pasta do vídeo do usuário, por exemplo:
`K=~/.claude/skills/ciencia-ilustrada; python3 $K/ferramentas/montar.py --projeto ~/videos/ceu-azul`
(no Codex: `K=~/.codex/skills/ciencia-ilustrada`). O `preparar.py` copia `componentes/` para dentro da pasta do vídeo.

Formato: **16:9 pronto**. 9:16 está no brief e no `ESTILO.md`, mas ainda não implementado na biblioteca: avise o usuário.

## O processo (portões obrigatórios: não pule nenhum 🧠)

| # | Passo | Quem | Comando / saída |
|---|---|---|---|
| 1 | **Brief**: pergunta, idioma, duração, formato, voz ou só legenda, bloco CHAMADA, âncora e degraus da escala | 🧠 + 🤖 | `exemplos/<id>/brief.yaml` → `python3 ferramentas/validar_brief.py exemplos/<id>/brief.yaml` |
| 2 | **Roteiro** (uma frase por batida, número por extenso na fala e em algarismo no `tela`) + **storyboard** compacto (uma linha por cena, coluna `escala`) | 🤖 escreve · 🧠 **aprova** | `roteiro.json`, `storyboard.md`; decisão em `PORTOES.md` |
| 3 | **Afirmações e fontes**: todo número com URL de órgão/artigo confiável; conta própria = CÁLCULO com a conta escrita; nunca inventar | 🤖 pesquisa · 🧠 confere | `afirmacoes-e-fontes.md` → `python3 ferramentas/validar_afirmacoes.py exemplos/<id>` |
| 4 | Voz + relógio + música | ⚙️ | `python3 ferramentas/voz.py --projeto exemplos/<id> exemplos/<id>/roteiro.json` → `python3 ferramentas/montar.py --projeto exemplos/<id>` (sem voz: `--sem-voz`) → `python3 ferramentas/mezcla.py --projeto exemplos/<id>` |
| 5 | Página (`index.html`) com a biblioteca | 🤖 | `python3 ferramentas/preparar.py --projeto exemplos/<id>`; depois `npx hyperframes check` = 0 erros |
| 6 | **3 quadros de estilo + amostra animada de ~10 s** + teste de celular (quadros a 400 px) + tempo de leitura | 🤖 tira · 🧠 **aprova** | `npx hyperframes snapshot --at …` → `estilo/quadro-1..3.png`; `python3 ferramentas/render.py --projeto exemplos/<id> --amostra A B`; `node ferramentas/checar-leitura.mjs --project exemplos/<id>` |
| 7 | **Render completo** em trechos + **conferência** | ⚙️ | `python3 ferramentas/render.py --projeto exemplos/<id>` → `python3 ferramentas/conferir.py --projeto exemplos/<id>` → `python3 ferramentas/folha.py --projeto exemplos/<id> --celular` |
| 8 | Julgar a folha de contato do MP4 e dizer "pronto" | 🧠 | só com `final/conferencia.json` em `"pronto": true` |
| 9 | Próximo vídeo: mesmo `ESTILO.md`, mesmos componentes, brief novo | 🧠 + 🤖 | copie `exemplos/agua/` para `exemplos/<novo>/` e troque o conteúdo |

Sem pessoa nos portões (modo automático): você julga olhando as imagens com Read (não só gerando) e registra em
`PORTOES.md` o que viu, o que corrigiu e a decisão. Corrija **uma coisa por vez** e olhe de novo.

## Como montar a página (passo 5)

Copie `exemplos/agua/index.html` e troque o conteúdo. Estrutura:

- **Arte** em `<div class="cena" id="arte-…">` com SVG 1920×1080. O mundo da escala fica num único `<g id="cam">`;
  cada degrau é desenhado no seu tamanho natural e **aninhado** dentro do degrau seguinte, menor
  (`transform="translate(960 540) scale(0.25) translate(-960 -540)"`), exatamente no lugar da âncora.
- **Texto** só na camada de tela `#tela`, num `<div id="cena-<id>">` por cena do storyboard: rótulos (`.rotulo`),
  guias (`.guia`), selo de escala (`.selo`), fonte (`.fonte`), título (`.titulo`), CTA (`.cta`). A legenda (`#leg`) é
  montada sozinha a partir de `js/tempos.js`.
- **Tempo**: `CI.quando('frase@palavra+0.3')` — o tempo vem da voz. Nada de número de segundo solto quando há uma palavra.
- **Peças** (`componentes/ci.js`): `CI.cena`, `CI.mostrar`, `CI.camera` (só afasta; recusa aproximar), `CI.fluxo`
  (gotas/partículas por um caminho), `CI.mascote` + `CI.expressao` / `CI.pose` / `CI.piscar` / `CI.olhar`,
  `CI.estrelas` (com semente), `CI.legenda`, `CI.cor('--token')`.
- Um timeline GSAP pausado, registrado em `window.__timelines['main']`. Nada de `Math.random()` sem semente, relógio ou rede.

## Regras duras

- **Sem fonte, não entra** (nem na tela, nem na voz). "Cerca de" quando a fonte arredonda. Nunca aumente a afirmação.
- Cena fora de escala leva o selo **"esquemático — fora de escala"** na tela; cena desenhada na proporção certa leva
  **"em escala"** (e a conta da proporção em `afirmacoes-e-fontes.md`).
- A câmera de escala **só se afasta**, com a âncora parada; para ver algo de perto, corte (dissolve) para outra cena.
- Causa antes de consequência: o que provoca aparece/move primeiro, o resultado depois.
- Texto: rótulo curto perto do objeto; legenda separada dos rótulos; todo texto passa no `checar-leitura.mjs`;
  todo quadro de estilo é olhado a 400 px de largura.
- Fecho: "grátis no inema.club" (sem pedir comentário, palavra ou link). Nunca a palavra "morte".
- Voz só local (inemavox Chatterbox + Whisper). Música feita em código ou trilha local com licença. Nenhuma API, nenhuma chave.
- Não instale modelo, torch, whisper nem imagem docker: se faltar algo da voz, pare essa parte e use `--sem-voz`.
- Material de terceiros: estilo, mascote, paleta, texto e composições são próprios do kit. Não copie paleta, personagem,
  tema ou texto de canal, curso ou comunidade de outra pessoa.

## Pegadinhas

- Número na fala: por extenso no `texto`, algarismo no `tela` (o Whisper ouve "96,5%" — o `voz.py` aceita as duas formas).
- Frase que já está escrita na tela (o título da capa): `"legenda": false` no roteiro.
- Rótulos e legenda fora da câmera: o tamanho não muda com o zoom; calcule a posição no momento em que a câmera para.
- Script, fonte ou imagem fora da pasta do vídeo some no render: rode `preparar.py` (copia `componentes/` para dentro).
- `loudnorm` + `apad` no mesmo filtro corta ~0,1 s: o `mezcla.py` faz em dois passos.
- Emendar trechos com som estala: o `render.py` emenda só a imagem e põe o som uma vez.
