#!/bin/zsh
set -eu
cd "${0:A:h}"
export GD="$HOME/Library/Application Support/GeometryDash"
.venv/bin/python compose.py "$1" "${2:-0}" "${6:-layout}"
./stage.sh "$1"
.venv/bin/python nav.py info pause
.venv/bin/python take.py "$1" "${2:-0}" "${3:-168}" "${4:-8}" "${5:-813}"
