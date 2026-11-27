# Generator

* `python3 build.py` baut Entwurf 1 nach `../site/`, `THEME=v2 python3 build.py` baut Entwurf 2 nach `../site-v2/`, `THEME=v3` Entwurf 3 nach `../site-v3/` (nutzt die Inhaltslogik aus `theme_v2.py`). `BASE` setzt den Pfad für die 404-Seite.
* `./build-all.sh [ziel]` baut alle drei in einen Ordner (Standard `../_site`), so wie die GitHub Action.
* Blöcke mit `cms("schluessel", standard)` in `build.py` darf Entwurf 2 aus `../inhalte/*.json` ersetzen (`theme_v2.py`). Entwurf 1 zeigt immer den Standard.
* Warnungen beim Bauen (fehlender Alternativtext, fehlende Einwilligung, mögliche Heilversprechen) stehen im Log der Action.
* `python3 serve.py`: lokale Vorschau von `../site` mit noindex-Header.
