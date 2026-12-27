#!/bin/bash
# look.sh out.jpg cols t...  : stills on 4 workers, then a contact sheet
cd "$(dirname "$0")"; export NODE_PATH=/opt/node22/lib/node_modules; o=$1; c=$2; shift 2; n=$(( ($#+3)/4 ))
for k in 0 1 2 3; do a=("${@:$((k*n+1)):$n}"); [ ${#a[@]} -gt 0 ] && node render.js stills 0.3334 "${a[@]}" 2>&1 | sort | uniq -c | head -5 & done; wait; python3 sheet.py $o $c "$@"
