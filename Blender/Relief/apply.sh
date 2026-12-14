#!/bin/bash
set -eu
cd "$(dirname "$0")"
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
blender -b work/Surface.blend --disable-autoexec -t 4 --python-exit-code 1 -P src/apply.py -P src/metrics.py > work/apply.log 2>&1 || { tail -40 work/apply.log;exit 1; }
tail -24 work/apply.log
