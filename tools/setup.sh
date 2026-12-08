#!/usr/bin/env bash
# Fetch the resvg binary and bundled fonts into this workspace.
# Nothing is installed into the OS. Linux x86_64 only for now.
set -euo pipefail
cd "$(dirname "$0")/.."

RESVG_VERSION="0.47.0"
mkdir -p tools/bin fonts

if [ ! -x tools/bin/resvg ]; then
  echo "Downloading resvg v${RESVG_VERSION} ..."
  curl -sL -o /tmp/resvg.tar.gz \
    "https://github.com/linebender/resvg/releases/download/v${RESVG_VERSION}/resvg-linux-x86_64.tar.gz"
  tar xzf /tmp/resvg.tar.gz -C /tmp
  cp /tmp/resvg tools/bin/resvg
  chmod +x tools/bin/resvg
fi

if [ ! -f fonts/NotoSansJP.ttf ]; then
  echo "Downloading Noto Sans JP (variable font, OFL) ..."
  curl -sL -o fonts/NotoSansJP.ttf \
    "https://github.com/google/fonts/raw/main/ofl/notosansjp/NotoSansJP%5Bwght%5D.ttf"
fi

echo "resvg: $(tools/bin/resvg --version)"
echo "fonts: $(ls fonts/)"
echo "Setup complete."
