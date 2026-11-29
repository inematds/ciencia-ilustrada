#!/usr/bin/env bash
# Roda a suíte de testes do kit (não renderiza vídeo, não usa GPU, não usa internet).
# Uso: bash testar.sh
set -euo pipefail
cd "$(dirname "$0")"
python3 -m unittest discover -s tests -v
