#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
export OUT=Renders
mkdir -p Renders work
unset FAST DENOISE PLATE BLEND
if [[ $# -eq 0 ]]; then set -- Front Oblique Figure Previous;fi
for key in "$@"; do
    case "$key" in
        Front|Previous)
            export BLEND=Higan-Relief.blend
            if [[ "$key" = Previous ]];then export BLEND="${ORIGINAL:-../Atelier/Higan-Atelier.blend}";fi
            SWITCHES=15,12 THRESHOLD=.017 ./shot.sh 492,694,70,276,0.89,0,2 "$key" 1024 56
            unset BLEND ;;
        Oblique) SWITCHES=15,12 THRESHOLD=.018 ./shot.sh 491,679,68,371,1.15,26,4 Oblique 896 48 ;;
        Figure) SWITCHES=15 THRESHOLD=.019 ./shot.sh 505,779,0,1118,1.5,0,4.95 Figure 1060 56 ;;
        *) exit 2 ;;
    esac
done
