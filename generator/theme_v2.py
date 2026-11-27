"""Entwurf 2: redaktionelles Layout in Praxisgelb. Gleiche Grundinhalte wie Entwurf 1 (build.py),
dazu pflegbare Inhalte aus ../inhalte/*.json (Pages CMS). Aufruf über build.py mit THEME=v2."""
import json, re, shutil, html as H_
from datetime import date, datetime
from pathlib import Path
try:
    from zoneinfo import ZoneInfo
    HEUTE = datetime.now(ZoneInfo("Europe/Berlin")).date()
except Exception:  # pragma: no cover
    HEUTE = date.today()

HERE = Path(__file__).parent / "themes" / "v2"
INHALTE = Path(__file__).parent.parent / "inhalte"
MQ_V1 = "(max-width: 47.99rem)"
MQ_V2 = "(max-width: 63.99rem)"
WARNUNGEN = []
HWG_WOERTER = ["heilt", "heilung garantiert", "garantiert", "100 %", "100%", "schmerzfrei in", "wundermittel",
               "ohne nebenwirkungen", "sofortige linderung", "nie wieder"]
BILDER = []  # (quelle, zielname)


def esc(s):
    return H_.escape(str(s or ""), quote=True)


def absaetze(text):
    text = str(text or "").strip()
    if not text:
        return ""
    return "".join(f"<p>{esc(p).replace(chr(10), '<br>')}</p>" for p in re.split(r"\n\s*\n", text))


def lade(name, standard):
    f = INHALTE / name
    if not f.exists():
        return standard
    try:
        return json.loads(f.read_text(encoding="utf-8") or "null") or standard
    except json.JSONDecodeError as e:
        raise SystemExit(f"FEHLER: {f} ist kein gültiges JSON: {e}")


def datum(s):
    s = str(s or "").strip()[:10]
    try:
        return date.fromisoformat(s)
    except ValueError:
        return None


def de_datum(d):
    return f"{d.day}.{d.month}.{d.year}"


def hwg_check(quelle, text):
    t = str(text or "").lower()
    for w in HWG_WOERTER:
        if w in t:
            WARNUNGEN.append(f"HWG-Hinweis: '{w}' in {quelle}. Bitte prüfen, keine Heilversprechen.")


def bild_pfad(wert):
    v = str(wert or "").strip().lstrip("/")
    for pre in ("inhalte/bilder/", "bilder/"):
        if v.startswith(pre):
            v = v[len(pre):]
    return v


# ---------- pflegbare Blöcke ----------

def blk_zeiten(default):
    d = lade("oeffnungszeiten.json", {})
    zeilen = [z for z in d.get("zeilen") or [] if str(z.get("tage", "")).strip()]
    if not zeilen:
        return default
    rows = "".join(f'<tr><th scope="row">{esc(z.get("tage"))}</th><td>{esc(z.get("zeiten"))}</td></tr>' for z in zeilen)
    zusatz = absaetze(d.get("zusatz"))
    return f'<table class="zeiten"><caption class="sr-only">Öffnungszeiten</caption><tbody>{rows}</tbody></table>{zusatz}'


def blk_meldungen(default):
    items = []
    for m in lade("meldungen.json", []):
        if not m.get("aktiv", True) or not str(m.get("titel", "")).strip():
            continue
        bis = datum(m.get("sichtbar_bis"))
        if bis and bis < HEUTE:
            continue
        items.append(m)
    items.sort(key=lambda m: str(m.get("datum") or ""), reverse=True)
    if not items:
        return default
    lis = ""
    for m in items[:3]:
        hwg_check("Meldung " + str(m.get("titel")), str(m.get("titel")) + " " + str(m.get("text")))
        d = datum(m.get("datum"))
        bis = datum(m.get("sichtbar_bis"))
        t = f'<p class="meta"><time datetime="{d.isoformat()}">{de_datum(d)}</time></p>' if d else ""
        attr = f' data-bis="{bis.isoformat()}"' if bis else ""
        lis += f'<li{attr}>{t}<h3>{esc(m.get("titel"))}</h3>{absaetze(m.get("text"))}</li>'
    return f'<h2 id="aktuelles">Aktuelles</h2>\n<ul class="news">{lis}</ul>'


