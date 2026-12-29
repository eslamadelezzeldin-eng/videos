#!/bin/bash
# run.sh <work folder> <frames… | first-last | build | events | check> : the pictures of the film, 25 a second, into <work folder>/f. cues.js must be in the work folder
cd "$(dirname "$0")"; O="${1:?work folder}"; shift; mkdir -p "$O/f"; A=../anim3d
if [ "$KEEP" != 1 ]; then cp ../anim2d/{people,rig,lib2}.js ../styles/grain.png page.html ../../channel/src/fonts/baloo-bhaijaan-2-latin-800-normal.woff2 "$O/"; NODE_PATH=$A/node_modules $A/node_modules/.bin/esbuild film.js --bundle --format=iife --outfile="$O/all.js" --log-level=error || exit 1; cp go.js "$O/go.js"; fi
export NODE_PATH=/opt/node22/lib/node_modules; case "$1" in build) exit;; events|check) node "$O/go.js" "$O" $1; exit;; *-*) set -- $(seq ${1%-*} ${1#*-});; esac
# four at a time, a fresh browser every 160 pictures (a long run fills the memory)
for f in "$@"; do [ -f "$O/f/$(printf %05d $f).jpg" ] || echo $f; done | awk '{print (NR-1)%4, int((NR-1)/640), $1}' | sort -k2,2n -k1,1n -k3,3n | awk '{k=$2" "$1; if(k!=p&&NR>1)printf "\n"; p=k; printf "%s ",$3} END{if(NR)print ""}' | xargs -P 4 -d '\n' -I{} sh -c 'node "$0/go.js" "$0" {}' "$O"
