#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
mkdir -p work
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1
blender -b "${ORIGINAL:-../Soft/Higan-Soft.blend}" --disable-autoexec -t 4 --python-exit-code 1 -P src/prepare.py >work/prepare.log 2>&1 || { tail -40 work/prepare.log;exit 1; }
tail -18 work/prepare.log
