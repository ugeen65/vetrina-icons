# Vetrina Icons

Photographic icon theme for Linux (GNOME and Cinnamon). Every icon is a 3D object "photographed"
in a virtual studio: lights, reflections, glass, metal, wood and shadows are path traced.
No background plates. All drawings are original. [Leggimi in italiano](LEGGIMI.md)

![All the icons](screenshots/icons.png)

## Install
1. Download [Vetrina-icone.tar.gz](https://github.com/ugeen65/vetrina-icons/raw/main/Vetrina-icone.tar.gz) (45 MB)
2. In a terminal, in the folder where you saved it:
```
tar xzf Vetrina-icone.tar.gz
cd Vetrina-icone
./installa.sh
```
No root needed: the theme goes to `~/.local/share/icons`. `./disinstalla.sh` removes it and restores your previous theme.

## What's inside
- 143 objects covering about 1,150 icon names: applications, folders, devices, file types. PNG from 16 to 512 px.
- Brand logos (Firefox, LibreOffice...) and symbolic panel icons are not included: they come from your system.
- Labels on the file type icons are in Italian.

![Sizes on light and dark backgrounds](screenshots/sizes.png)

## Building from source
`cd sorgenti && ./tutto.sh` (about 40 minutes on 2 cores). Needs g++, python3 with numpy, scipy and pillow,
rsvg-convert, and the Fira Sans and DejaVu fonts.

## License
Copyright (C) 2026 ugeen65. GPL-3.0, see [LICENSE](LICENSE).
