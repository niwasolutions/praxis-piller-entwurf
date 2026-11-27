# Beispielentwurf Website Praxis Piller (nicht offiziell)

Statischer Beispielentwurf von NiWa Solutions zur Ansicht. Dies ist nicht die offizielle Website der Praxis Piller (www.praxis-piller.de). Nicht indexieren.

* Entwurf 1: https://fvleoit.github.io/praxis-piller-entwurf/
* Entwurf 2: https://fvleoit.github.io/praxis-piller-entwurf/v2/ (redaktionelles Layout, Fraunces, Praxisgelb)
* Entwurf 3: https://fvleoit.github.io/praxis-piller-entwurf/v3/ (Stil des ursprünglichen Entwurfs 2, Praxisgelb)

## So funktioniert es
* `generator/`: Python-Generator (keine Abhängigkeiten außer optional Pillow). Grundinhalte in `generator/build.py` und `generator/data/praxis.json`, Gestaltung Entwurf 2 in `generator/theme_v2.py` und `generator/themes/v2/`, Entwurf 3 in `generator/theme_v3.py` und `generator/themes/v3/`.
* `inhalte/`: pflegbare Alltagsinhalte für Entwurf 2 und 3 (Hinweisbanner, Öffnungszeiten, Meldungen, Team, Stellen, Kurse) als JSON. Bearbeitung im Browser über Pages CMS (`.pages.yml`).
* `.github/workflows/pages.yml`: Bei jedem Push auf `main` (auch aus dem Pages CMS), täglich nachts und manuell werden alle drei Entwürfe gebaut, mit axe-core geprüft und auf GitHub Pages veröffentlicht. Findet axe einen Verstoß, wird nicht veröffentlicht und die alte Version bleibt online.
* Entwurf 1 nutzt die pflegbaren Inhalte bewusst nicht und bleibt unverändert.

## Lokal bauen und prüfen
```bash
generator/build-all.sh            # schreibt _site/ (Wurzel = Entwurf 1, v2/ = Entwurf 2, v3/ = Entwurf 3)
python3 -m http.server 8767 --directory _site &
cd a11y-test && npm ci
for v in '' v2/ v3/; do BASE=http://127.0.0.1:8767/$v node run.js; done
```
Veröffentlichen: committen und auf `main` pushen. Vorher `git pull`, weil das Pages CMS ebenfalls auf `main` schreibt.

## Regeln
Keine externen Ressourcen, keine Cookies, kein localStorage, noindex auf jeder Seite, keine Gesundheitsdaten im Formular, Heilmittelwerbegesetz beachten, axe-core 0 Verstöße.

Schrift: Fraunces (SIL Open Font License 1.1), lokal eingebunden, Lizenz unter `generator/themes/v2/fonts/OFL-Fraunces.txt`. Logo: Wortmarke von der heutigen Praxiswebsite (850 x 80 Pixel, kein Vektor vorhanden); Originaldatei muss bei der Praxis angefragt werden.
