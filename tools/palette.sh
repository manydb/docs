#!/usr/bin/env bash
# Stores pictures with a palette of 256 colours, which halves their size: docs/tools/palette.sh FILE.png...
# Run it on every picture before you commit it. Needs ffmpeg.
set -euo pipefail
for f in "$@"; do
  ffmpeg -nostdin -y -loglevel error -i "$f" -vf 'split[a][b];[a]palettegen=stats_mode=full:reserve_transparent=1[p];[b][p]paletteuse=dither=none' -frames:v 1 "$f.tmp.png" && mv "$f.tmp.png" "$f"
done
