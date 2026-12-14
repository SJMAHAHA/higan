#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
mkdir -p work
blender -b Higan-Relief.blend --disable-autoexec -t 2 --python-exit-code 1 -P src/verify.py -P src/verify_panel.py -P src/metrics.py -P src/check_fit.py >work/verify-final.log 2>&1 || { tail -35 work/verify-final.log;exit 1; }
grep -E 'PASS|Tip clearance|self-intersections|Edges' work/verify-final.log
if [[ -f "${ORIGINAL:-../Atelier/Higan-Atelier.blend}" ]];then
   blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P src/face_match.py -P src/locality.py >work/portrait.log 2>&1 || { tail -20 work/portrait.log;exit 1; }
   grep -E "Face parts|Vertex count|PASS" work/portrait.log
fi