def blk_kurse(default):
    kurse = [k for k in lade("kurse.json", []) if k.get("aktiv", True) and str(k.get("name", "")).strip()]
    if not kurse:
        return "<p>Zurzeit sind keine Kurse geplant. Fragen Sie gern telefonisch nach.</p>"
    lis = ""
    for k in kurse:
        hwg_check("Kurs " + str(k.get("name")), str(k.get("beschreibung")))
        meta = ""
        if str(k.get("termine", "")).strip():
            meta += f'<p class="meta"><strong>Termine:</strong> {esc(k.get("termine"))}</p>'
        if str(k.get("preis", "")).strip():
            meta += f'<p class="meta"><strong>Preis:</strong> {esc(k.get("preis"))}</p>'
        lis += f'<li><h3>{esc(k.get("name"))}</h3><p>{esc(k.get("beschreibung"))}</p>{meta}</li>'
    out = f'<ul class="cards">\n{lis}\n</ul>'
    if not any(str(k.get("termine", "")).strip() or str(k.get("preis", "")).strip() for k in kurse):
        m = re.search(r"<p>Termine, Preise und Gruppengröße:.*?</p>", default, re.S)
        if m:
            out += "\n" + m.group(0)
    return out


def blk_stellen(default):
    st = [s for s in lade("stellen.json", []) if s.get("aktiv", True) and str(s.get("titel", "")).strip()]
    if not st:
        return "<p>Zurzeit haben wir keine offenen Stellen. Initiativbewerbungen sind trotzdem willkommen.</p>"
    lis = "".join(f'<li><h3>{esc(s.get("titel"))}</h3><p>{esc(s.get("umfang"))}</p>{absaetze(s.get("beschreibung"))}</li>' for s in st)
    return f'<ul class="cards">\n{lis}\n</ul>'


def blk_team(default, pre):
    team = [t for t in lade("team.json", []) if str(t.get("name", "")).strip()]
    sichtbar = [t for t in team if t.get("einwilligung")]
    for t in team:
        if not t.get("einwilligung"):
            WARNUNGEN.append(f"Team: {t.get('name')} wird nicht gezeigt, weil die Einwilligung nicht bestätigt ist.")
    if not sichtbar:
        return default
    lis = ""
    for t in sichtbar:
        img = ""
        rel = bild_pfad(t.get("bild"))
        alt = str(t.get("alt") or "").strip()
        if rel:
            src = INHALTE / "bilder" / rel
            if not alt:
                WARNUNGEN.append(f"Team: Bild von {t.get('name')} ohne Alternativtext, Bild wird nicht gezeigt.")
            elif not src.exists():
                WARNUNGEN.append(f"Team: Bilddatei {rel} fehlt.")
            else:
                ziel = re.sub(r"[^a-z0-9._-]", "-", rel.lower().replace("/", "-"))
                ziel = re.sub(r"\.(png|jpe?g|webp)$", ".jpg", ziel)
                BILDER.append((src, ziel))
                img = f'<img src="{pre}bilder/{ziel}" alt="{esc(alt)}" width="600" height="750" loading="lazy">'
        else:
            img = '<div class="foto foto-person" role="note"><span>Foto folgt</span></div>'
        quals = [q for q in (t.get("qualifikationen") or []) if str(q).strip()]
        ql = "<ul class=\"quals\">" + "".join(f"<li>{esc(q)}</li>" for q in quals) + "</ul>" if quals else ""
        lis += f'<li>{img}<h3>{esc(t.get("name"))}</h3><p class="rolle">{esc(t.get("rolle"))}</p>{ql}</li>'
    return f'<ul class="team">{lis}</ul>'


def hinweis_banner():
    d = lade("hinweis.json", {})
    text = str(d.get("text") or "").strip()
    if not d.get("aktiv") or not text:
        return ""
    von, bis = datum(d.get("von")), datum(d.get("bis"))
    if (von and HEUTE < von) or (bis and HEUTE > bis):
        return ""
    hwg_check("Hinweisbanner", text)
    zeit = ""
    if von and bis:
        zeit = f" <span class=\"zeitraum\">({de_datum(von)} bis {de_datum(bis)})</span>"
    elif bis:
        zeit = f" <span class=\"zeitraum\">(bis {de_datum(bis)})</span>"
    attr = f' data-bis="{bis.isoformat()}"' if bis else ""
    return (f'<aside class="hinweis-banner" aria-label="Aktueller Hinweis der Praxis"{attr}><div class="wrap-wide">'
            f'<p><strong>Hinweis:</strong> {esc(text)}{zeit}</p></div></aside>')


