#!/usr/bin/env bash
# Blender 4.3.2, or BPY=/path/to/a/python/with/bpy.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p work render
export THREADS="${THREADS:-4}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS="$THREADS"
export BLEND="${BLEND:-Higan-Soft.blend}" PACK="${PACK:-1}"
BLENDER_BIN="${BLENDER_BIN:-blender}"
run_module() {
    local module="$1"
    shift
    if [[ -n "${BPY:-}" ]]; then
        "$BPY" "src/$module.py" "$@"
    else
        "$BLENDER_BIN" -b --factory-startup --disable-autoexec -t "$THREADS" --python-exit-code 1 -P "src/$module.py" -- "$@"
    fi
}
task="${1:-help}"
if (( $# )); then shift; fi
case "$task" in
    b|build)
        run_module build
        ;;
    v|verify)
        "$BLENDER_BIN" -b "$BLEND" --disable-autoexec -t "$THREADS" --python-exit-code 1 -P src/verify.py
        ;;
    r|render)
        if (( $# == 0 )); then set -- full 720 8 test; fi
        logfile="work/${LOG:-last}.log"
        run_module render "$BLEND" "$@" >"$logfile" 2>&1 || { tail -35 "$logfile"; exit 1; }
        grep -E 'Done |Time: |Saved:' "$logfile" | tail -12
        ;;
    turn)
        run_module turn
        ;;
    movie)
        ffmpeg -hide_banner -loglevel error -framerate 24 -start_number 1 \
            -i "${TURNTABLE_DIR:-work/orbit}/%04d.png" -frames:v "${TOTAL_FRAMES:-288}" -vf 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709' \
            -color_primaries bt709 -color_trc bt709 -colorspace bt709 -codec:v libx264 -pix_fmt yuv420p -crf 15 \
            -preset slow -g 12 -threads "$THREADS" -movflags +faststart "${MP4:-render/Higan-360.mp4}"
        ;;
    *)
        printf '%s\n' 'Use ./loop.sh build, verify, render [camera width samples name ...], turn, or movie.'
        ;;
esac
