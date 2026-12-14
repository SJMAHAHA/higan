#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
mkdir -p work
export THREADS=4 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 OUT="${OUT:-work}" BLEND="${BLEND:-Higan-Atelier.blend}"
export SWITCHES="${SWITCHES:-}" THRESHOLD="${THRESHOLD:-.021}"
export FRAME="$1"
LOG="work/$2.log"
"${BPY:-../work/bk/bin/python}" src/render.py "$BLEND" full "$3" "$4" "$2" > "$LOG" 2>&1 || { tail -25 "$LOG"; exit 1; }
tail -5 "$LOG"
