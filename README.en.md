# Illustrated science

[![Illustrated science](guia/assets/banner-en.jpg)](https://inematds.github.io/ciencia-ilustrada/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

📖 **Guide (landing + getting started): https://inematds.github.io/ciencia-ilustrada/guia/en/**

## What it is

An open kit that turns a science question ("How much water is there on Earth?") into an **illustrated 2D vector
explainer video**, with its own mascot, a scale that grows from an anchor you recognize, numbers with their source
on screen, your voice and captions. Everything is made with code (HyperFrames) on your computer: no image AI, no paid API.

Who it is for: content creators and teachers who use Claude Code or Codex and don't program. You paste a request,
approve the script, approve the visuals and get the checked MP4.

**How it differs from the sibling kits:** `reel-ciencia-3d` makes a vertical 3D reel (Three.js) of the "What if…?" kind and
`video-explicativo` makes a dark video of animated slides; **ciencia-ilustrada** makes an **illustrated 2D world with a
mascot**, a scale with an anchor and **approval gates** before the expensive render.

See the finished example: [`exemplos/agua/final/video-final.mp4`](exemplos/agua/final/video-final.mp4)
(57 s, 1920×1080, 3.4 MB, voice + captions + music) and the [contact sheet](exemplos/agua/final/folha-final.jpg).

![contact sheet of the example](exemplos/agua/final/folha-final.jpg)

Manual from an empty folder to the finished video: **[PLAYBOOK.md](PLAYBOOK.md)** (in Portuguese).

## What's in the kit

| Piece | Where | What for |
|---|---|---|
| The skill | `SKILL.md` | the process with its gates and rules (Claude Code/Codex follows this) |
| Style guide | `ESTILO.md` | own palette, rounded typography, composition, animation and text |
| Prompts | `prompts/guia-de-estilo.md`, `prompts/brief-exemplo.md` | the request to paste into a session and a model brief |
| Library | `componentes/` | `tokens.css` (colors and type), `base.css` (label, caption, badge, source, title, CTA), `ci.js` (scale camera that only zooms out, Pipo mascot with expressions and poses, flowing drops, seeded stars, caption synced to the voice), local fonts and GSAP |
| Tools | `ferramentas/` | `voz.py` (local voice + per-word timing), `montar.py` (clock and captions; also without voice), `mezcla.py` (music in code + −14 LUFS mix), `preparar.py`, `render.py` (render in segments), `conferir.py`, `folha.py`, `validar_brief.py`, `validar_afirmacoes.py`, `checar-leitura.mjs`, `leitura.py` |
| Tests | `tests/` | brief, claims (number without a source = failure), reading time, captions, MP4 check, camera, fonts |
| Example | `exemplos/agua/` | the whole video, with brief, script, storyboard, sources, style frames, sample, gate log and check |
| Installation | `instalar.sh`, `testar.sh` | copies the skill to Claude Code and Codex; runs the tests |

## The process, from start to finish

🧠 you · ⚙️ script · 🤖 Claude Code/Codex. Steps marked 🧠 are **gates**: nothing moves forward without your approval.

| # | Step | Who | Command |
|---|---|---|---|
| 1 | Install the skill and check the computer | ⚙️ | `bash instalar.sh` |
| 2 | Write the brief (question, language, duration, format, voice or captions only, CHAMADA block, anchor) | 🧠 + 🤖 | `exemplos/<id>/brief.yaml` → `python3 ferramentas/validar_brief.py exemplos/<id>/brief.yaml` |
| 3 | Script (one sentence per beat) + storyboard (one line per scene) | 🤖 | `roteiro.json`, `storyboard.md` |
| 4 | **Gate 1**: approve script and storyboard | 🧠 | record in `PORTOES.md` |
| 5 | Claims and sources: every number with a URL; your own math = CÁLCULO | 🤖 | `afirmacoes-e-fontes.md` → `python3 ferramentas/validar_afirmacoes.py exemplos/<id>` |
| 6 | **Gate 2**: check the sources | 🧠 | record in `PORTOES.md` |
| 7 | Voice with the timing of each word (or skip: captions only) | ⚙️ | `python3 ferramentas/voz.py --projeto exemplos/<id> exemplos/<id>/roteiro.json` |
| 8 | Clock and captions | ⚙️ | `python3 ferramentas/montar.py --projeto exemplos/<id>` (no voice: `--sem-voz`) |
| 9 | Music in code + mix | ⚙️ | `python3 ferramentas/mezcla.py --projeto exemplos/<id>` |
| 10 | Copy the library and design the page | ⚙️ + 🤖 | `python3 ferramentas/preparar.py --projeto exemplos/<id>` → `index.html` → `npx hyperframes check` |
| 11 | 3 style frames, the same ones at 400 px (phone), ~10 s sample, reading time | 🤖 + ⚙️ | `npx hyperframes snapshot --at …`; `python3 ferramentas/render.py --projeto exemplos/<id> --amostra 24 34`; `node ferramentas/checar-leitura.mjs --project exemplos/<id>` |
| 12 | **Gate 3**: approve the visuals | 🧠 | record in `PORTOES.md` |
| 13 | Full render in segments | ⚙️ | `python3 ferramentas/render.py --projeto exemplos/<id>` |
| 14 | Automatic check (duration, resolution, fps, audio, loudness, safe area, reading, files) | ⚙️ | `python3 ferramentas/conferir.py --projeto exemplos/<id>` |
| 15 | Contact sheet of the MP4 (and phone version) | ⚙️ | `python3 ferramentas/folha.py --projeto exemplos/<id> --celular` |
| 16 | **Gate 4**: look at the sheet and say "done" | 🧠 | only with `final/conferencia.json` at `"pronto": true` |
| 17 | Next video: same style, new brief | 🧠 + 🤖 | copy `exemplos/agua/` to `exemplos/<novo>/` and go back to step 2 |

## Tests

```bash
bash testar.sh          # = python3 -m unittest discover -s tests -v
```
59 tests, no render and no GPU (~5 s). The `checar-leitura` ones need Playwright with Chromium; without it, they are skipped.

## What is not ready yet

- **Vertical 9:16**: the brief accepts `formato: "9:16"` and `ESTILO.md` describes the layout, but the library and the example
  are 16:9 (px positions for 1920×1080). Not yet implemented or tested.
- Captions-only video (`montar.py --sem-voz`): the clock and captions are tested; a whole video without voice has not been rendered yet.
- **Codex**: `instalar.sh` copies the skill to `~/.codex/skills`, but the whole process has only been tested in Claude Code.

## Requirements

Node.js 22+, ffmpeg, Python 3 with `numpy`, `scipy` and `pyyaml`. HyperFrames downloads itself on the first `npx hyperframes`.
Voice (optional): inemavox with Chatterbox and Whisper running locally and a `.wav` file of your
voice (`VC_VOZ=/caminho/voz.wav`). Without voice, the video comes out with captions and music only (`montar.py --sem-voz`).

## License

MIT (`LICENSE`). Sora and Fredoka fonts: SIL OFL 1.1. GSAP: GreenSock's free standard license.
Free material at **inema.club**.
