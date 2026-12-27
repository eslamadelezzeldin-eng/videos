#!/bin/bash
# all 3D pictures for the present timeline -> build/f3
cd "$(dirname "$0")"; rm -rf build/f3; bash bundle.sh || exit 1; for k in 0 1 2 3; do node shots3d/capture.js film $k 4 & done; wait; echo CAPTURED
