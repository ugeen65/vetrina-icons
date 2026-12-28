#!/bin/sh
# Rimette il tema di icone che avevi prima e toglie Vetrina.
DEST="${XDG_DATA_HOME:-$HOME/.local/share}/icons/Vetrina"
PRIMA="${XDG_CONFIG_HOME:-$HOME/.config}/vetrina-tema-precedente"
for s in org.gnome.desktop.interface org.cinnamon.desktop.interface; do
  [ "$(gsettings get $s icon-theme 2>/dev/null)" = "'Vetrina'" ] || continue
  t="$([ -f "$PRIMA" ] && sed -n "s/^$s //p" "$PRIMA" | tail -n 1)"
  if [ -n "$t" ]; then gsettings set $s icon-theme "$t"; else gsettings reset $s icon-theme; fi
done
rm -rf "$DEST"; rm -f "$PRIMA"
echo "Vetrina rimosso."
