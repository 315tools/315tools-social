#!/bin/bash
# v3 reel: make_reel.sh scenario.json out.mp4   (KOKORO_DIR = folder with kokoro.onnx + voices.bin; KEEP=dir keeps the recording)
set -e; D=$(cd "$(dirname "$0")" && pwd); W=${KEEP:-$(mktemp -d)}; mkdir -p "$W"; rm -rf "$W/rec"
python3 "$D/tts.py" "$1" "$W/vo" "$KOKORO_DIR/kokoro.onnx" "$KOKORO_DIR/voices.bin"
node "$D/record.js" "$1" "$W/rec" "$W/vo/dur.json"
python3 "$D/compose.py" "$1" "$W/rec" "$W/vo" "$2"
[ -n "$KEEP" ] || rm -rf "$W"
