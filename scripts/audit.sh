#!/bin/sh
# Lighthouse (3 runs, medians), axe at 375 and 1280 in Spanish and English, and overflow checks, all inside Docker.
# Run from this repo's root. The sibling repo checkouts (tool repos next to this one) are mounted at /sites.
# usage: scripts/audit.sh <local|live> <slug...>     slugs: _hub, _404, or a tool repo folder name
# env:   GZIP=1 serves local files gzipped like GitHub Pages does (use it for big pages); LH_RUNS (default 3); HUB_DIR (default: this folder name)
cd "$(dirname "$0")/.." || exit 1
mode=$1; shift
here=$(basename "$PWD"); out=${AUDIT_OUT:-audit-out}; mkdir -p "$out"
exec docker run --rm --ipc=host --user "$(id -u):$(id -g)" -e HOME=/tmp -e GZIP="${GZIP:-}" -e LH_RUNS="${LH_RUNS:-3}" -e HUB_DIR="${HUB_DIR:-$here}" \
  -v "$(dirname "$PWD")":/sites -w /tmp mcr.microsoft.com/playwright:v1.49.1-noble sh -c '
  npm install --silent --no-save --no-audit --no-fund --prefix /tmp/pw lighthouse@12.2.1 axe-core@4.10.2 playwright-core@1.49.1 &&
  openssl req -x509 -newkey rsa:2048 -nodes -keyout /tmp/k.pem -out /tmp/c.pem -subj /CN=brianallengit.github.io -days 1 2>/dev/null &&
  cp /sites/$HUB_DIR/scripts/audit.mjs /tmp/pw/audit.mjs && cd /tmp/pw && node audit.mjs /sites/$HUB_DIR/'"$out"' "$@"' sh "$mode" "$@"