def cms_v2(body, pre):
    def r(m):
        key, default = m.group(1), m.group(2)
        if key == "zeiten":
            return blk_zeiten(default)
        if key == "meldungen":
            return blk_meldungen(default)
        if key == "kurse":
            return blk_kurse(default)
        if key == "stellen":
            return blk_stellen(default)
        if key == "team":
            return blk_team(default, pre)
        return default
    return re.sub(r"\x00CMS:([a-z]+)\x00(.*?)\x00/CMS\x00", r, body, flags=re.S)


# ---------- Assets ----------

def assets(root, out):
    a = out / "assets"
    shutil.copy(HERE / "style.css", a / "style.css")
    (a / "fonts").mkdir(exist_ok=True)
    for f in (HERE / "fonts").iterdir():
        shutil.copy(f, a / "fonts" / f.name)
    shutil.copy(HERE / "logo" / "logo-wortmarke-gelb.png", a / "logo-wortmarke-gelb.png")
    js = (root / "assets" / "site.js").read_text(encoding="utf-8")
    assert MQ_V1 in js
    js = js.replace(MQ_V1, MQ_V2) + "\n" + (HERE / "v2.js").read_text(encoding="utf-8")
    (a / "site.js").write_text(js, encoding="utf-8")
    bilder_kopieren(out)


def bilder_kopieren(out):
    """Teamfotos verkleinern, zuschneiden, EXIF entfernen; Warnungen ausgeben (auch für Entwurf 3)."""
    if BILDER:
        (out / "bilder").mkdir(exist_ok=True)
        try:
            from PIL import Image, ImageOps
        except ImportError:
            Image = None
        for src, ziel in BILDER:
            if Image:
                im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
                im = ImageOps.fit(im, (600, 750), centering=(0.5, 0.35))
                im.save(out / "bilder" / ziel, "JPEG", quality=82, optimize=True, progressive=True)  # ohne EXIF/GPS
            else:
                shutil.copy(src, out / "bilder" / ziel)
    for w in dict.fromkeys(WARNUNGEN):
        print("WARNUNG:", w)


# ---------- Startseite in Abschnitte ----------

SEC_CLASS = [("Unsere Leistungen", "sec-leistungen"), ("Aktuelles", "sec-aktuelles"), ("Zwei Standorte", "sec-standorte"),
             ("Öffnungszeiten", "sec-zeiten"), ("So läuft Ihr Besuch", "sec-ablauf"), ("Wir suchen", "sec-karriere")]


def home_sections(rest):
    parts = [p for p in re.split(r"\n(?=<h2)", rest) if p.strip()]
    out = []
    for part in parts:
        m = re.match(r"(<h2[^>]*>.*?</h2>)(.*)", part.strip(), re.S)
        if not m:
            out.append(f'<div class="wrap-wide">{part}</div>')
            continue
        h2, inner = m.group(1), m.group(2)
        cls = next((c for k, c in SEC_CLASS if k in h2), "sec-std")
        out.append(f'<section class="sec {cls}"><div class="wrap-wide sec-grid">'
                   f'<div class="sec-head">{h2}</div><div class="sec-body">{inner}</div></div></section>')
    return "\n".join(out)


