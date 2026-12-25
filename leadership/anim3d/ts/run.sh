#!/bin/bash
# renders every missing shot, longest first, four at a time
cd "$(dirname "$0")"; export NODE_PATH=/opt/node22/lib/node_modules; touch log_start
python3 -c "import json;m=json.load(open('log_meta.json'));print(*sorted(range(len(m)),key=lambda i:m[i][0]-m[i][1]),sep='\n')" | xargs -P4 -I{} node render.js shots w {}
