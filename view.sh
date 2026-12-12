#!/bin/zsh
set -e
id=$(./control "$@" snap)
screencapture -x -o -l "$id" game.png
sips --resampleWidth 813 game.png --out view.png >/dev/null
