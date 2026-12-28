#!/bin/sh
# Installa il tema icone Vetrina per l'utente corrente (niente root).
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
DEST="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
PRIMA="${XDG_CONFIG_HOME:-$HOME/.config}/vetrina-tema-precedente"
[ -f "$DIR/Vetrina/index.theme" ] || { echo "Non trovo la cartella Vetrina accanto a questo script."; exit 1; }
mkdir -p "$DEST" "$(dirname "$PRIMA")"
if [ -d "$DEST/Vetrina" ]; then rm -rf "$DEST/Vetrina"; fi
cp -a "$DIR/Vetrina" "$DEST/"
if command -v gtk-update-icon-cache >/dev/null 2>&1; then gtk-update-icon-cache -f -t "$DEST/Vetrina" >/dev/null 2>&1 || true; fi
attiva() { # schema
  command -v gsettings >/dev/null 2>&1 || return 0
  ora="$(gsettings get "$1" icon-theme 2>/dev/null)" || return 0
  ora="$(printf %s "$ora" | tr -d "'")"
  [ -n "$ora" ] || return 0
  if [ "$ora" != Vetrina ]; then
    if [ -f "$PRIMA" ]; then grep -v "^$1 " "$PRIMA" > "$PRIMA.tmp" || true; mv "$PRIMA.tmp" "$PRIMA"; fi
    echo "$1 $ora" >> "$PRIMA"
  fi
  gsettings set "$1" icon-theme Vetrina && echo "Attivato ($1)"
}
attiva org.gnome.desktop.interface
attiva org.cinnamon.desktop.interface
echo "Tema Vetrina installato in $DEST/Vetrina"
echo "Se qualche icona resta vecchia, esci dalla sessione e rientra."
