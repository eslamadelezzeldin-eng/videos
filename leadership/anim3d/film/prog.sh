#!/bin/bash
# one progress line: percent, speed over the last minute, minutes left
cd "$(dirname "$0")"; T=$(python3 -c "import json;print(round(json.load(open('log_meta.json'))[-1][1]*25))")
s(){ cat log_n* 2>/dev/null | sed 's/$/\n/' | awk '{s+=$1}END{print s+0}'; }
s(){ awk 'FNR==1{s+=$1}END{print s+0}' log_n* 2>/dev/null; }
P=$(s); while :; do sleep 60; N=$(s); python3 -c "
n,p,t=$N,$P,$T; r=n-p
print(f'{100*n/t:.1f}% | {n}/{t} frames | {r}/min | left ~{(t-n)/r:.0f} min' if r else f'{100*n/t:.1f}% STALLED')"; P=$N
grep -E 'ERROR|Error|FAIL|killed' log_run | tail -2; grep -q ALLDONE log_run && { echo "FINISHED segs: $(ls seg_*.mp4|wc -l)"; exit; }; done
