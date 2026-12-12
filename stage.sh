#!/bin/zsh
set -eu
cd "${0:A:h}"
export GD="$HOME/Library/Application Support/GeometryDash"
.venv/bin/python safe.py install "$1"
open 'steam://rungameid/322170'
for attempt in {1..130}; do
    if pgrep -ix "Geometry Dash" >/dev/null;then break; fi
    sleep .25
done
for attempt in {1..20}; do
    if ./control snap >/dev/null;then break; fi
    sleep .3
done
./view.sh 3.1
