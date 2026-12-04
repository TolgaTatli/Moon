#!/bin/sh
# Every same-site link (https://camino.earth/...) on a page returns 200, no redirect. Usage: check-links.sh <page-url>
set -u
fail=0
for u in $(curl -s "$1" | grep -o 'href="https://camino.earth/[^"]*"' | sed 's/^href="//;s/"$//' | sort -u); do
  code=$(curl -s -o /dev/null -w '%{http_code}' "$u")
  echo "$code $u"; [ "$code" = 200 ] || fail=1
done
exit $fail
