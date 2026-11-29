#!/bin/sh
# Renders og-hub.png and the icons inside Docker (nothing installed on the host).
# PLAYWRIGHT_NODE_MODULES: optional host folder that already holds playwright-core (mounted read-only).
# Default: playwright-core is installed into a throwaway folder inside the container (needs network).
cd "$(dirname "$0")/.." || exit 1
set -- --rm --ipc=host --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD":/site
if [ -n "$PLAYWRIGHT_NODE_MODULES" ]; then
  set -- "$@" -v "$PLAYWRIGHT_NODE_MODULES":/nm:ro -e NODE_PATH=/nm
  exec docker run "$@" mcr.microsoft.com/playwright:v1.49.1-noble node /site/scripts/icons.js
fi
exec docker run "$@" -e NODE_PATH=/tmp/pw/node_modules mcr.microsoft.com/playwright:v1.49.1-noble \
  sh -c 'npm install --silent --no-save --no-audit --no-fund --prefix /tmp/pw playwright-core@1.49.1 && node /site/scripts/icons.js'
