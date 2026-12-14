#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
mkdir -p work
blender -b Higan-Atelier.blend --disable-autoexec -t 2 --python-exit-code 1 -P src/verify.py -P src/verify_panel.py -P src/metrics.py -P src/check_fit.py >work/verify-final.log 2>&1 || { tail -35 work/verify-final.log;exit 1; }
grep -E 'PASS|Tip clearance|self-intersections|Edges' work/verify-final.log
if [[ -f "${ORIGINAL:-../Soft/Higan-Soft.blend}" ]];then
   blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P src/face_match.py >work/portrait.log 2>&1 || { tail -20 work/portrait.log;exit 1; }
   head -2 work/portrait.log
fi
