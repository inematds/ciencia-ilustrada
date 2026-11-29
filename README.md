# Ciência ilustrada

[![Ciência ilustrada](guia/assets/banner.jpg)](https://inematds.github.io/ciencia-ilustrada/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

📖 **Guia (landing + como começar): https://inematds.github.io/ciencia-ilustrada/guia/**

## O que é

Kit aberto para transformar uma pergunta de ciência ("Quanta água existe na Terra?") num **vídeo explicativo ilustrado
em vetor 2D**, com um mascote próprio, a escala crescendo a partir de uma âncora que você reconhece, números com fonte
na tela, sua voz e legenda. Tudo é feito por código (HyperFrames) no seu computador: sem IA de imagem, sem API paga.

Para quem: criador de conteúdo e professor que usa o Claude Code ou o Codex e não programa. Você cola um pedido,
aprova o roteiro, aprova o visual e recebe o MP4 conferido.

**Diferença para os kits irmãos:** o `reel-ciencia-3d` faz reel vertical 3D (Three.js) do tipo "E se…?" e o
`video-explicativo` faz vídeo escuro de slides animados; o **ciencia-ilustrada** faz um **mundo ilustrado 2D com
mascote**, escala com âncora e **portões de aprovação** antes do render caro.

Veja o exemplo pronto: [`exemplos/agua/final/video-final.mp4`](exemplos/agua/final/video-final.mp4)
(57 s, 1920×1080, 3,4 MB, voz + legenda + música) e a [folha de contato](exemplos/agua/final/folha-final.jpg).

![folha de contato do exemplo](exemplos/agua/final/folha-final.jpg)

Manual da pasta vazia ao vídeo pronto: **[PLAYBOOK.md](PLAYBOOK.md)**.

## O que vem no kit

| Peça | Onde | Para quê |
|---|---|---|
| A skill | `SKILL.md` | o processo com os portões e as regras (o Claude Code/Codex segue isto) |
| Guia de estilo | `ESTILO.md` | paleta própria, tipografia arredondada, composição, animação e texto |
| Prompts | `prompts/guia-de-estilo.md`, `prompts/brief-exemplo.md` | o pedido para colar numa sessão e um brief modelo |
| Biblioteca | `componentes/` | `tokens.css` (cores e tipo), `base.css` (rótulo, legenda, selo, fonte, título, CTA), `ci.js` (câmera de escala que só afasta, mascote Pipo com expressões e poses, gotas em fluxo, estrelas com semente, legenda presa à voz), fontes e GSAP locais |
| Ferramentas | `ferramentas/` | `voz.py` (voz local + tempo por palavra), `montar.py` (relógio e legenda; também sem voz), `mezcla.py` (música em código + mistura −14 LUFS), `preparar.py`, `render.py` (render em trechos), `conferir.py`, `folha.py`, `validar_brief.py`, `validar_afirmacoes.py`, `checar-leitura.mjs`, `leitura.py` |
| Testes | `tests/` | brief, afirmações (número sem fonte = falha), tempo de leitura, legenda, conferência do MP4, câmera, fontes |
| Exemplo | `exemplos/agua/` | o vídeo inteiro, com brief, roteiro, storyboard, fontes, quadros de estilo, amostra, registro dos portões e conferência |
| Instalação | `instalar.sh`, `testar.sh` | copia a skill para o Claude Code e o Codex; roda os testes |

## O processo, do início ao fim

🧠 você · ⚙️ script · 🤖 Claude Code/Codex. Os passos com 🧠 são **portões**: nada segue sem a sua aprovação.

| # | Passo | Quem | Comando |
|---|---|---|---|
| 1 | Instalar a skill e conferir o computador | ⚙️ | `bash instalar.sh` |
| 2 | Escrever o brief (pergunta, idioma, duração, formato, voz ou só legenda, bloco CHAMADA, âncora) | 🧠 + 🤖 | `exemplos/<id>/brief.yaml` → `python3 ferramentas/validar_brief.py exemplos/<id>/brief.yaml` |
| 3 | Roteiro (uma frase por batida) + storyboard (uma linha por cena) | 🤖 | `roteiro.json`, `storyboard.md` |
| 4 | **Portão 1**: aprovar roteiro e storyboard | 🧠 | anotar em `PORTOES.md` |
| 5 | Afirmações e fontes: todo número com URL; conta própria = CÁLCULO | 🤖 | `afirmacoes-e-fontes.md` → `python3 ferramentas/validar_afirmacoes.py exemplos/<id>` |
| 6 | **Portão 2**: conferir as fontes | 🧠 | anotar em `PORTOES.md` |
| 7 | Voz com o tempo de cada palavra (ou pular: só legenda) | ⚙️ | `python3 ferramentas/voz.py --projeto exemplos/<id> exemplos/<id>/roteiro.json` |
| 8 | Relógio e legenda | ⚙️ | `python3 ferramentas/montar.py --projeto exemplos/<id>` (sem voz: `--sem-voz`) |
| 9 | Música em código + mistura | ⚙️ | `python3 ferramentas/mezcla.py --projeto exemplos/<id>` |
| 10 | Copiar a biblioteca e desenhar a página | ⚙️ + 🤖 | `python3 ferramentas/preparar.py --projeto exemplos/<id>` → `index.html` → `npx hyperframes check` |
| 11 | 3 quadros de estilo, os mesmos a 400 px (celular), amostra de ~10 s, tempo de leitura | 🤖 + ⚙️ | `npx hyperframes snapshot --at …`; `python3 ferramentas/render.py --projeto exemplos/<id> --amostra 24 34`; `node ferramentas/checar-leitura.mjs --project exemplos/<id>` |
| 12 | **Portão 3**: aprovar o visual | 🧠 | anotar em `PORTOES.md` |
| 13 | Render completo em trechos | ⚙️ | `python3 ferramentas/render.py --projeto exemplos/<id>` |
| 14 | Conferência automática (duração, resolução, fps, áudio, loudness, área segura, leitura, arquivos) | ⚙️ | `python3 ferramentas/conferir.py --projeto exemplos/<id>` |
| 15 | Folha de contato do MP4 (e versão celular) | ⚙️ | `python3 ferramentas/folha.py --projeto exemplos/<id> --celular` |
| 16 | **Portão 4**: olhar a folha e dizer "pronto" | 🧠 | só com `final/conferencia.json` em `"pronto": true` |
| 17 | Próximo vídeo: mesmo estilo, brief novo | 🧠 + 🤖 | copiar `exemplos/agua/` para `exemplos/<novo>/` e voltar ao passo 2 |

## Testes

```bash
bash testar.sh          # = python3 -m unittest discover -s tests -v
```
59 testes, sem render e sem GPU (~5 s). Os do `checar-leitura` precisam do Playwright com Chromium; sem ele, são pulados.

## O que ainda não está pronto

- **Vertical 9:16**: o brief aceita `formato: "9:16"` e o `ESTILO.md` descreve o layout, mas a biblioteca e o exemplo
  são 16:9 (posições em px para 1920×1080). Ainda não implementado nem testado.
- Vídeo só com legenda (`montar.py --sem-voz`): o relógio e a legenda têm teste; um vídeo inteiro sem voz ainda não foi renderizado.
- **Codex**: o `instalar.sh` copia a skill para `~/.codex/skills`, mas o processo inteiro só foi testado no Claude Code.

## Requisitos

Node.js 22+, ffmpeg, Python 3 com `numpy`, `scipy` e `pyyaml`. O HyperFrames baixa sozinho no primeiro `npx hyperframes`.
Voz (opcional): inemavox com Chatterbox e Whisper rodando local e um arquivo `.wav` da sua
voz (`VC_VOZ=/caminho/voz.wav`). Sem voz, o vídeo sai só com legenda e música (`montar.py --sem-voz`).

## Licença

MIT (`LICENSE`). Fontes Sora e Fredoka: SIL OFL 1.1. GSAP: licença padrão gratuita da GreenSock.
Material grátis no **inema.club**.
