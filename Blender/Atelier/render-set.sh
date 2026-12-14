#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OUT=Renders
unset FAST DENOISE PLATE
shot() {
    echo "Starting $1"
    if [[ "${RESUME:-0}" = 1 && -s "$OUT/$1.png" ]] && [[ "$(tail -c 8 "$OUT/$1.png" | head -c 4)" = IEND ]]; then
        echo "Kept $1"
        return 0
    fi
    SWITCHES="$2" THRESHOLD="$6" ./shot.sh "$3" "$1" "$4" "$5"
}
if [[ $# -eq 0 ]];then set -- Figure Study Reverse Silk Kimono; fi
for key in "$@"; do
   case "$key" in
    Figure) shot Figure 15 505,779,0,1118,1.5,0,4.95 1600 80 .017 ;;
    Study) shot Study 15,12 500,462,10,721,1.425,22,4 1400 80 .017 ;;
    Reverse) shot Reverse 15,12 496,777,-21,1122,1.50,-142,5 1040 56 .020 ;;
    Silk) shot Silk 0,12 503,422,27,717,1.49,8,4 1096 60 .019 ;;
    Kimono) shot Kimono "" 505,779,0,1118,1.5,0,4.95 1240 64 .018 ;;
    *) exit 2 ;;
   esac
done
