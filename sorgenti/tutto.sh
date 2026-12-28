#!/bin/sh
# Rigenera il tema da zero (circa 40 minuti su un PC con 2 core).
set -e
mkdir -p ../assets ../raw
python3 assets.py
bash ./build.sh
for i in $(../raw/vetrina); do echo "$i"; ../raw/vetrina 512 72 "$i"; done
python3 theme.py
