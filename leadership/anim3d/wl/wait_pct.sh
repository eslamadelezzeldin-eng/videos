#!/bin/bash
# wait_pct.sh <percent> : returns when that much is rendered, or when rendering has stopped
cd "$(dirname "$0")"; until python3 progress.py | awk -v p=$1 '{exit !($1>=p)}' || ! pgrep -f 'render.js shots' >/dev/null; do sleep 10; done; python3 progress.py; date; grep -i error log_render; exit 0
