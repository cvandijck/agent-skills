#!/usr/bin/env bash
# Records a web app and makes its promo video. PROMO is the project's folder with storyboard.py.
#
#   make.sh PROMO record [SCENE ...]        record these scenes again, or all of them
#   make.sh PROMO stills FOLDER SECOND ...  draw these moments of the video as images
#   make.sh PROMO video OUT.mp4             make the video from the recorded scenes
#
# Needs uv and ffmpeg. The composed music also needs fluidsynth and the FluidR3 sound font
# (apt-get install fluidsynth fluid-soundfont-gm).
set -euo pipefail

usage() {
    sed -n '2,/^set /{/^set /d;s/^# \{0,1\}//p;}' "$0"
    exit 1
}
[[ $# -ge 2 ]] || usage

skill=$(cd "$(dirname "$0")" && pwd -P)
[[ -f $1/storyboard.py ]] || { echo "error: no storyboard.py in $1"; exit 1; }
PROMO_DIR=$(cd "$1" && pwd -P)
export PROMO_DIR PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$PROMO_DIR
mkdir -p "$PROMO_DIR/.work"
echo '*' > "$PROMO_DIR/.work/.gitignore"

run() {
    local script=$1
    shift
    uv run --quiet --no-project --python 3.13 --with playwright --with numpy \
        --with opencv-python-headless python "$skill/$script" "$@"
}

if [[ ! -e /opt/pw-browsers/chromium ]]; then # A cloud session has a browser already
    uv run --quiet --no-project --python 3.13 --with playwright playwright install chromium
fi
case $2 in
    record) run record.py "${@:3}" ;;
    stills) [[ $# -ge 4 ]] || usage; run compose.py "$3" --stills "${@:4}" ;;
    video) [[ $# -eq 3 ]] || usage; run compose.py "$3" ;;
    *) usage ;;
esac
