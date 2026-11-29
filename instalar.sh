#!/usr/bin/env bash
# Instala o kit ciencia-ilustrada como skill do Claude Code e do Codex. Só COPIA arquivos: não baixa modelo nem pacote.
# Uso: bash instalar.sh            (destinos: ~/.claude/skills/ciencia-ilustrada e ~/.codex/skills/ciencia-ilustrada)
#      DESTINOS="/outra/pasta" bash instalar.sh
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
DESTINOS="${DESTINOS:-$HOME/.claude/skills $HOME/.codex/skills}"

copiar() {  # copia o kit sem .git, renders, áudio intermediário e caches
  local de="$1" para="$2"
  mkdir -p "$para"
  if command -v rsync >/dev/null; then
    rsync -a --delete --exclude '.git' --exclude '.hyperframes' --exclude '.render' --exclude 'node_modules' \
      --exclude '__pycache__' --exclude 'voz.wav' --exclude 'cache/' "$de/" "$para/"
  else
    (cd "$de" && tar --exclude .git --exclude .hyperframes --exclude .render --exclude node_modules \
      --exclude __pycache__ --exclude voz.wav --exclude cache -cf - .) | (cd "$para" && tar -xf -)
  fi
}

for d in $DESTINOS; do
  alvo="$d/ciencia-ilustrada"
  if [ -L "$alvo" ]; then echo "  · $alvo é um link: não mexi"; continue; fi
  copiar "$AQUI" "$alvo"
  echo "  ✓ skill copiada em $alvo"
done

echo
falta=0
command -v node >/dev/null   || { echo "  ✗ falta Node.js 22+ (https://nodejs.org)"; falta=1; }
command -v ffmpeg >/dev/null || { echo "  ✗ falta ffmpeg"; falta=1; }
python3 -c "import numpy, scipy, yaml" 2>/dev/null || { echo "  ✗ falta numpy/scipy/pyyaml (música e brief): python3 -m pip install numpy scipy pyyaml"; falta=1; }
[ "$falta" = 0 ] && echo "  ✓ Node, ffmpeg e Python prontos"
echo "  · HyperFrames: baixa sozinho no 1º 'npx hyperframes' (precisa de internet uma vez)."
echo "  · Voz local (opcional): inemavox com Chatterbox + Whisper. Sem ela, use montar.py --sem-voz (só legenda)."
echo "  · Teste: bash testar.sh   ·   Primeiro vídeo: cole prompts/guia-de-estilo.md numa sessão."
