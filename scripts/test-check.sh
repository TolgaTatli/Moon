#!/bin/sh
# Tests the checker on real fixtures (heads captured from the live sites on 2026-11-28). The hostile fixture must FAIL.
d=$(dirname "$0")/..; rc=0
for f in "$d"/tests/fixtures/*.head.html; do
  n=$(basename "$f" .head.html); s=${n%%HOSTILE*}
  case "$n" in
    HOSTILE*) if python3 -I "$d/scripts/check.py" --file "$f" --base https://brianallengit.github.io/renueva-daca-az/ >/dev/null; then echo "FAIL hostile fixture passed"; rc=1; else echo "PASS hostile fixture rejected"; fi ;;
    es-real-esta-llamada-az) python3 -I "$d/scripts/check.py" --file "$f" --base https://brianallengit.github.io/$n/ >/dev/null && echo "UNEXPECTED PASS $n (title was 69 chars on 2026-11-28)" || echo "PASS $n fails as recorded (known baseline: title 69 chars)" ;;
    *) python3 -I "$d/scripts/check.py" --file "$f" --base https://brianallengit.github.io/$n/ >/dev/null && echo "PASS $n" || { echo "FAIL $n"; rc=1; } ;;
  esac
done
exit $rc