def page(path, title, desc, h1, body, crumb, g):
    D, Hp, T, NAV, FOOT, FOOT2 = g["D"], g["H"], g["T"], g["NAV"], g["FOOT"], g["FOOT2"]
    addr, TEL, schema, html = g["addr"], g["TEL"], g["schema"], g["html"]
    depth = path.count("/")
    pre = "../" * depth if depth else "./"
    body = cms_v2(body, pre)

    def L(p):
        return pre + p if p else (pre if pre != "./" else "./")

    nav = "".join(
        f'<li><a href="{L(p)}"{" aria-current=\"page\"" if p == path else ""}>{n}</a></li>' for p, n in NAV)
    nav += f'<li class="nav-only-menu"><a href="{L("termin/")}">Termin anfragen</a></li>'
    foot1 = "".join(f'<li><a href="{L(p)}">{n}</a></li>' for p, n in FOOT)
    foot2 = "".join(f'<li><a href="{L(p)}">{n}</a></li>' for p, n in FOOT2)
    crumbs = None
    bc = ""
    if path:
        trail = f'<li><a href="{L("")}">Startseite</a></li>'
        if crumb:
            trail += f'<li><a href="{L(crumb[0])}">{crumb[1]}</a></li>'
        trail += f'<li><span aria-current="page">{h1}</span></li>'
        bc = f'<nav class="breadcrumb" aria-label="Brotkrumen"><ol>{trail}</ol></nav>'
        crumbs = [(L(""), "Startseite"), (path, h1)]
    ld = schema(path, title, crumbs)
    logo = f'<img src="{pre}assets/logo-wortmarke-gelb.png" alt="Praxis Piller Startseite" width="674" height="27">'

    if path == "":
        cut = body.index('<h2 id="leistungen">')
        intro, rest = body[:cut], body[cut:]
        foto_m = re.search(r'<div class="foto".*?</div>\s*$', rest, re.S)
        hero_foto = '<div class="foto foto-hero" role="note"><span>Foto folgt: Empfang der Praxis in der Lindentorstraße (eigenes Foto, kein Bildarchiv)</span></div>'
        content = f"""<section class="hero" aria-labelledby="titel">
<div class="wrap-wide hero-grid">
<div class="hero-text">
<h1 id="titel">{h1}</h1>
{intro}
</div>
{hero_foto}
</div>
</section>
{home_sections(rest)}"""
    else:
        lead = ""
        m = re.match(r'\s*(<p class="lead">.*?</p>)\s*', body, re.S)
        if m:
            lead, body = m.group(1), body[m.end():]
        content = f"""<div class="page-head"><div class="wrap-wide">
{bc}
<h1>{h1}</h1>
{lead}
</div></div>
<div class="wrap-wide"><div class="content">
{body}
</div></div>"""

    return f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; font-src 'self'; form-action 'none'; base-uri 'self'; object-src 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#1d1d1f">
<title>{title} (Entwurf 2) | Praxis Piller</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="preload" href="{pre}assets/fonts/fraunces-600.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{pre}assets/style.css">
<link rel="icon" href="{pre}assets/favicon.svg" type="image/svg+xml">
<script src="{pre}assets/site.js" defer></script>
<script type="application/ld+json">
{ld}
</script>
</head>
<body class="v2">
<a class="skip" href="#inhalt">Zum Inhalt springen</a>
<aside class="draft" aria-label="Hinweis zum Beispielentwurf"><p><strong>Beispielentwurf von NiWa Solutions, Entwurf 2.</strong> Dies ist nicht die offizielle Website der Praxis Piller. Die offizielle Website ist www.praxis-piller.de.</p></aside>
<header class="site-header">
  <div class="bar wrap-wide">
    <a class="brand" href="{L("")}">{logo}</a>
    <div class="mobile-actions">
      <a class="btn btn-on-dark" href="tel:{D["telefon_link"]}">Anrufen<span class="sr-only">: {D["telefon_anzeige"]}</span></a>
      <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="hauptmenue" hidden>Menü</button>
    </div>
    <nav class="main-nav" id="hauptmenue" aria-label="Hauptmenü"><ul>{nav}</ul></nav>
    <div class="head-actions">
      <a class="btn btn-primary" href="{L("termin/")}">Termin anfragen</a>
    </div>
  </div>
</header>
{hinweis_banner()}
<main id="inhalt" tabindex="-1">
{content}
</main>
<footer class="site-footer">
  <div class="wrap-wide foot-grid">
    <section aria-labelledby="f-kontakt">
      <h2 id="f-kontakt" class="foot-logo"><a href="{L("")}">{logo}</a></h2>
      <p><strong>Hauptpraxis</strong><br>{addr(Hp)}<br>{Hp["zusatz"]}</p>
      <p><strong>Therapiehof (Ergotherapie)</strong><br>{addr(T)}</p>
      <p>Telefon: {TEL}</p>
    </section>
    <nav aria-label="Leistungen und Praxis"><h2>Leistungen und Praxis</h2><ul>{foot1}</ul></nav>
    <nav aria-label="Service und Rechtliches"><h2>Service und Rechtliches</h2><ul>{foot2}</ul></nav>
  </div>
  <p class="wrap-wide draft-foot">Beispielentwurf 2 von NiWa Solutions, Stand 27.11.2026. Kein Versand von Formulardaten, keine Cookies, kein Tracking. Offizielle Website: www.praxis-piller.de.</p>
</footer>
</body>
</html>
"""
