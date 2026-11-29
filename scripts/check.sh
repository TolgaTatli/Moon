#!/bin/sh
# Usage: scripts/check.sh <url>   or   scripts/check.sh --file <html> --base <url>
exec python3 -I "$(dirname "$0")/check.py" "$@"
