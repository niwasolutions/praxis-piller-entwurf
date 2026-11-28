#!/usr/bin/env bash
# Baut Entwurf 1 (Wurzel), Entwurf 2 (v2/), Entwurf 3 (v3/) und Entwurf 4 (v4/) in einen Ordner, Standard: ../_site
# Lokal und in GitHub Actions identisch. Veröffentlicht wird nur über die Action.
set -euo pipefail
cd "$(dirname "$0")"
OUT="${1:-../_site}"
BASE=/praxis-piller-entwurf/ python3 build.py
THEME=v2 BASE=/praxis-piller-entwurf/v2/ python3 build.py
THEME=v3 BASE=/praxis-piller-entwurf/v3/ python3 build.py
BASE=/praxis-piller-entwurf/v4/ python3 build_v4.py
rm -rf "$OUT" && mkdir -p "$OUT/v2" "$OUT/v3" "$OUT/v4"
cp -a ../site/. "$OUT"/
cp -a ../site-v2/. "$OUT"/v2/
cp -a ../site-v3/. "$OUT"/v3/
cp -a ../site-v4/. "$OUT"/v4/
rm -f "$OUT"/v2/.nojekyll "$OUT"/v2/robots.txt "$OUT"/v3/.nojekyll "$OUT"/v3/robots.txt "$OUT"/v4/.nojekyll "$OUT"/v4/robots.txt
echo "Fertig: $OUT"
