#!/bin/sh
# Every <loc> in a sitemap must return 200 with no redirect. Usage: check-sitemap.sh <sitemap-url> [local-host-override]
set -u
fail=0
for u in $(curl -s "$1" | grep -o '<loc>[^<]*</loc>' | sed 's/<[^>]*>//g'); do
  code=$(curl -s -o /dev/null -w '%{http_code}' "$u")
  echo "$code $u"; [ "$code" = 200 ] || fail=1
done
exit $fail
