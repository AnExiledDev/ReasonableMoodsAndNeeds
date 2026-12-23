#!/usr/bin/env bash
# Draws About/Preview.png from Art/preview.html.
# Snap Chromium cannot read hidden folders, so run this from a checkout outside of them.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
/usr/bin/chromium-browser --headless=new --no-sandbox --disable-gpu --hide-scrollbars --window-size=1024,1024 \
  --screenshot="$root/About/Preview.png" "file://$root/Art/preview.html"
