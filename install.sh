#!/usr/bin/env bash
set -euo pipefail

HERE="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
DESKTOP_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/applications"

link_launcher() {
  local link="$1"
  if [[ -L "$link" ]]; then
    if [[ "$(readlink "$link")" != "$HERE/fseek-app" ]]; then
      printf 'Existing launcher points elsewhere: %s\n' "$link" >&2
      exit 1
    fi
  elif [[ -e "$link" ]]; then
    printf 'Existing file blocks launcher symlink: %s\n' "$link" >&2
    exit 1
  else
    ln -s "$HERE/fseek-app" "$link"
  fi
}

install -d "$DESKTOP_DIR" "$HOME/bin" "$HOME/.local/bin"
link_launcher "$HOME/bin/fseek-app"
link_launcher "$HOME/.local/bin/fseek-app"
sed -e "s|^Exec=.*|Exec=$HOME/bin/fseek-app|" \
    -e "s|^Icon=.*|Icon=$HERE/fseek-icon.png|" \
    "$HERE/fseek-app.desktop" > "$DESKTOP_DIR/fseek-app.desktop"
printf 'ASISTS installed from %s\n' "$HERE"
