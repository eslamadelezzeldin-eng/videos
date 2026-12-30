#!/bin/bash
# segment.sh FRAMES(00000.jpg..) OVERLAYS(00000.png..) OUT.mp4  - a spliced-in part with the look of assemble.sh, no audio
ffmpeg -loglevel error -y -framerate 24 -i $1/%05d.jpg -framerate 24 -i $2/%05d.png -filter_complex "
[0]scale=1920:1080:flags=lanczos,format=gbrp,split[a][b];[b]scale=480:270,curves=all='0/0 0.72/0 1/1',gblur=sigma=9,scale=1920:1080,format=gbrp[g];[a][g]blend=all_mode=screen:all_opacity=0.55,format=gbrp,eq=saturation=1.04[v];[v][1]overlay=format=auto,format=yuv420p[o]" -map "[o]" -c:v libx264 -preset medium -crf ${CRF:-21} "$3"
