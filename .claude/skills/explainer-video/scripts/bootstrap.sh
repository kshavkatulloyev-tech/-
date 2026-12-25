#!/usr/bin/env bash
# Fetches the explainer-video engine at a pinned commit (without the ~200 MB demo gallery) and prints its folder.
set -euo pipefail
COMMIT=54f8e68ff3c52dd3625be3bac966ed9ecfcc5336
ROOT="${XDG_CACHE_HOME:-$HOME/.cache}/doorlessai/explainer-video"
if [ "$(git -C "$ROOT" rev-parse HEAD 2>/dev/null || true)" != "$COMMIT" ]; then
  mkdir -p "$ROOT"
  {
    git -C "$ROOT" init -q
    git -C "$ROOT" sparse-checkout set --no-cone '/*' '!/docs/*' '/docs/thumbnails/' '/docs/styles-data.js' '/docs/index.html' '/docs/logo.svg'
    git -C "$ROOT" fetch -q --depth 1 --filter=blob:none https://github.com/doorlessai/explainer-video.git "$COMMIT"
    git -C "$ROOT" config remote.origin.url https://github.com/doorlessai/explainer-video.git
    git -C "$ROOT" config remote.origin.promisor true
    git -C "$ROOT" checkout -q --detach "$COMMIT"
  } >&2
fi
[ -d "$ROOT/node_modules/three" ] || npm --prefix "$ROOT" ci --ignore-scripts --no-audit --no-fund >&2
python3 -c 'import edge_tts, numpy, scipy' 2>/dev/null || echo "note: run 'pip install edge-tts numpy scipy'; without them there is no voice (a silent track) and no sound mix" >&2
echo "$ROOT"
