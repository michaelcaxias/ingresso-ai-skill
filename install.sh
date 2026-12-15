#!/usr/bin/env bash
# Copia a skill para o Claude Code e para o Codex (Linux e macOS).
set -euo pipefail
origem="$(cd "$(dirname "$0")" && pwd)/skills/ingresso-rapido"
for base in "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills" "$HOME/.agents/skills"; do
  destino="$base/ingresso-rapido"
  if [ -e "$destino" ]; then
    echo "Já existe: $destino (apague antes de reinstalar)"
    continue
  fi
  mkdir -p "$base"
  cp -R "$origem" "$destino"
  echo "Instalado em $destino"
done
