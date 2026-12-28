#!/bin/bash
# compile every icon file and the renderer
set -e
for f in ${@:-*.cpp}; do g++ -O3 -march=native -ffast-math -fopenmp -std=c++17 -w -c $f -o ../raw/${f%.cpp}.o & [ $(jobs -p | wc -l) -ge 2 ] && wait; done; wait
g++ -fopenmp ../raw/*.o -o ../raw/vetrina
