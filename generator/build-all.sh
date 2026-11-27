#!/usr/bin/env bash
# Baut Entwurf 1 (Wurzel) und Entwurf 2 (v2/) in einen Ordner, Standard: ../_site
# Lokal und in GitHub Actions identisch. Veröffentlicht wird nur über die Action.
set -euo pipefail
cd "$(dirname "$0")"
OUT="${1:-../_site}"
BASE=/praxis-piller-entwurf/ python3 build.py
THEME=v2 BASE=/praxis-piller-entwurf/v2/ python3 build.py
rm -rf "$OUT" && mkdir -p "$OUT/v2"
cp -a ../site/. "$OUT"/
cp -a ../site-v2/. "$OUT"/v2/
rm -f "$OUT"/v2/.nojekyll "$OUT"/v2/robots.txt
echo "Fertig: $OUT"
