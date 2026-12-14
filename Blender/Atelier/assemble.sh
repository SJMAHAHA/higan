#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
LOG="work/${BUILDLOG:-assemble}.log"
blender -b work/Density.blend --disable-autoexec -t 4 --python-exit-code 1 -P src/assemble.py > "$LOG" 2>&1 || { tail -40 "$LOG";exit 1; }
tail -20 "$LOG"
