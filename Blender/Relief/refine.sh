#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p work Renders
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
blender -b "${ORIGINAL:-../Atelier/Higan-Atelier.blend}" --disable-autoexec -t 4 --python-exit-code 1 -P src/refine.py > work/refine.log 2>&1 || { tail -30 work/refine.log;exit 1; }
tail -23 work/refine.log
