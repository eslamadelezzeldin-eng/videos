#!/bin/bash
# run.sh <work folder> <frames… | first-last | build | events | check> : the pictures of the film, 25 a second, into <work folder>/f. cues.js must be in the work folder
cd "$(dirname "$0")"; O="${1:?work folder}"; shift; mkdir -p "$O/f"; A=../anim3d
if [ "$KEEP" != 1 ]; then cp ../anim2d/{people,rig,lib2}.js ../styles/grain.png page.html ../../channel/src/fonts/baloo-bhaijaan-2-latin-800-normal.woff2 "$O/"; NODE_PATH=$A/node_modules $A/node_modules/.bin/esbuild film.js --bundle --format=iife --outfile="$O/all.js" --log-level=error || exit 1; cp go.js "$O/go.js"; fi
export NODE_PATH=/opt/node22/lib/node_modules; case "$1" in build) exit;; events|check) node "$O/go.js" "$O" $1; exit;; *-*) set -- $(seq ${1%-*} ${1#*-});; esac
for k in 0 1 2 3; do L=(); i=0; for f in "$@"; do [ $((i%4)) = $k ] && L+=($f); i=$((i+1)); done; [ ${#L[@]} -gt 0 ] && node "$O/go.js" "$O" "${L[@]}" & done; wait
