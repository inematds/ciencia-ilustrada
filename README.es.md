# Ciencia ilustrada

[![Ciencia ilustrada](guia/assets/banner-es.jpg)](https://inematds.github.io/ciencia-ilustrada/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

📖 **Guía (landing + cómo empezar): https://inematds.github.io/ciencia-ilustrada/guia/es/**

## Qué es

Kit abierto para convertir una pregunta de ciencia ("¿Cuánta agua hay en la Tierra?") en un **video explicativo ilustrado
en vector 2D**, con una mascota propia, la escala creciendo a partir de un ancla que reconoces, números con fuente
en pantalla, tu voz y subtítulos. Todo se hace con código (HyperFrames) en tu computadora: sin IA de imagen, sin API de pago.

Para quién: creadores de contenido y docentes que usan Claude Code o Codex y no programan. Pegas un pedido,
apruebas el guion, apruebas lo visual y recibes el MP4 verificado.

**Diferencia con los kits hermanos:** `reel-ciencia-3d` hace reels verticales 3D (Three.js) del tipo "¿Y si…?" y
`video-explicativo` hace videos oscuros de diapositivas animadas; **ciencia-ilustrada** hace un **mundo ilustrado 2D con
mascota**, escala con ancla y **controles de aprobación** antes del render costoso.

Mira el ejemplo listo: [`exemplos/agua/final/video-final.mp4`](exemplos/agua/final/video-final.mp4)
(57 s, 1920×1080, 3,4 MB, voz + subtítulos + música) y la [hoja de contactos](exemplos/agua/final/folha-final.jpg).

![hoja de contactos del ejemplo](exemplos/agua/final/folha-final.jpg)

Manual desde la carpeta vacía hasta el video listo: **[PLAYBOOK.md](PLAYBOOK.md)** (en portugués).

## Qué incluye el kit

| Pieza | Dónde | Para qué |
|---|---|---|
| La skill | `SKILL.md` | el proceso con los controles y las reglas (Claude Code/Codex sigue esto) |
| Guía de estilo | `ESTILO.md` | paleta propia, tipografía redondeada, composición, animación y texto |
| Prompts | `prompts/guia-de-estilo.md`, `prompts/brief-exemplo.md` | el pedido para pegar en una sesión y un brief modelo |
| Biblioteca | `componentes/` | `tokens.css` (colores y tipografía), `base.css` (rótulo, subtítulos, sello, fuente, título, CTA), `ci.js` (cámara de escala que solo se aleja, mascota Pipo con expresiones y poses, gotas en flujo, estrellas con semilla, subtítulos sincronizados con la voz), fuentes y GSAP locales |
| Herramientas | `ferramentas/` | `voz.py` (voz local + tiempo por palabra), `montar.py` (reloj y subtítulos; también sin voz), `mezcla.py` (música en código + mezcla −14 LUFS), `preparar.py`, `render.py` (render por tramos), `conferir.py`, `folha.py`, `validar_brief.py`, `validar_afirmacoes.py`, `checar-leitura.mjs`, `leitura.py` |
| Pruebas | `tests/` | brief, afirmaciones (número sin fuente = falla), tiempo de lectura, subtítulos, verificación del MP4, cámara, fuentes |
| Ejemplo | `exemplos/agua/` | el video completo, con brief, guion, storyboard, fuentes, cuadros de estilo, muestra, registro de los controles y verificación |
| Instalación | `instalar.sh`, `testar.sh` | copia la skill a Claude Code y Codex; ejecuta las pruebas |

## El proceso, de principio a fin

🧠 tú · ⚙️ script · 🤖 Claude Code/Codex. Los pasos con 🧠 son **controles**: nada avanza sin tu aprobación.

| # | Paso | Quién | Comando |
|---|---|---|---|
| 1 | Instalar la skill y revisar la computadora | ⚙️ | `bash instalar.sh` |
| 2 | Escribir el brief (pregunta, idioma, duración, formato, voz o solo subtítulos, bloque CHAMADA, ancla) | 🧠 + 🤖 | `exemplos/<id>/brief.yaml` → `python3 ferramentas/validar_brief.py exemplos/<id>/brief.yaml` |
| 3 | Guion (una frase por pulso) + storyboard (una línea por escena) | 🤖 | `roteiro.json`, `storyboard.md` |
| 4 | **Control 1**: aprobar guion y storyboard | 🧠 | anotar en `PORTOES.md` |
| 5 | Afirmaciones y fuentes: todo número con URL; cuenta propia = CÁLCULO | 🤖 | `afirmacoes-e-fontes.md` → `python3 ferramentas/validar_afirmacoes.py exemplos/<id>` |
| 6 | **Control 2**: revisar las fuentes | 🧠 | anotar en `PORTOES.md` |
| 7 | Voz con el tiempo de cada palabra (u omitir: solo subtítulos) | ⚙️ | `python3 ferramentas/voz.py --projeto exemplos/<id> exemplos/<id>/roteiro.json` |
| 8 | Reloj y subtítulos | ⚙️ | `python3 ferramentas/montar.py --projeto exemplos/<id>` (sin voz: `--sem-voz`) |
| 9 | Música en código + mezcla | ⚙️ | `python3 ferramentas/mezcla.py --projeto exemplos/<id>` |
| 10 | Copiar la biblioteca y diseñar la página | ⚙️ + 🤖 | `python3 ferramentas/preparar.py --projeto exemplos/<id>` → `index.html` → `npx hyperframes check` |
| 11 | 3 cuadros de estilo, los mismos a 400 px (celular), muestra de ~10 s, tiempo de lectura | 🤖 + ⚙️ | `npx hyperframes snapshot --at …`; `python3 ferramentas/render.py --projeto exemplos/<id> --amostra 24 34`; `node ferramentas/checar-leitura.mjs --project exemplos/<id>` |
| 12 | **Control 3**: aprobar lo visual | 🧠 | anotar en `PORTOES.md` |
| 13 | Render completo por tramos | ⚙️ | `python3 ferramentas/render.py --projeto exemplos/<id>` |
| 14 | Verificación automática (duración, resolución, fps, audio, loudness, área segura, lectura, archivos) | ⚙️ | `python3 ferramentas/conferir.py --projeto exemplos/<id>` |
| 15 | Hoja de contactos del MP4 (y versión celular) | ⚙️ | `python3 ferramentas/folha.py --projeto exemplos/<id> --celular` |
| 16 | **Control 4**: mirar la hoja y decir "listo" | 🧠 | solo con `final/conferencia.json` en `"pronto": true` |
| 17 | Próximo video: mismo estilo, brief nuevo | 🧠 + 🤖 | copiar `exemplos/agua/` a `exemplos/<novo>/` y volver al paso 2 |

## Pruebas

```bash
bash testar.sh          # = python3 -m unittest discover -s tests -v
```
59 pruebas, sin render y sin GPU (~5 s). Las de `checar-leitura` necesitan Playwright con Chromium; sin él, se omiten.

## Lo que todavía no está listo

- **Vertical 9:16**: el brief acepta `formato: "9:16"` y `ESTILO.md` describe el layout, pero la biblioteca y el ejemplo
  son 16:9 (posiciones en px para 1920×1080). Todavía no está implementado ni probado.
- Video solo con subtítulos (`montar.py --sem-voz`): el reloj y los subtítulos tienen prueba; todavía no se ha renderizado un video completo sin voz.
- **Codex**: `instalar.sh` copia la skill a `~/.codex/skills`, pero el proceso completo solo se probó en Claude Code.

## Requisitos

Node.js 22+, ffmpeg, Python 3 con `numpy`, `scipy` y `pyyaml`. HyperFrames se descarga solo en el primer `npx hyperframes`.
Voz (opcional): inemavox con Chatterbox y Whisper ejecutándose en local y un archivo `.wav` de tu
voz (`VC_VOZ=/caminho/voz.wav`). Sin voz, el video sale solo con subtítulos y música (`montar.py --sem-voz`).

## Licencia

MIT (`LICENSE`). Fuentes Sora y Fredoka: SIL OFL 1.1. GSAP: licencia estándar gratuita de GreenSock.
Material gratis en **inema.club**.
