#!/usr/bin/env bash
# Cycles CPU output for the single soft-eyed sculpture.
set -euo pipefail
cd "$(dirname "$0")"
export OUT="${GALLERY:-Gallery}" GALLERY="${GALLERY:-Gallery}" PLATE=1
export BLEND="${BLEND:-Higan-Soft.blend}" THREADS="${THREADS:-4}"
mkdir -p "$OUT" work
unset SWITCHES FRAME FAST STUDY FRAMES FIRST LAST TURNTABLE_DIR TOTAL_FRAMES
shot() {
    local name="$1" camera="$2" width="$3" samples="$4" threshold="$5"
    if [[ "${RESUME:-0}" == 1 && -s "$OUT/$name.png" ]]; then
        if [[ "$(tail -c 8 "$OUT/$name.png" | head -c 4)" == IEND ]]; then
            printf 'Kept %s\n' "$name"
            return 0
        fi
    fi
    printf 'Rendering %s\n' "$name"
    LOG="still-$name" THRESHOLD="$threshold" SWITCHES="${6:-}" \
        ./loop.sh render "$camera" "$width" "$samples" "$name"
}
stills() {
    shot Soft portrait 1600 96 .017
    shot Higan full 2560 128 .015
    shot Portrait head 1920 112 .015
    shot Profile shoulder 1440 80 .018
    shot Layered full 1664 80 .018 0
    shot Angle three 1664 80 .018
    shot Bust bust 1600 80 .018
    shot Cutout full 1800 96 .017 13,14
    shot Rear back 1440 72 .018
    shot Knot waist 1300 64 .018
    shot Embroidery detail 1056 64 .019
}
movie() (
    local key="$1" frames="$2" name="$3" clip temp
    export TURNTABLE_DIR="work/$key" TOTAL_FRAMES="$frames"
    if [[ "$key" == study ]]; then export STUDY=1; fi
    echo "Rendering $name"
    ./loop.sh turn > "work/$key.log" 2>&1 || { tail -25 "work/$key.log"; exit 1; }
    clip="$OUT/$name.mp4"
    temp="$OUT/.$name.$$.mp4"
    if [[ "${RESUME:-0}" == 1 && -s "$clip" && "$clip" -nt "$TURNTABLE_DIR/0001.png" ]]; then
        if ! find "$TURNTABLE_DIR" -maxdepth 1 -type f -name '*.png' -newer "$clip" -print -quit | grep -q .; then
            echo "Kept $clip"
            exit 0
        fi
    fi
    MP4="$temp" ./loop.sh movie
    count=$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$temp")
    [[ "$count" == "$frames" ]] || { echo "Expected $frames frames, got $count"; exit 1; }
    mv -f -- "$temp" "$clip"
    printf 'Done %s (%s frames)\n' "$name" "$count"
)
case "${1:-help}" in
    stills) stills ;;
    study) movie study 192 Higan-Gaze ;;
    orbit) movie orbit 288 Higan-360 ;;
    viewer) python3 src/viewer.py ;;
    all) stills; movie study 192 Higan-Gaze; movie orbit 288 Higan-360; python3 src/viewer.py ;;
    *) printf '%s\n' 'Choose stills, study, orbit, viewer or all.' ;;
esac
