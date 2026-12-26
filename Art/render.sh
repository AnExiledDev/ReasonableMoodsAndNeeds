#!/usr/bin/env bash
# Draws About/Preview.png and Art/gallery/*.jpg: Art/render.sh <path to RimWorld's Assets.zip>
# The game's textures are never committed. Ludeon allows art made from them, but not passing them around.
# Needs a Python with zipfile-zstd, texture2ddecoder, pillow and numpy (set PYTHON to pick it), Chromium and ImageMagick.
# Snap Chromium cannot read hidden folders, so run this from a checkout outside of them.
set -euo pipefail
art=$(cd "$(dirname "$0")" && pwd)
py=${PYTHON:-python3}
"$py" "$art/tools/tex.py" "$1" "$art/png" 'Terrain/Surfaces/(Soil|PackedDirt)\.|Things/Pawn/Humanlike/|Things/Plant/(TreeOak|TreePine|Grass|Dandelion)/|Things/Item/(Meal|Equipment|Chunk)/|Things/Filth/|Things/Mote/(FireAnimated|ShotFlash)|Things/Building/Misc/Campfire'
"$py" "$art/tools/crew.py"
"$py" "$art/tools/props.py"
shot() {
  /usr/bin/chromium-browser --headless=new --no-sandbox --disable-gpu --hide-scrollbars --allow-file-access-from-files \
    --window-size="$2" --screenshot="$3" "file://$art/scene/$1.html"
}
shot preview 1024,1024 "$art/../About/Preview.png"
mkdir -p "$art/gallery"
for s in 1-moods 2-breaks 3-battle-focus 4-settings; do
  shot "$s" 1920,1080 "$art/png/$s.png"
  convert "$art/png/$s.png" -quality 92 "$art/gallery/$s.jpg"
done
