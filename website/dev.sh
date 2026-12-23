#!/bin/bash
# Local build + preview for dictare.io docs
cd "$(dirname "$0")"
DICTARE_PUBLIC_OUTPUT_DIR="$(mktemp -d "${TMPDIR:-/tmp}/dictare-public-preview.XXXXXX")"
python3 build.py --output-dir "$DICTARE_PUBLIC_OUTPUT_DIR" || exit 1

PORT=8001
echo ""
echo "→ http://localhost:$PORT"
echo "  ctrl+c to stop"
open "http://localhost:$PORT"
python3 -m http.server "$PORT" --directory "$DICTARE_PUBLIC_OUTPUT_DIR"
