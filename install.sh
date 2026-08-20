#!/usr/bin/env bash
# roll-call installer. Symlinks only — nothing is copied, so `git pull` updates
# your themes and scripts in place. Re-runnable.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="${ROLL_CALL_BIN:-$HOME/.local/bin}"
THEME_DIR="$HOME/.claude/themes"
KITTY_CONF="${KITTY_CONFIG_DIRECTORY:-$HOME/.config/kitty}/kitty.conf"

say() { printf '  %s\n' "$1"; }

mkdir -p "$BIN_DIR" "$THEME_DIR"

say "linking scripts into $BIN_DIR"
for script in spawn-agent roster; do
  ln -sf "$ROOT/bin/$script" "$BIN_DIR/$script"
done

say "linking crew themes into $THEME_DIR"
for theme in "$ROOT"/plugins/crew-themes/themes/*.json; do
  ln -sf "$theme" "$THEME_DIR/$(basename "$theme")"
done

INCLUDE="include $ROOT/kitty/crew.conf"
if [[ -f "$KITTY_CONF" ]] && grep -qF "$INCLUDE" "$KITTY_CONF"; then
  say "kitty.conf already includes crew.conf"
else
  mkdir -p "$(dirname "$KITTY_CONF")"
  printf '\n# roll-call\n%s\n' "$INCLUDE" >> "$KITTY_CONF"
  say "appended include to $KITTY_CONF"
fi

echo
say "done. restart kitty, then press cmd+shift+n."
case ":$PATH:" in
  *":$BIN_DIR:"*) ;;
  *) say "note: $BIN_DIR is not on your PATH — add it to use \`roster\` directly." ;;
esac
