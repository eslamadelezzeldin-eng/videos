#!/bin/bash
# after the main queue ends, re-render the corrected shots with the final build
cd "$(dirname "$0")"; export PAGE=video2.html NODE_PATH=/opt/node22/lib/node_modules
until grep -q ALLDONE log_run; do sleep 3; done
for i in 18 29 20 21 23 22; do rm -f seg_$i.mp4; done
printf "%s\n" 18 29 20 21 23 22 | xargs -P4 -I{} node render.js shots 0 {} >> log_patch 2>&1; echo PATCHDONE >> log_patch
