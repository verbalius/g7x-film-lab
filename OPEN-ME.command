#!/bin/zsh
# Optional convenience launcher. index.html can also be opened directly.
set -eu
FILM_LAB_DIR="${0:A:h}"
open "$FILM_LAB_DIR/index.html"
