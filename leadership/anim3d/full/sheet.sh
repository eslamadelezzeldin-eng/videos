#!/bin/bash
# sheet.sh out.jpg cols t... : contact sheet of stills
o=$1; c=$2; shift 2; VIDEO_DIR=$PWD NODE_PATH=/opt/node22/lib/node_modules node ../render3d.js stills "$@" && python3 - $o $c "$@" <<'P'
import sys; from PIL import Image
o,c,*t=sys.argv[1:]; c=int(c); w,h=640,360
S=Image.new('RGB',(w*c,h*-(-len(t)//c)))
for i,x in enumerate(t): S.paste(Image.open(f'still_{x}.jpg').resize((w,h)),(i%c*w,i//c*h))
S.save(o)
P
