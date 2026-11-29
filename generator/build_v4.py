#!/usr/bin/env python3
"""Entwurf 4: Konzept aus der DACH-Analyse (NiWa Solutions, 28.11.2026).
Eigene Texte und eigene Gestaltung, gleiche Stammdaten (data/praxis.json) und gleiche pflegbare
Inhalte wie Entwurf 2 und 3 (../inhalte/*.json, Pages CMS). Neu nur für Entwurf 4:
inhalte/praxisangaben.json und inhalte/fragen.json. Baut nach ../site-v4/.
Aufruf: BASE=/praxis-piller-entwurf/v4/ python3 build_v4.py"""
import json, os, re, shutil, html as H_
from pathlib import Path

os.environ.setdefault("THEME", "v1")          # build.py nur als Datenquelle laden (Rechtstexte)
import build as B                               # noqa: E402
import theme_v2 as C                            # pflegbare Blöcke, Bilder, HWG-Prüfung   # noqa: E402

ROOT = Path(__file__).parent
HERE = ROOT / "themes" / "v4"
OUT = ROOT.parent / "site-v4"
D = B.D
HP, TH = B.H, B.T
BASE = os.environ.get("BASE", "/praxis-piller-entwurf/v4/")
ABS = "https://niwasolutions.github.io" + BASE
STAND = "29.11.2026"
NAME = "Praxis Piller, Physio- & Ergotherapie"
HOF_TEL_ANZEIGE = "0176 61062084"
HOF_TEL_LINK = "+4917661062084"
PH = []


def esc(s):
    return H_.escape(str(s or ""), quote=True)


def ph(text):
    """Sichtbarer Platzhalter: alles, was Niko bestätigen oder liefern muss."""
    PH.append(re.sub(r"<[^>]+>", "", text))
    return f'<span class="ph"><span class="ph-k">Platzhalter:</span> {text}</span>'


def ph_inline(text):
    """[[Text]] in Inhalten aus dem CMS wird zum Platzhalter."""
    return re.sub(r"\[\[(.+?)\]\]", lambda m: ph(m.group(1)), text)


ANG = C.lade("praxisangaben.json", {}) or {}


def angabe(key, platzhalter):
    v = str(ANG.get(key) or "").strip()
    if v:
        C.hwg_check("Praxisangabe " + key, v)
        return esc(v)
    return ph(platzhalter)


TEL = f'<a class="tel" href="tel:{D["telefon_link"]}">{D["telefon_anzeige"]}</a>'
HOF_TEL = f'<a class="tel" href="tel:{HOF_TEL_LINK}">{HOF_TEL_ANZEIGE}</a>'
EMAIL_V = str(ANG.get("email") or "").strip()


def email():
    if EMAIL_V:
        return f'<a href="mailto:{esc(EMAIL_V)}">{esc(EMAIL_V)}</a>'
    return ph("gültige E-Mail-Adresse. Heute stehen kontakt@praxis-piller.de und info@praxis-piller.de nebeneinander.")


def addr(s, br="<br>"):
    return f'{s["strasse"]}{br}{s["plz"]} {s["ort"]}'


def foto(text, cls=""):
    return (f'<figure class="foto {cls}"><div class="foto-flaeche" role="img" aria-label="Platzhalter für ein Foto: {esc(text)}"></div>'
            f'<figcaption>Foto folgt: {text}</figcaption></figure>')


# ---------------------------------------------------------------- Navigation
NAV = [("physiotherapie/", "Physiotherapie"), ("ergotherapie/", "Ergotherapie"), ("therapiehof/", "Therapiehof"),
       ("ihr-termin/", "Ihr Termin"), ("praxis-team/", "Praxis und Team"), ("karriere/", "Karriere"), ("kontakt/", "Kontakt")]
FOOT_A = [("physiotherapie/", "Physiotherapie"), ("ergotherapie/", "Ergotherapie"), ("handtherapie/", "Handtherapie"),
          ("therapiehof/", "Therapiehof"), ("kurse/", "Kurse und Massage"), ("praxis-team/", "Praxis und Team"), ("karriere/", "Karriere")]
FOOT_B = [("ihr-termin/", "Ablauf, Rezept und Kosten"), ("termin/", "Termin anfragen"), ("kontakt/", "Kontakt und Anfahrt"),
          ("leichte-sprache/", "Leichte Sprache"), ("barrierefreiheit/", "Barrierefreiheit"), ("impressum/", "Impressum"),
          ("datenschutz/", "Datenschutz"), ("sitemap/", "Sitemap")]


# ---------------------------------------------------------------- pflegbare Blöcke (Entwurf 4)
def zeiten(kompakt=False):
    d = C.lade("oeffnungszeiten.json", {})
    zeilen = [z for z in d.get("zeilen") or [] if str(z.get("tage", "")).strip()]
    if not zeilen:
        return ('<p>' + ph("verbindliche Öffnungszeiten. Website, Kontaktseite und Google nennen heute drei verschiedene Fassungen. "
                           "Eintragen im Redaktionsbereich unter Öffnungszeiten.") + '</p>')
    rows = "".join(f'<tr><th scope="row">{esc(z.get("tage"))}</th><td>{esc(z.get("zeiten"))}</td></tr>' for z in zeilen)
    zus = "" if kompakt else C.absaetze(d.get("zusatz"))
    return f'<table class="zeiten"><caption class="sr-only">Öffnungszeiten</caption><tbody>{rows}</tbody></table>{zus}'


def zeiten_kurz():
    d = C.lade("oeffnungszeiten.json", {})
    zeilen = [z for z in d.get("zeilen") or [] if str(z.get("tage", "")).strip()]
    if not zeilen:
        return ph("Öffnungszeiten")
    text = "<br>".join(f'{esc(z.get("tage"))}: {esc(z.get("zeiten"))}' for z in zeilen)
    zus = str(d.get("zusatz") or "").strip()
    if zus:
        text += f'<br><span class="klein">{esc(zus)}</span>'
    return text


FRAGEN_STANDARD = [
    {"frage": "Brauche ich eine ärztliche Verordnung?",
     "antwort": "Für Physiotherapie und Ergotherapie brauchen Sie eine ärztliche Verordnung. Gesetzlich Versicherte erhalten sie als Kassenrezept, Privatversicherte als Privatrezept. Den Yoga-Kurs können Sie ohne Verordnung buchen."},
    {"frage": "Was muss ich zuzahlen?",
     "antwort": "Gesetzlich Versicherte zahlen in der Regel 10 Euro je Verordnung und 10 Prozent der Behandlungskosten. Kinder und Jugendliche unter 18 Jahren sind befreit, ebenso Menschen mit einem Befreiungsausweis ihrer Krankenkasse. Privat Versicherte erhalten eine Rechnung."},
    {"frage": "Wie sage ich einen Termin ab?",
     "antwort": "Bitte rufen Sie uns bis 24 Stunden vorher an."},
    {"frage": "Kommen Sie auch zu mir nach Hause?",
     "antwort": "Ja, wenn Ihre Ärztin oder Ihr Arzt den Hausbesuch auf der Verordnung vermerkt hat. Hausbesuche sind im Umkreis von 5 bis 10 km um Memmingen möglich, nur auf Anfrage. Derzeit ist die Kapazität begrenzt."},
    {"frage": "Ist die Praxis barrierefrei erreichbar?",
     "antwort": "Die Hauptpraxis liegt ebenerdig im Erdgeschoss des Postgebäudes, Haupteingang links. Der Eingang ist ohne Stufen, die Türen sind mindestens 90 cm breit, es gibt ein barrierefreies WC. Am Therapiehof gibt es einen Zugang ohne Stufen, ein barrierefreies WC und Parkplätze direkt am Hof."},
]


def fragen_liste():
    f = [x for x in C.lade("fragen.json", []) if x.get("aktiv", True) and str(x.get("frage", "")).strip()]
    return f or FRAGEN_STANDARD


def fragen_html(n=None):
    items = fragen_liste()[:n] if n else fragen_liste()
    out = ""
    for x in items:
        C.hwg_check("Frage " + str(x.get("frage")), x.get("antwort"))
        ant = ph_inline(C.absaetze(x.get("antwort")))
        out += f'<details class="frage"><summary><span>{esc(x.get("frage"))}</span></summary><div class="frage-text">{ant}</div></details>'
    return f'<div class="fragen">{out}</div>'


def fragen_schema():
    ents = []
    for x in fragen_liste():
        t = re.sub(r"\[\[.+?\]\]", "", str(x.get("antwort") or "")).strip()
        ents.append({"@type": "Question", "name": x.get("frage"), "acceptedAnswer": {"@type": "Answer", "text": t}})
    return {"@type": "FAQPage", "mainEntity": ents}


def meldungen():
    html = C.blk_meldungen("")
    return html.replace('<h2 id="aktuelles">Aktuelles</h2>', "").replace('class="news"', 'class="meldungen"')


def stellen_kurz(pre):
    st = [s for s in C.lade("stellen.json", []) if s.get("aktiv", True) and str(s.get("titel", "")).strip()]
    if not st:
        return "<p>Zurzeit ist keine Stelle ausgeschrieben. Initiativbewerbungen lesen wir trotzdem gern.</p>"
    return '<ul class="stellen-kurz">' + "".join(f'<li><span class="st-t">{esc(s.get("titel"))}</span> <span class="st-u">{esc(s.get("umfang"))}</span></li>' for s in st) + "</ul>"


def stellen_voll():
    st = [s for s in C.lade("stellen.json", []) if s.get("aktiv", True) and str(s.get("titel", "")).strip()]
    if not st:
        return "<p>Zurzeit ist keine Stelle ausgeschrieben. Initiativbewerbungen lesen wir trotzdem gern.</p>"
    lis = ""
    for s in st:
        besch = C.absaetze(s.get("beschreibung")) or "<p>" + ph("zwei bis drei Sätze zu Aufgaben, Schwerpunkt und Arbeitszeit dieser Stelle") + "</p>"
        lis += f'<li class="stelle"><h3>{esc(s.get("titel"))}</h3><p class="meta">{esc(s.get("umfang"))}</p>{besch}</li>'
    return f'<ul class="stellen">{lis}</ul>'


def kurse_html():
    ks = [k for k in C.lade("kurse.json", []) if k.get("aktiv", True) and str(k.get("name", "")).strip()]
    if not ks:
        return "<p>Zurzeit sind keine Kurse geplant. Fragen Sie gern telefonisch nach.</p>"
    rows = ""
    for k in ks:
        C.hwg_check("Kurs " + str(k.get("name")), k.get("beschreibung"))
        t = esc(k.get("termine")) or ph("Termine")
        p = esc(k.get("preis")) or ph("Preis")
        rows += f'<tr><th scope="row">{esc(k.get("name"))}<span class="kurs-b">{esc(k.get("beschreibung"))}</span></th><td>{t}</td><td>{p}</td></tr>'
    return ('<div class="tabelle-scroll" tabindex="0" role="region" aria-label="Kursübersicht"><table class="kurse"><caption class="sr-only">Kurse</caption>'
            '<thead><tr><th scope="col">Kurs</th><th scope="col">Termine</th><th scope="col">Preis</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def team_html(pre):
    t = C.blk_team("", pre)
    if t:
        return t
    return ("<p>" + ph("Teammitglieder mit Name, Rolle und Schwerpunkten, nur mit schriftlicher Einwilligung. "
                       "Eintragen im Redaktionsbereich unter Team.") + "</p>")


# ---------------------------------------------------------------- Bausteine
def cta(pre):
    return f"""<section class="abschluss" aria-labelledby="abschluss-h"><div class="wrap abschluss-grid">
<div><h2 id="abschluss-h">Termin vereinbaren</h2>
<p>Am schnellsten erreichen Sie uns telefonisch. Wenn Sie lieber schreiben, senden Sie uns eine kurze Anfrage, wir rufen zurück.</p></div>
<div class="abschluss-aktionen"><a class="btn btn-gelb" href="{pre}termin/">Termin anfragen</a><a class="btn btn-linie" href="tel:{D["telefon_link"]}">{D["telefon_anzeige"]}<span class="sr-only"> anrufen</span></a></div>
</div></section>"""


NOTFALL = ('<p class="notfall"><strong>In dringenden Fällen</strong> wenden Sie sich an den ärztlichen Bereitschaftsdienst '
           '<a href="tel:116117">116117</a>, im Notfall an den Rettungsdienst <a href="tel:112">112</a>.</p>')


def kopf(h1, lead="", eyebrow="", crumbs=None, pre="./"):
    bc = ""
    if crumbs:
        trail = f'<li><a href="{pre}">Startseite</a></li>' + "".join(f'<li><a href="{pre}{p}">{n}</a></li>' for p, n in crumbs[:-1])
        trail += f'<li><span aria-current="page">{crumbs[-1][1]}</span></li>'
        bc = f'<nav class="brotkrumen" aria-label="Brotkrumen"><ol>{trail}</ol></nav>'
    eb = f'<p class="eyebrow">{eyebrow}</p>' if eyebrow else ""
    ld = f'<p class="lead">{lead}</p>' if lead else ""
    return f'<header class="seitenkopf"><div class="wrap">{bc}{eb}<h1>{h1}</h1>{ld}</div></header>'


def schema_graph(extra=None, crumbs=None):
    g = [
        {"@type": "Physiotherapy", "@id": ABS + "#hauptpraxis", "name": NAME,
         "alternateName": "Praxis Piller", "url": ABS, "telephone": D["telefon_schema"],
         **({"email": EMAIL_V} if EMAIL_V else {}),
         "address": {"@type": "PostalAddress", "streetAddress": HP["strasse"], "postalCode": HP["plz"],
                     "addressLocality": HP["ort"], "addressRegion": "Bayern", "addressCountry": "DE"},
         "areaServed": {"@type": "City", "name": "Memmingen"},
         "openingHours": ["Mo-Th 08:00-17:00", "Fr 08:00-12:00"],
         "medicalSpecialty": ["https://schema.org/Physiotherapy"],
         "availableService": [{"@type": "MedicalTherapy", "name": n} for n in
                              ["Krankengymnastik", "Manuelle Therapie", "Krankengymnastik am Gerät",
                               "Klassische Massage", "Manuelle Lymphdrainage", "Wärmetherapie", "Kältetherapie",
                               "Ergotherapie", "Handtherapie", "Hausbesuch"]]},
        {"@type": "MedicalBusiness", "@id": ABS + "#therapiehof", "name": "Therapiehof Praxis Piller (Ergotherapie)",
         "parentOrganization": {"@id": ABS + "#hauptpraxis"}, "telephone": "+49 176 61062084",
         "address": {"@type": "PostalAddress", "streetAddress": TH["strasse"], "postalCode": TH["plz"],
                     "addressLocality": TH["ort"], "addressRegion": "Bayern", "addressCountry": "DE"}},
        {"@type": "WebSite", "@id": ABS + "#website", "url": ABS, "name": "Praxis Piller (Entwurf 4)", "inLanguage": "de-DE"},
    ]
    if crumbs:
        g.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": ABS + p} for i, (p, n) in enumerate([("", "Startseite")] + crumbs)]})
    if extra:
        g.append(extra)
    return json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False, indent=1)


def hinweis_banner():
    return C.hinweis_banner().replace("wrap-wide", "wrap")


def rahmen(path, title, desc, content, crumbs=None, extra_schema=None):
    depth = path.count("/")
    pre = "../" * depth if depth else "./"
    content = content.replace("{PRE}", pre)

    def L(p):
        return pre + p
    nav = "".join(f'<li><a href="{L(p)}"{" aria-current=\"page\"" if path.startswith(p) else ""}>{n}</a></li>' for p, n in NAV)
    fa = "".join(f'<li><a href="{L(p)}">{n}</a></li>' for p, n in FOOT_A)
    fb = "".join(f'<li><a href="{L(p)}">{n}</a></li>' for p, n in FOOT_B)
    logo = f'<img src="{pre}assets/logo-farbe.svg" width="1576" height="790" alt="{esc(NAME)}, zur Startseite">'
    return f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; font-src 'self'; form-action 'none'; base-uri 'self'; object-src 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#faf8f3">
<title>{esc(title)} | Praxis Piller (Entwurf 4)</title>
<meta name="description" content="{esc(desc)}">
<link rel="preload" href="{pre}assets/fonts/public-sans-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{pre}assets/fonts/source-serif-4-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{pre}assets/style.css">
<link rel="icon" href="{pre}assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{pre}assets/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="{pre}assets/apple-touch-icon.png">
<meta property="og:image" content="{ABS}assets/og-image.png">
<meta property="og:image:alt" content="{esc(NAME)}">
<script src="{pre}assets/site.js" defer></script>
<script type="application/ld+json">
{schema_graph(extra_schema, crumbs)}
</script>
</head>
<body>
<a class="skip" href="#inhalt">Zum Inhalt springen</a>
<aside class="entwurf-hinweis" aria-label="Hinweis zum Entwurf"><div class="wrap"><p>Entwurf 4 von NiWa Solutions zur Ansicht. Nicht die offizielle Website der Praxis Piller (www.praxis-piller.de). Gelb markierte Stellen sind Platzhalter.</p></div></aside>
<header class="kopf">
  <div class="wrap kopf-zeile">
    <a class="marke" href="{L("")}">{logo}</a>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="hauptmenue" hidden>Menü</button>
    <nav class="hauptnav" id="hauptmenue" aria-label="Hauptmenü"><ul>{nav}<li class="nur-menue"><a href="{L("termin/")}">Termin anfragen</a></li><li class="nur-menue"><a href="tel:{D["telefon_link"]}">Anrufen: {D["telefon_anzeige"]}</a></li></ul></nav>
    <div class="kopf-aktionen">
      <a class="btn btn-gelb btn-klein" href="{L("termin/")}">Termin anfragen</a>
    </div>
  </div>
</header>
{hinweis_banner()}
<main id="inhalt" tabindex="-1">
{content}
</main>
<footer class="fuss">
  <div class="wrap fuss-raster">
    <section class="fuss-praxis" aria-labelledby="fuss-h">
      <h2 id="fuss-h" class="sr-only">Praxis Piller</h2>
      <p class="fuss-name">{esc(NAME)}</p>
      <p><strong>Hauptpraxis</strong><br>{addr(HP)}<br>{HP["zusatz"]}</p>
      <p><strong>Therapiehof</strong><br>{addr(TH)}</p>
      <p>Telefon {TEL}<br>E-Mail {email()}</p>
    </section>
    <nav aria-labelledby="fuss-a"><h2 id="fuss-a">Behandlung und Praxis</h2><ul>{fa}</ul></nav>
    <nav aria-labelledby="fuss-b"><h2 id="fuss-b">Service und Rechtliches</h2><ul>{fb}</ul></nav>
  </div>
  <div class="wrap"><p class="fuss-entwurf">Entwurf 4 von NiWa Solutions, Stand {STAND}. Keine Cookies, kein Tracking, keine externen Schriften. Das Formular sendet im Entwurf nichts.</p></div>
</footer>
</body>
</html>
"""


# ---------------------------------------------------------------- Seiten
P = {}


def seite(path, title, desc, content, crumbs=None, extra=None):
    P[path] = (title, desc, content, crumbs, extra)


# Startseite ------------------------------------------------------------------
jahr = str(ANG.get("gruendungsjahr") or "").strip()
seit = esc(jahr) if jahr else ph("Gründungsjahr, heute steht dort „seit 30 Jahren“")
team_n = str(ANG.get("anzahl_team") or "").strip()

seite("", "Physiotherapie und Ergotherapie in Memmingen",
      "Praxis Piller in Memmingen: Physiotherapie, Ergotherapie, Handtherapie, Therapiehof und Hausbesuche. Lindentorstraße 22, Telefon 08331 48989.",
      f"""<section class="start" aria-labelledby="titel">
<div class="wrap start-raster">
  <div class="start-text">
    <h1 id="titel">Physiotherapie und Ergotherapie in Memmingen</h1>
    <p class="lead">Wir behandeln Kinder und Erwachsene auf ärztliche Verordnung. In zehn Behandlungsräumen in der Innenstadt, auf unserem Therapiehof und bei Ihnen zu Hause.</p>
    <div class="aktionen"><a class="btn btn-gelb" href="termin/">Termin anfragen</a><a class="btn btn-linie" href="tel:{D["telefon_link"]}">Anrufen: {D["telefon_anzeige"]}</a></div>
  </div>
  <aside class="kurzinfo" aria-labelledby="kurzinfo-h">
    <h2 id="kurzinfo-h">Auf einen Blick</h2>
    <dl>
      <div><dt>Öffnungszeiten</dt><dd>{zeiten_kurz()}</dd></div>
      <div><dt>Hauptpraxis</dt><dd>{addr(HP, ", ")}<br><span class="klein">{HP["zusatz"]}</span></dd></div>
      <div><dt>Abrechnung</dt><dd>{angabe("abrechnung", "Gesetzlich und privat Versicherte, Beihilfe, Berufsgenossenschaft, Selbstzahler: bitte bestätigen")}</dd></div>
    </dl>
  </aside>
</div>
</section>

<section class="abschnitt" aria-labelledby="anliegen-h">
<div class="wrap raster-2">
  <div class="abschnitt-kopf">
    <h2 id="anliegen-h">Wobei wir Sie begleiten</h2>
    <p>Am Anfang steht ein ausführliches Gespräch mit Untersuchung. Danach legen wir mit Ihnen fest, woran wir arbeiten, und stimmen uns bei Bedarf mit Ihrer Ärztin oder Ihrem Arzt ab.</p>
  </div>
  <ol class="anliegen">
    <li><a href="physiotherapie/"><span class="nr" aria-hidden="true">01</span><span class="a-t">Nach Operationen und Verletzungen</span><span class="a-b">Schritt für Schritt zurück zu Belastbarkeit und Alltag, abgestimmt auf die ärztlichen Vorgaben.</span></a></li>
    <li><a href="physiotherapie/"><span class="nr" aria-hidden="true">02</span><span class="a-t">Rücken, Nacken und Gelenke</span><span class="a-b">Krankengymnastik, Manuelle Therapie und Training am Gerät unter Anleitung.</span></a></li>
    <li><a href="ergotherapie/#kinder"><span class="nr" aria-hidden="true">03</span><span class="a-t">Kinder in ihrer Entwicklung</span><span class="a-b">Ergotherapie für Motorik, Wahrnehmung und Konzentration, mit regelmäßiger Rückmeldung an die Eltern.</span></a></li>
    <li><a href="ergotherapie/#erwachsene"><span class="nr" aria-hidden="true">04</span><span class="a-t">Neurologische Erkrankungen</span><span class="a-b">Nach einem Schlaganfall, bei Parkinson oder Multipler Sklerose: Physiotherapie und Ergotherapie unter einem Dach.</span></a></li>
    <li><a href="handtherapie/"><span class="nr" aria-hidden="true">05</span><span class="a-t">Hand und Arm</span><span class="a-b">Handtherapie nach Operationen, nach Verletzungen und bei rheumatischen Erkrankungen.</span></a></li>
    <li><a href="ihr-termin/#hausbesuch"><span class="nr" aria-hidden="true">06</span><span class="a-t">Wenn der Weg in die Praxis nicht möglich ist</span><span class="a-b">Hausbesuche im Umkreis von 5 bis 10 km, nur auf Anfrage und wenn Ihre Verordnung sie vorsieht. Derzeit ist die Kapazität begrenzt.</span></a></li>
  </ol>
</div>
</section>

<section class="abschnitt abschnitt-hell" aria-labelledby="bereiche-h">
<div class="wrap">
  <h2 id="bereiche-h" class="h-zentral">Zwei Fachbereiche, ein Team</h2>
  <div class="bereiche">
    <article class="bereich">
      {foto("Behandlungsraum Physiotherapie mit Therapeutin und Patient")}
      <h3><a href="physiotherapie/">Physiotherapie</a></h3>
      <p>Bewegung, Kraft und Koordination. Wir arbeiten mit bewährten Konzepten wie Manueller Therapie, Bobath und PNF und trainieren mit Ihnen an Geräten, damit Sie im Alltag wieder sicherer werden.</p>
      <p class="mehr"><a href="physiotherapie/">Physiotherapie im Überblick</a></p>
    </article>
    <article class="bereich">
      {foto("Ergotherapie mit einem Kind am Tisch, Hände im Bild")}
      <h3><a href="ergotherapie/">Ergotherapie</a></h3>
      <p>Selbstständigkeit im Alltag, in Schule, Beruf und zu Hause. Für Kinder ebenso wie für Erwachsene, in der Praxis, auf dem Therapiehof und bei Ihnen daheim.</p>
      <p class="mehr"><a href="ergotherapie/">Ergotherapie im Überblick</a></p>
    </article>
  </div>
</div>
</section>

<section class="abschnitt" aria-labelledby="weg-h">
<div class="wrap raster-2">
  <div class="abschnitt-kopf">
    <h2 id="weg-h">Ihr Weg zum ersten Termin</h2>
    <p>Alles Weitere zu Rezept, Zuzahlung und Ablauf finden Sie unter <a href="ihr-termin/">Ablauf, Rezept und Kosten</a>.</p>
  </div>
  <ol class="schritte">
    <li><h3>Verordnung erhalten</h3><p>Ihre Ärztin oder Ihr Arzt stellt eine Heilmittelverordnung aus. Die Behandlung sollte in der Regel innerhalb von 28 Tagen nach dem Ausstellungsdatum beginnen.</p></li>
    <li><h3>Termin vereinbaren</h3><p>Rufen Sie uns an oder senden Sie eine <a href="termin/">Terminanfrage</a>. Wir stimmen die Termine gemeinsam mit Ihnen ab.</p></li>
    <li><h3>Zum ersten Termin kommen</h3><p>Bringen Sie die Verordnung, Ihre Versichertenkarte, vorhandene Befunde und ein Handtuch mit. Bequeme Kleidung erleichtert die Untersuchung.</p></li>
    <li><h3>Gemeinsam Ziele festlegen</h3><p>Nach Gespräch und Untersuchung planen wir die Behandlung mit Ihnen und zeigen Ihnen Übungen für zu Hause.</p></li>
  </ol>
</div>
</section>

<section class="abschnitt abschnitt-dunkel" aria-labelledby="hof-h">
<div class="wrap raster-hof">
  <div>
    <p class="eyebrow">Zweigstelle seit 1. Januar 2026</p>
    <h2 id="hof-h">Der Therapiehof: Ergotherapie mit Tieren</h2>
    <p>In der Stadtweiherstraße 88 arbeitet die Diplom-Ergotherapeutin Sabine Horn mit Pferden, Hunden und Hoftieren. Die Tiere begleiten die Therapie und schaffen einen Rahmen, in dem Kinder und Erwachsene gern mitarbeiten.</p>
    <p>Seit der Therapiehof zur Praxis Piller gehört, ist Ergotherapie dort auch auf Kassenrezept möglich.</p>
    <p class="mehr"><a href="therapiehof/">Mehr über den Therapiehof</a></p>
  </div>
  {foto("Therapiehof in der Stadtweiherstraße, Pferd auf der Koppel")}
</div>
</section>

<section class="abschnitt" aria-labelledby="praxis-h">
<div class="wrap raster-2">
  <div class="abschnitt-kopf">
    <h2 id="praxis-h">Mitten in Memmingen</h2>
    <p>Die Hauptpraxis liegt im Postgebäude an der Lindentorstraße, rund 300 Meter vom Busbahnhof. Physiotherapie, Ergotherapie, Massage und Empfang arbeiten unter einem Dach und sprechen sich kurz ab, wenn Sie in beiden Bereichen behandelt werden. Geführt wird die Praxis von Nikolas und Birgit Piller.</p>
    <p class="mehr"><a href="praxis-team/">Praxis und Team kennenlernen</a></p>
  </div>
  <dl class="fakten">
    <div><dt>Gegründet</dt><dd>{seit}</dd></div>
    <div><dt>Behandlungsräume</dt><dd>10</dd></div>
    <div><dt>Standorte in Memmingen</dt><dd>2</dd></div>
    <div><dt>Therapeutinnen und Therapeuten</dt><dd>{esc(team_n) if team_n else ph("Anzahl")}</dd></div>
    <div><dt>Beschäftigte insgesamt</dt><dd>19</dd></div>
  </dl>
</div>
</section>

{"" if not meldungen() else f'''<section class="abschnitt abschnitt-hell" aria-labelledby="aktuelles-h"><div class="wrap raster-2"><div class="abschnitt-kopf"><h2 id="aktuelles-h">Aktuelles</h2></div>{meldungen()}</div></section>'''}

<section class="abschnitt" aria-labelledby="fragen-h">
<div class="wrap raster-2">
  <div class="abschnitt-kopf">
    <h2 id="fragen-h">Häufige Fragen</h2>
    <p>Weitere Antworten unter <a href="ihr-termin/">Ablauf, Rezept und Kosten</a>. Oder fragen Sie uns direkt: {TEL}.</p>
  </div>
  {fragen_html(5)}
</div>
</section>

<section class="band-gelb" aria-labelledby="karriere-h">
<div class="wrap raster-2">
  <div>
    <h2 id="karriere-h">Wir suchen Kolleginnen und Kollegen</h2>
    <p>Für Physiotherapie und Ergotherapie, in Voll- oder Teilzeit. Berufseinsteigerinnen und Berufseinsteiger sind willkommen.</p>
    <p class="mehr"><a href="karriere/">Arbeiten bei der Praxis Piller</a></p>
  </div>
  {stellen_kurz("./")}
</div>
</section>

<section class="abschnitt" aria-labelledby="kontakt-h">
<div class="wrap">
  <h2 id="kontakt-h">Kontakt und Öffnungszeiten</h2>
  <div class="kontakt-raster">
    <div><h3>Hauptpraxis</h3><address>{addr(HP)}<br>{HP["zusatz"]}</address><p><a href="kontakt/#anfahrt">Anfahrt und Parken</a></p></div>
    <div><h3>Therapiehof</h3><address>{addr(TH)}</address><p><a href="therapiehof/">Zum Therapiehof</a></p></div>
    <div><h3>Öffnungszeiten</h3>{zeiten()}</div>
    <div><h3>Telefon und E-Mail</h3><p class="gross">{TEL}</p><p>{email()}</p></div>
  </div>
</div>
</section>
""")

# Physiotherapie --------------------------------------------------------------
THERAPIEFORMEN = [
    ("Krankengymnastik (KG)", "Gezielte Übungen für Beweglichkeit, Kraft, Ausdauer und Haltung, abgestimmt auf Ihren Befund. So heißt die Physiotherapie auf den meisten ärztlichen Verordnungen."),
    ("Manuelle Therapie", "Untersuchung und Behandlung von Gelenken und Wirbelsäule mit den Händen, ergänzt durch aktive Übungen."),
    ("Krankengymnastik am Gerät (KGG)", "Training an Geräten unter Anleitung, um Muskulatur und Belastbarkeit planvoll aufzubauen."),
    ("Krankengymnastik nach Bobath", "Ein Behandlungskonzept für Menschen mit Erkrankungen des Nervensystems, etwa nach einem Schlaganfall."),
    ("PNF", "Propriozeptive Neuromuskuläre Fazilitation: Bewegungsabläufe werden mit gezielten Reizen angebahnt und geübt."),
    ("Krankengymnastik nach Brügger", "Ein Konzept, das Haltung und Bewegungsgewohnheiten im Alltag in den Mittelpunkt stellt."),
    ("Skoliosebehandlung nach Lehnert-Schroth", "Übungen bei seitlicher Verkrümmung der Wirbelsäule nach dem Konzept Lehnert-Schroth."),
    ("Beckenbodentherapie nach dem Tanzberger-Konzept", "Wahrnehmung und Training der Beckenbodenmuskulatur nach dem Tanzberger-Konzept."),
    ("Atemtherapie", "Übungen für eine bewusste, ruhige und wirksame Atmung."),
    ("Triggerpunktbehandlung", "Behandlung von tastbar verhärteten Stellen in der Muskulatur."),
    ("Schlingentisch und Traktion", "Übungen mit Entlastung in Schlingen sowie dosierter Zug an Gelenken."),
    ("Kinesiologisches Tapen", "Elastische Bänder auf der Haut, die eine Behandlung ergänzen können."),
    ("Vibrationstraining", "Training auf einer vibrierenden Platte (Galileo)."),
    ("Schröpfen", "Eine Massageform mit kleinen Saugglocken auf der Haut."),
    ("Klassische Massage", "Massage als therapeutische Leistung, abgestimmt auf Ihren Befund und Ihre Verordnung."),
    ("Manuelle Lymphdrainage", "Sanfte Behandlung des Lymphsystems, wenn sie ärztlich verordnet ist."),
    ("Wärmetherapie und Kältetherapie", "Zur Ergänzung der Behandlung, zum Beispiel mit der Heißen Rolle oder mit Eis."),
]

seite("physiotherapie/", "Physiotherapie und Krankengymnastik in Memmingen",
      "Physiotherapie in der Praxis Piller, Memmingen: Krankengymnastik, Manuelle Therapie, Bobath, PNF, Gerätetraining und Hausbesuche.",
      kopf("Physiotherapie",
           "Physiotherapie setzt dort an, wo Bewegung eingeschränkt ist oder Schmerzen den Alltag bestimmen. Wir untersuchen genau, erklären Ihnen den Befund und arbeiten mit Ihnen aktiv an Beweglichkeit, Kraft und Koordination. Auf Ihrer Verordnung steht dafür meist Krankengymnastik, kurz KG.",
           "Fachbereich", [("physiotherapie/", "Physiotherapie")], "../") + f"""
<section class="abschnitt" aria-labelledby="fuerwen-h"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="fuerwen-h">Für wen</h2><p>Wir behandeln Menschen jeden Alters auf ärztliche Verordnung oder auf Privatrezept.</p></div>
  <ul class="liste-linien">
    <li><h3>Nach Operationen und Unfällen</h3><p>Etwa nach einem Gelenkersatz an Knie oder Hüfte, nach Eingriffen an der Schulter oder nach Knochenbrüchen. Wir richten uns nach den Vorgaben der Klinik und steigern die Belastung schrittweise.</p></li>
    <li><h3>Bei Beschwerden an Rücken, Nacken und Gelenken</h3><p>Wir suchen mit Ihnen nach den Ursachen im Bewegungsverhalten und erarbeiten Übungen, die Sie selbstständig fortführen können.</p></li>
    <li><h3>Bei neurologischen Erkrankungen</h3><p>Nach einem Schlaganfall, bei Parkinson oder Multipler Sklerose üben wir Gleichgewicht, Gehen und Alltagsbewegungen.</p></li>
    <li><h3>Kraft und Gleichgewicht</h3><p>Kraft und Gleichgewicht trainieren, um sicherer zu gehen und Stürzen vorzubeugen.</p></li>
  </ul>
</div></section>
<section class="abschnitt abschnitt-hell" aria-labelledby="formen-h"><div class="wrap">
  <h2 id="formen-h">Therapieformen</h2>
  <p class="einleitung">Krankengymnastik ist der Kern der Physiotherapie. Welche Behandlung infrage kommt, ergibt sich aus Ihrer Verordnung und unserem Befund. Die folgenden Verfahren bieten wir an.</p>
  <dl class="formen">{"".join(f"<div><dt>{n}</dt><dd>{t}</dd></div>" for n, t in THERAPIEFORMEN)}</dl>
</div></section>
<section class="abschnitt" aria-labelledby="bereiche2-h"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="bereiche2-h">Fachgebiete</h2></div>
  <p class="spalten">Chirurgie und Unfallchirurgie · Orthopädie · Neurologie · Innere Medizin · Onkologie · Pädiatrie · Sportphysiotherapie</p>
</div></section>
<section class="abschnitt abschnitt-hell" aria-labelledby="ergaenzend-h"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="ergaenzend-h">Ergänzend</h2></div>
  <ul class="liste-linien">
    <li><h3><a href="{{PRE}}kurse/">Kurse</a></h3><p>Zurzeit bieten wir Yoga als Gruppenkurs an. Termine und Preise nennen wir Ihnen gern am Telefon.</p></li>
    <li><h3><a href="{{PRE}}ihr-termin/#hausbesuch">Hausbesuch</a></h3><p>Wenn Ihre Verordnung einen Hausbesuch vorsieht, kommen wir im Umkreis von 5 bis 10 km zu Ihnen, nur auf Anfrage. Derzeit ist die Kapazität begrenzt.</p></li>
  </ul>
</div></section>
{cta("../")}""", [("physiotherapie/", "Physiotherapie")])

# Ergotherapie ----------------------------------------------------------------
seite("ergotherapie/", "Ergotherapie in Memmingen",
      "Ergotherapie in der Praxis Piller, Memmingen: für Kinder und Erwachsene, in der Praxis, auf dem Therapiehof und als Hausbesuch.",
      kopf("Ergotherapie",
           "Ergotherapie unterstützt Menschen darin, ihren Alltag möglichst selbstständig zu gestalten: in der Schule, im Beruf und zu Hause. Wir üben konkret das, was für Sie oder Ihr Kind gerade wichtig ist.",
           "Fachbereich", [("ergotherapie/", "Ergotherapie")], "../") + f"""
<section class="abschnitt" aria-labelledby="kinder"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="kinder">Kinder und Jugendliche</h2>{foto("Ergotherapie mit einem Kind, Feinmotorik am Tisch")}</div>
  <div class="fliesstext">
    <p>Manche Kinder brauchen mehr Zeit, um sich anzuziehen, einen Stift sicher zu führen oder sich in der Schule zu konzentrieren. In der Ergotherapie arbeiten wir spielerisch und zugleich zielgerichtet an Fein- und Grobmotorik, Wahrnehmung, Gleichgewicht und Ausdauer.</p>
    <p>Eltern sind dabei wichtige Partner: Wir besprechen regelmäßig, was Ihr Kind gelernt hat und wie Sie es im Alltag unterstützen können. Auf Wunsch stimmen wir uns mit Kindergarten oder Schule ab.</p>
  </div>
</div></section>
<section class="abschnitt abschnitt-hell" aria-labelledby="erwachsene"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="erwachsene">Erwachsene</h2></div>
  <ul class="liste-linien">
    <li><h3>Nach Schlaganfall und bei neurologischen Erkrankungen</h3><p>Bei Parkinson, Multipler Sklerose oder Demenz üben wir Bewegungsabläufe, Gedächtnis und eine verlässliche Tagesstruktur.</p></li>
    <li><h3>Nach Unfällen und Operationen</h3><p>Alltagsbewegungen neu erlernen, Gelenke schützen, Hilfsmittel auswählen und erproben.</p></li>
    <li><h3>Selbstständig bleiben im Alltag</h3><p>Wir prüfen mit Ihnen, was zu Hause Sicherheit gibt, und trainieren die Tätigkeiten, die Ihnen wichtig sind.</p></li>
  </ul>
</div></section>
<section class="abschnitt" aria-labelledby="formen-e"><div class="wrap">
  <h2 id="formen-e">Behandlungsformen</h2>
  <p class="einleitung">Die Heilmittel-Richtlinie unterscheidet vier ergotherapeutische Behandlungsformen. Welche Ihre Ärztin oder Ihr Arzt verordnet, richtet sich nach Ihrem Bedarf.</p>
  <dl class="formen formen-4">
    <div><dt>Motorisch-funktionelle Behandlung</dt><dd>Bei Einschränkungen von Arm und Hand, einschließlich <a href="../handtherapie/">Handtherapie</a>, Narbenbehandlung und Hilfsmittelberatung.</dd></div>
    <div><dt>Sensomotorisch-perzeptive Behandlung</dt><dd>Grob- und Feinmotorik, Schreibbewegungen, Gleichgewicht, Koordination und Wahrnehmung.</dd></div>
    <div><dt>Psychisch-funktionelle Behandlung</dt><dd>Tagesstruktur, Handlungsplanung, Problemlösung und Selbstvertrauen.</dd></div>
    <div><dt>Hirnleistungstraining</dt><dd>Konzentration, Aufmerksamkeit und Gedächtnis gezielt üben.</dd></div>
  </dl>
</div></section>
<section class="abschnitt abschnitt-hell" aria-labelledby="orte-e"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="orte-e">Drei Orte für Ihre Behandlung</h2></div>
  <ul class="liste-linien">
    <li><h3>Hauptpraxis</h3><p>{addr(HP, ", ")}, im Postgebäude.</p></li>
    <li><h3><a href="../therapiehof/">Therapiehof</a></h3><p>Ergotherapie mit Tieren in der Stadtweiherstraße 88.</p></li>
    <li><h3><a href="../ihr-termin/#hausbesuch">Bei Ihnen zu Hause</a></h3><p>Wenn der Hausbesuch auf der Verordnung vermerkt ist.</p></li>
  </ul>
</div></section>
{cta("../")}""", [("ergotherapie/", "Ergotherapie")])

# Handtherapie ----------------------------------------------------------------
seite("handtherapie/", "Handtherapie in Memmingen",
      "Handtherapie in der Praxis Piller, Memmingen: nach Operationen und Verletzungen der Hand, bei Arthrose und rheumatischen Erkrankungen.",
      kopf("Handtherapie",
           "Für fast jede Tätigkeit im Alltag brauchen wir unsere Hände. Nach einer Operation oder Verletzung kommt es darauf an, Beweglichkeit, Kraft und Gefühl planvoll und in enger Abstimmung mit der behandelnden Klinik zurückzugewinnen.",
           "Ergotherapie", [("ergotherapie/", "Ergotherapie"), ("handtherapie/", "Handtherapie")], "../") + f"""
<section class="abschnitt" aria-labelledby="anlass-h"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="anlass-h">Anlässe</h2><p>Die Handtherapie führen bei uns hauptsächlich Ergotherapeutinnen und Ergotherapeuten durch.</p></div>
  <p class="spalten">nach Operationen an der Hand · Verletzungen von Sehnen, Bändern und Nerven · Morbus Sudeck (CRPS) · Arthrose · chronische Polyarthritis · nach Amputationen · Narben, die die Bewegung einschränken</p>
</div></section>
<section class="abschnitt abschnitt-hell" aria-labelledby="mittel-h"><div class="wrap">
  <h2 id="mittel-h">Was wir einsetzen</h2>
  <dl class="formen">
    <div><dt>Gelenkmobilisation und manuelle Behandlung</dt><dd>Vorsichtige, dosierte Bewegung der betroffenen Gelenke.</dd></div>
    <div><dt>Kräftigung und Stabilisation</dt><dd>Übungen für Griffkraft und Feinmotorik.</dd></div>
    <div><dt>Narbenbehandlung</dt><dd>Damit Haut und Gewebe beweglich bleiben.</dd></div>
    <div><dt>Sensibilitätstraining</dt><dd>Training des Tastsinns nach Nervenverletzungen.</dd></div>
    <div><dt>Wärme und Kälte</dt><dd>Wärmetherapie und Kältetherapie zur Vorbereitung der Übungen, zum Beispiel mit der Heißen Rolle oder mit Eis.</dd></div>
    <div><dt>Schienen und Tape</dt><dd>Zur Entlastung und Führung, abgestimmt mit der behandelnden Ärztin oder dem Arzt.</dd></div>
    <div><dt>Gelenkschutz im Alltag</dt><dd>Wie Sie Hände bei Arthrose und Rheuma entlasten.</dd></div>
    <div><dt>Stumpfabhärtung und Prothesentraining</dt><dd>Nach Amputationen an Hand oder Arm.</dd></div>
  </dl>
</div></section>
{cta("../")}""", [("ergotherapie/", "Ergotherapie"), ("handtherapie/", "Handtherapie")])

# Therapiehof -----------------------------------------------------------------
seite("therapiehof/", "Therapiehof: Ergotherapie mit Tieren in Memmingen",
      "Therapiehof der Praxis Piller, Stadtweiherstraße 88, Memmingen: tiergestützte Ergotherapie auf Kassenrezept und privat. Leitung Sabine Horn.",
      kopf("Der Therapiehof",
           "Ergotherapie mit Pferden, Hunden und Hoftieren, auf Kassenrezept und privat. Seit 1. Januar 2026 gehört der Therapiehof in der Stadtweiherstraße 88 zur Praxis Piller.",
           "Zweigstelle Ergotherapie", [("therapiehof/", "Therapiehof")], "../") + f"""
<section class="abschnitt" aria-labelledby="horn-h"><div class="wrap raster-2">
  <div class="abschnitt-kopf">{foto("Sabine Horn mit einem Therapiepferd, nur mit ihrer Zustimmung")}</div>
  <div class="fliesstext">
    <h2 id="horn-h">Leitung: Sabine Horn</h2>
    <p>Sabine Horn ist Diplom-Ergotherapeutin mit einer Weiterbildung in tiergestützter Therapie. Sie hat den Therapiehof aufgebaut und führt ihn seit 2026 als Zweigstelle der Praxis Piller. Dadurch ist Ergotherapie auf dem Hof jetzt auch auf Kassenrezept möglich.</p>
    <p>Die Tiere sind keine Attraktion, sondern Teil der Therapie: Sie geben Anlass zu Bewegung und Kontakt, fordern Aufmerksamkeit und schaffen eine Umgebung, in der viele Kinder und Erwachsene leichter mitarbeiten.</p>
  </div>
</div></section>
<section class="abschnitt abschnitt-hell" aria-labelledby="wissen-h"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="wissen-h">Gut zu wissen</h2></div>
  <ul class="liste-linien">
    <li><h3>Termine</h3><p>Telefon {HOF_TEL}. Behandlungstermine gibt es nach Absprache.</p></li>
    <li><h3>Kleidung und Allergien</h3><p>{angabe("therapiehof_hinweise", "Hinweise zu wetterfester Kleidung, Tierhaaren und Allergien")}</p></li>
    <li><h3>Anfahrt und Parken</h3><p>{addr(TH, ", ")}. {angabe("parken_therapiehof", "Anfahrt, Parken und Zugang am Therapiehof")}</p></li>
  </ul>
</div></section>
<section class="abschnitt" aria-labelledby="extern-h"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="extern-h">Mehr über den Hof</h2></div>
  <p>Der Therapiehof hat eine eigene Website: <a href="https://natierlich-fit.de/" rel="noopener">natierlich-fit.de</a> (externe Website). {ph("Verlinkung mit Frau Horn abstimmen")}</p>
</div></section>
{cta("../")}""", [("therapiehof/", "Therapiehof")])

# Ihr Termin ------------------------------------------------------------------
seite("ihr-termin/", "Ablauf, Rezept und Kosten",
      "Praxis Piller Memmingen: Was Sie zum ersten Termin mitbringen, was Sie zuzahlen, wie Hausbesuche und Absagen funktionieren.",
      kopf("Ablauf, Rezept und Kosten",
           "Hier finden Sie alles, was Sie vor dem ersten Termin wissen sollten. Wenn danach noch etwas offen ist, rufen Sie uns gern an.",
           "Ihr Termin", [("ihr-termin/", "Ablauf, Rezept und Kosten")], "../") + f"""
<nav class="sprungmarken wrap" aria-label="Auf dieser Seite"><ul>
<li><a href="#verordnung">Verordnung</a></li><li><a href="#kosten">Kosten</a></li><li><a href="#erster-termin">Erster Termin</a></li><li><a href="#absage">Absage</a></li><li><a href="#hausbesuch">Hausbesuch</a></li><li><a href="#fragen">Fragen</a></li></ul></nav>
<section class="abschnitt" aria-labelledby="verordnung"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="verordnung">Die Verordnung</h2></div>
  <div class="fliesstext">
    <p>Für Physiotherapie und Ergotherapie auf Kosten der gesetzlichen Krankenkasse brauchen Sie eine Heilmittelverordnung. Sie wird von Ihrer Haus- oder Fachärztin beziehungsweise Ihrem Haus- oder Facharzt ausgestellt.</p>
    <p>Die Behandlung sollte in der Regel innerhalb von 28 Tagen nach dem Ausstellungsdatum beginnen. Ist ein dringlicher Behandlungsbedarf angekreuzt, innerhalb von 14 Tagen. Melden Sie sich deshalb bitte bald nach dem Arztbesuch bei uns.</p>
    <p>Wenn weitere Behandlungen nötig sind, stellt Ihre Ärztin oder Ihr Arzt eine neue Verordnung aus. Teilweise kümmern wir uns um die Rückmeldung, oft übernehmen das Patientinnen und Patienten selbst.</p>
  </div>
</div></section>
<section class="abschnitt abschnitt-hell" aria-labelledby="kosten"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="kosten">Kosten</h2></div>
  <div class="tabelle-scroll" tabindex="0" role="region" aria-label="Kosten nach Versicherung"><table class="kosten"><caption class="sr-only">Kosten nach Art der Versicherung</caption>
    <thead><tr><th scope="col">Versicherung</th><th scope="col">Was auf Sie zukommt</th></tr></thead>
    <tbody>
      <tr><th scope="row">Gesetzlich versichert</th><td>10 Euro je Verordnung und 10 Prozent der Behandlungskosten. Kinder und Jugendliche unter 18 Jahren sind befreit, ebenso Menschen mit Befreiungsausweis.</td></tr>
      <tr><th scope="row">Privat versichert und Beihilfe</th><td>Sie erhalten eine Rechnung und reichen sie bei Ihrer Versicherung ein. Eine Preisübersicht erhalten Sie auf Anfrage.</td></tr>
      <tr><th scope="row">Berufsgenossenschaft</th><td>Wir nehmen Verordnungen der Berufsgenossenschaft an. Die Kosten übernimmt die Berufsgenossenschaft.</td></tr>
    </tbody></table></div>
</div></section>
<section class="abschnitt" aria-labelledby="erster-termin"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="erster-termin">Der erste Termin</h2></div>
  <div class="fliesstext">
    <p>Zu Beginn sprechen wir über Ihre Beschwerden, Ihre Vorgeschichte und das, was Sie im Alltag wieder können möchten. Danach untersuchen wir Sie und besprechen den Befund mit Ihnen. Auf dieser Grundlage planen wir die weiteren Termine.</p>
    <h3>Bitte mitbringen</h3>
    <ul class="haken"><li>die ärztliche Verordnung</li><li>Ihre Versichertenkarte</li><li>Arztbriefe, Operationsberichte oder Röntgenbefunde, falls vorhanden</li><li>bequeme Kleidung und ein großes Handtuch</li></ul>
    <p>Die Dauer des ersten Termins ist unterschiedlich.</p>
  </div>
</div></section>
<section class="abschnitt abschnitt-hell" aria-labelledby="absage"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="absage">Wenn Sie absagen müssen</h2></div>
  <div class="fliesstext"><p>Bitte sagen Sie bis 24 Stunden vorher telefonisch ab: {TEL}. So können wir den Termin an andere Patientinnen und Patienten vergeben.</p></div>
</div></section>
<section class="abschnitt" aria-labelledby="hausbesuch"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="hausbesuch">Hausbesuch</h2></div>
  <div class="fliesstext">
    <p>Wenn Sie aus gesundheitlichen Gründen nicht in die Praxis kommen können, behandeln wir Sie zu Hause oder in Ihrer Pflegeeinrichtung. Voraussetzung ist, dass Ihre Ärztin oder Ihr Arzt den Hausbesuch auf der Verordnung vermerkt.</p>
    <p>Einzugsgebiet: {angabe("hausbesuch_gebiet", "in welchem Umkreis um Memmingen Hausbesuche möglich sind")}</p>
    <p>Angehörige können den Termin gern für Sie vereinbaren.</p>
  </div>
</div></section>
<section class="abschnitt abschnitt-hell" aria-labelledby="fragen"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="fragen">Häufige Fragen</h2></div>
  {fragen_html()}
</div></section>
<section class="abschnitt" aria-labelledby="zugang"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="zugang">Zugang zur Praxis</h2></div>
  <div class="fliesstext"><p>Die Hauptpraxis liegt im Erdgeschoss des Postgebäudes, Haupteingang links. {angabe("zugang", "Stufen, Türbreiten, barrierefreies WC und Parkplatz für Menschen mit Behinderung")}</p></div>
</div></section>
{cta("../")}""", [("ihr-termin/", "Ablauf, Rezept und Kosten")], fragen_schema())

# Kurse -----------------------------------------------------------------------
seite("kurse/", "Yoga und Gutscheine in Memmingen",
      "Yoga-Kurs der Praxis Piller in Memmingen. Klassische Massage und manuelle Lymphdrainage als therapeutische Leistung, Gutscheine in der Praxis.",
      kopf("Kurse und Massage",
           "Zurzeit bieten wir Yoga als Gruppenkurs an. Klassische Massage und manuelle Lymphdrainage gehören zu unseren therapeutischen Leistungen. Gutscheine können Sie in der Praxis erwerben.",
           "Kurse", [("kurse/", "Kurse und Massage")], "../") + f"""
<section class="abschnitt" aria-labelledby="kurse-h"><div class="wrap">
  <h2 id="kurse-h">Aktuelle Kurse</h2>
  {kurse_html()}
  <p>Anmeldung und Fragen: {TEL}. {ph("Gruppengröße und ob Krankenkassen den Yoga-Kurs bezuschussen")}</p>
</div></section>
<section class="abschnitt abschnitt-hell" aria-labelledby="massage-h"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="massage-h">Massage und Gutscheine</h2></div>
  <div class="fliesstext"><p>Klassische Massage und manuelle Lymphdrainage bieten wir im Rahmen der Therapie an. Gutscheine können Sie in der Praxis erwerben.</p>
  <p>{ph("Dauer, Preise und wie Sie einen Gutschein erhalten")}</p></div>
</div></section>
{cta("../")}""", [("kurse/", "Kurse und Massage")])

# Praxis und Team -------------------------------------------------------------
seite("praxis-team/", "Praxis und Team",
      "Die Praxis Piller in Memmingen: zehn Behandlungsräume im Postgebäude, ein Team aus Physiotherapie, Ergotherapie, Massage und Empfang.",
      kopf("Praxis und Team",
           "Zehn Behandlungsräume, ein Trainingsbereich mit Geräten und ein Team aus Physiotherapie, Ergotherapie, Massage und Empfang. Geführt von Nikolas und Birgit Piller.",
           "Über uns", [("praxis-team/", "Praxis und Team")], "../") + f"""
<section class="abschnitt" aria-labelledby="leitung-h"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="leitung-h">Praxisleitung</h2>{foto("Nikolas und Birgit Piller in der Praxis")}</div>
  <div class="fliesstext">
    <p>Die Praxis führen Nikolas und Birgit Piller. Bei uns steht der Klient im Mittelpunkt.</p>
    <p>Den Therapiehof leitet Sabine Horn.</p>
    <p>Wir bilden uns regelmäßig fort und tauschen uns im Team über Behandlungsverläufe aus, besonders dann, wenn Patientinnen und Patienten in Physiotherapie und Ergotherapie zugleich behandelt werden.</p>
  </div>
</div></section>
<section class="abschnitt abschnitt-hell" aria-labelledby="team-h"><div class="wrap">
  <h2 id="team-h">Das Team</h2>
  {team_html("../")}
</div></section>
<section class="abschnitt" aria-labelledby="raeume-h"><div class="wrap">
  <h2 id="raeume-h">Die Räume</h2>
  <div class="bereiche">{foto("Empfang")}{foto("Trainingsbereich mit Geräten")}</div>
</div></section>
{cta("../")}""", [("praxis-team/", "Praxis und Team")])

# Karriere --------------------------------------------------------------------
seite("karriere/", "Karriere: Physiotherapie und Ergotherapie in Memmingen",
      "Jobs in Memmingen: Die Praxis Piller sucht Physiotherapeuten und Ergotherapeuten (m/w/d) in Voll- oder Teilzeit.",
      kopf("Arbeiten bei der Praxis Piller",
           "Ein großes, eingespieltes Team, zwei Fachbereiche unter einem Dach und ein Therapiehof, den es so in der Region selten gibt. Wir suchen Kolleginnen und Kollegen, die gern mit Menschen arbeiten.",
           "Karriere", [("karriere/", "Karriere")], "../") + f"""
<section class="abschnitt" aria-labelledby="stellen-h"><div class="wrap">
  <h2 id="stellen-h">Offene Stellen</h2>
  {stellen_voll()}
</div></section>
<section class="abschnitt abschnitt-hell" aria-labelledby="bieten-h"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="bieten-h">Was Sie erwartet</h2></div>
  <ul class="liste-linien">
    <li><h3>Arbeit im Team</h3><p>Physiotherapie und Ergotherapie arbeiten Tür an Tür. Fallbesprechungen und kurze Wege gehören zum Alltag.</p></li>
    <li><h3>Ausstattung</h3><p>Zehn Behandlungsräume, ein Trainingsbereich mit Geräten und der Therapiehof für tiergestützte Ergotherapie.</p></li>
    <li><h3>Fortbildung</h3><p>Es gibt ein Fortbildungsbudget und zusätzliche freie Tage für Fortbildung.</p></li>
    <li><h3>Rahmenbedingungen</h3><p>Die Arbeitszeiten sind flexibel. Dazu kommen ein eingespieltes Team und zwei Fachbereiche unter einem Dach.</p></li>
  </ul>
</div></section>
<section class="abschnitt" aria-labelledby="bewerben-h"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="bewerben-h">So bewerben Sie sich</h2></div>
  <div class="fliesstext"><p>Ein Anruf oder eine kurze E-Mail genügt für den ersten Kontakt, Lebenslauf und Zeugnisse können Sie nachreichen.</p>
  <p>Telefon {TEL}<br>E-Mail {email()}</p><p>Ansprechperson: {angabe("bewerbung_kontakt", "Name der Ansprechperson für Bewerbungen")}</p></div>
</div></section>""", [("karriere/", "Karriere")])

# Kontakt ---------------------------------------------------------------------
seite("kontakt/", "Kontakt und Anfahrt",
      "Kontakt zur Praxis Piller in Memmingen: Telefon 08331 48989, Hauptpraxis Lindentorstraße 22, Therapiehof Stadtweiherstraße 88. Anfahrt und Parken.",
      kopf("Kontakt und Anfahrt", "Am schnellsten erreichen Sie uns telefonisch. Für eine Terminanfrage können Sie auch unser Formular nutzen.",
           "Kontakt", [("kontakt/", "Kontakt und Anfahrt")], "../") + f"""
<section class="abschnitt" aria-labelledby="erreichen-h"><div class="wrap">
  <h2 id="erreichen-h" class="sr-only">So erreichen Sie uns</h2>
  <div class="kontakt-raster">
    <div><h3>Telefon</h3><p class="gross">{TEL}</p></div>
    <div><h3>E-Mail</h3><p>{email()}</p><p class="klein">Bitte senden Sie uns keine Gesundheitsdaten per E-Mail.</p></div>
    <div><h3>Terminanfrage</h3><p><a href="../termin/">Zum Formular</a></p><p class="klein">Unverbindlich, wir rufen zurück. {angabe("antwortzeit", "Antwortzeit, zum Beispiel innerhalb eines Werktags")}</p></div>
    <div><h3>Öffnungszeiten</h3>{zeiten()}</div>
  </div>
  {NOTFALL}
</div></section>
<section class="abschnitt abschnitt-hell" aria-labelledby="anfahrt"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="anfahrt">Hauptpraxis</h2><address>{addr(HP)}<br>{HP["zusatz"]}</address>
  <p><a href="https://www.openstreetmap.org/search?query=Lindentorstra%C3%9Fe%2022%2C%2087700%20Memmingen" rel="noopener">Auf OpenStreetMap ansehen</a> <span class="klein">(externe Website)</span></p></div>
  <ul class="liste-linien">
    <li><h3>Mit Bus und Bahn</h3><p>Vom Busbahnhof Memmingen sind es rund 300 Meter zu Fuß zum Postgebäude gegenüber dem Gerberplatz.</p></li>
    <li><h3>Mit dem Auto</h3><p>Parkplätze finden Sie direkt vor dem Gebäude, rund um den Gerberplatz sowie in den Parkhäusern Neue Schranne, Schwesterstraße und Steinbogenstraße.</p></li>
    <li><h3>Zugang</h3><p>Erdgeschoss, Haupteingang links. {angabe("zugang", "Stufen, Türbreiten, barrierefreies WC und Parkplatz für Menschen mit Behinderung")}</p></li>
  </ul>
</div></section>
<section class="abschnitt" aria-labelledby="hof-anfahrt"><div class="wrap raster-2">
  <div class="abschnitt-kopf"><h2 id="hof-anfahrt">Therapiehof</h2><address>{addr(TH)}</address>
  <p><a href="https://www.openstreetmap.org/search?query=Stadtweiherstra%C3%9Fe%2088%2C%2087700%20Memmingen" rel="noopener">Auf OpenStreetMap ansehen</a> <span class="klein">(externe Website)</span></p></div>
  <div class="fliesstext"><p>Telefon {HOF_TEL}.</p><p>{angabe("parken_therapiehof", "Anfahrt, Parken und Zugang am Therapiehof")}</p></div>
</div></section>""", [("kontakt/", "Kontakt und Anfahrt")])

# Terminanfrage: Formular aus Entwurf 1 (gleiche Felder, gleiche Prüfung in site.js) ----------------
v1_termin = C.cms_v2(B.pages["termin/"][3], "../")
form = v1_termin[v1_termin.index('<div id="fehler"'):]
seite("termin/", "Terminanfrage",
      "Unverbindliche Terminanfrage bei der Praxis Piller in Memmingen, ohne Gesundheitsdaten. Oder rufen Sie an: 08331 48989.",
      kopf("Termin anfragen", f"Am schnellsten geht es telefonisch unter {TEL}. Wenn Sie lieber schreiben, senden Sie uns hier eine kurze Anfrage. Wir rufen Sie zurück und vereinbaren den Termin mit Ihnen.",
           "Terminanfrage", [("termin/", "Termin anfragen")], "../") + f"""
<section class="abschnitt" aria-labelledby="form-h"><div class="wrap raster-2">
  <div class="abschnitt-kopf">
    <h2 id="form-h">Ihre Anfrage</h2>
    <div class="hinweis-box" role="note"><p><strong>Bitte keine Beschwerden oder Diagnosen eintragen.</strong> Darüber sprechen wir persönlich am Telefon oder in der Praxis.</p><p>Die Anfrage ist unverbindlich und noch kein fester Termin. {angabe("antwortzeit", "Antwortzeit, zum Beispiel innerhalb eines Werktags")}</p></div>
    {NOTFALL}
    <p class="demo-hinweis"><strong>Hinweis zum Entwurf:</strong> Dieses Formular sendet nichts. Eine Online-Buchung ist nicht vorgesehen. Bitte rufen Sie uns an oder nutzen Sie das Formular.</p>
  </div>
  <div class="formular">
    <noscript><p class="hinweis-box">Im Entwurf braucht das Formular JavaScript. Bitte rufen Sie an: {D["telefon_anzeige"]}.</p></noscript>
    {form.replace('btn btn-primary btn-big', 'btn btn-gelb')}
  </div>
</div></section>""", [("termin/", "Termin anfragen")])


# Rechtliches und Leichte Sprache aus Entwurf 1 (gleiche Inhalte, in diesem Rahmen) ----------------
BESCHREIBUNG = {
    "leichte-sprache/": "Die Praxis Piller in Memmingen in Leichter Sprache: was Physiotherapie und Ergotherapie sind, wo wir sind und wie Sie einen Termin bekommen.",
    "impressum/": "Impressum der Praxis Piller, Physio- und Ergotherapie in Memmingen: Anbieter, Kontakt, Berufsbezeichnungen und Aufsichtsbehörde.",
    "datenschutz/": "Datenschutzerklärung der Praxis Piller in Memmingen: welche Daten die Website verarbeitet, wofür, wie lange und welche Rechte Sie haben.",
    "barrierefreiheit/": "Erklärung zur Barrierefreiheit der Website der Praxis Piller in Memmingen: Stand der Umsetzung, bekannte Einschränkungen und Kontakt für Rückmeldungen.",
}
def ersetze_ph(body, nadel, ersatz):
    """Ersetzt einen sichtbaren Platzhalter-Span, dessen Text die Nadel enthält."""
    def tausch(m):
        return ersatz if nadel in m.group(0) else m.group(0)
    return re.sub(r'<span class="ph"><span class="ph-k">Platzhalter:</span>.*?</span>', tausch, body, flags=re.S)


def v4_rechtstexte(path, body):
    """Bestätigte Angaben in den Rechtstexten aus Entwurf 1 nachziehen, offene Punkte als Platzhalter lassen."""
    body = ersetze_ph(body, "gültige E-Mail-Adresse", email())
    if path == "impressum/":
        body = body.replace(
            f"<p>Praxis Piller<br>Nikolas und Birgit Piller<br>{addr(HP)}</p>",
            f"<p>{esc(NAME)}<br>Rechtsform: Gesellschaft bürgerlichen Rechts (GbR)<br>{addr(HP)}</p>")
        body = ersetze_ph(body, "offizieller Praxisname, Rechtsform und vertretungsberechtigte Personen",
                          ph("Vertretungsberechtigte Gesellschafterinnen und Gesellschafter der GbR"))
        body = body.replace(
            "<p>Staatlich anerkannte Krankengymnastin, verliehen in Bayern (Deutschland)<br>Staatlich anerkannter Ergotherapeut, verliehen in Bayern (Deutschland)</p>",
            "<p>Birgit Piller, Physiotherapeutin<br>Nikolas Piller, Ergotherapeut</p>")
        body = ersetze_ph(body, "Welche Person trägt welche Berufsbezeichnung? Weitere Berufsbezeichnungen im Team?",
                          ph("Land, in dem die Berufserlaubnis erteilt wurde"))
        body = ersetze_ph(body, "Umsatzsteuer-Identifikationsnummer, falls vorhanden",
                          "Eine Umsatzsteuer-Identifikationsnummer ist nicht vorhanden.")
    elif path == "datenschutz/":
        body = body.replace(
            f"<p>Praxis Piller, Nikolas und Birgit Piller<br>{addr(HP)}<br>Telefon: {TEL}<br>E-Mail: {email()}</p>",
            f"<p>{esc(NAME)}<br>{addr(HP)}<br>Telefon: {TEL}<br>E-Mail: {email()}</p>")
        body = ersetze_ph(body, "Ist eine Person benannt? Wenn ja, Kontakt",
                          "Nikolas Piller")
        body = ersetze_ph(body, "Löschfrist für Anfragen",
                          "Wir löschen die Angaben, sobald der Zweck erledigt ist.")
        body = ersetze_ph(body, "Löschfrist für Bewerbungen",
                          "Wir löschen Bewerbungen, sobald der Zweck erledigt ist.")
        body = body.replace("Stand: 27.11.2026 (Entwurf)", f"Stand: {STAND} (Entwurf)")
    elif path == "leichte-sprache/":
        body = ersetze_ph(
            body,
            "Öffnungszeiten in Leichter Sprache, sobald sie feststehen",
            "Unsere Anmeldung ist Montag bis Donnerstag von 8 Uhr bis 17 Uhr da.<br>Freitag von 8 Uhr bis 12 Uhr.<br>Behandlungstermine gibt es nach Absprache auch früher oder später.")
        body = body.replace(
            "<p>Sie können nicht in die Praxis kommen?<br>Dann kommen wir zu Ihnen.<br>Dafür brauchen Sie ein Rezept.<br>Auf dem Rezept steht dann: Haus-Besuch.</p>",
            "<p>Sie können nicht in die Praxis kommen?<br>Dann kommen wir zu Ihnen.<br>Dafür brauchen Sie ein Rezept.<br>Auf dem Rezept steht dann: Haus-Besuch.<br>Wir kommen im Umkreis von 5 bis 10 Kilometern.<br>Und nur, wenn Sie uns fragen.<br>Im Moment haben wir dafür wenig freie Termine.</p>")
        body = body.replace(
            "<p>Die Praxis ist im Post-Gebäude.<br>Sie ist im Erdgeschoss.<br>Gehen Sie durch den Haupt-Eingang.<br>Dann links.</p>",
            "<p>Die Praxis ist im Post-Gebäude.<br>Sie ist im Erdgeschoss.<br>Alles ist ohne Stufen erreichbar.<br>Die Türen sind mindestens 90 Zentimeter breit.<br>Es gibt ein WC ohne Barrieren.<br>Gehen Sie durch den Haupt-Eingang.<br>Dann links.</p>")
    elif path == "barrierefreiheit/":
        body = body.replace(
            "<li>Viele Angaben sind noch Platzhalter, zum Beispiel die Öffnungszeiten.</li>",
            "<li>Einige Angaben sind noch Platzhalter, zum Beispiel im Impressum.</li>")
        body = ersetze_ph(
            body,
            "Zugang, Türen, WC, Parken",
            "Hauptpraxis: Eingang ohne Stufen, Türen mindestens 90 cm breit, barrierefreies WC, ebenerdig im Erdgeschoss. Therapiehof: Zugang ohne Stufen, barrierefreies WC, Parkplätze direkt am Hof.")
        # 19 Beschäftigte: Kleinstunternehmen-Hinweis nicht als offen stehen lassen
        body = body.replace(
            "Kleinstunternehmen sind ausgenommen. Ob das für die Praxis gilt, ist noch nicht geprüft. Diese Seite ist trotzdem barrierefrei gebaut.",
            "Die Praxis hat 19 Beschäftigte. Ob das Gesetz im Einzelnen für diese Website gilt, ist noch nicht geprüft. Diese Seite ist trotzdem barrierefrei gebaut.")
    return body


def v1(path, h1=None):
    t, desc, h, body = B.pages[path]
    body = C.cms_v2(body, "../").replace('class="cta"', 'class="cta-alt"')
    body = re.sub(r'<aside class="cta-alt".*?</aside>', "", body, flags=re.S)
    # Platzhalter aus Entwurf 1 in die Form von Entwurf 4 bringen
    body = re.sub(r'<span class="ph"><strong class="ph-label">Bitte festlegen:</strong> \[\[PLATZHALTER: (.*?)\]\]</span>',
                  lambda m: ph(m.group(1).rstrip(".")), body, flags=re.S)
    assert "[[" not in body, path
    body = v4_rechtstexte(path, body)
    desc = BESCHREIBUNG.get(path, desc)
    return t, desc, kopf(h1 or h, "", "", [(path, h1 or h)], "../") + f'<section class="abschnitt"><div class="wrap"><div class="fliesstext rechtstext">{body}</div></div></section>'


for pth in ("leichte-sprache/", "impressum/", "datenschutz/"):
    t, desc, c = v1(pth)
    seite(pth, t, desc, c, [(pth, B.pages[pth][2])])

t, desc, c = v1("barrierefreiheit/")
c = c.replace("am 27.11.2026 automatisch", f"am {STAND} automatisch").replace("Stand: 27.11.2026", f"Stand: {STAND}")
seite("barrierefreiheit/", t, desc, c, [("barrierefreiheit/", "Erklärung zur Barrierefreiheit")])

sm = "".join(f'<li><a href="../{p}">{v[0]}</a></li>' for p, v in P.items() if p != "")
seite("sitemap/", "Sitemap", "Alle Seiten der Website der Praxis Piller in Memmingen im Überblick: Behandlung, Termin, Praxis, Kontakt und rechtliche Hinweise.",
      kopf("Sitemap", "", "", [("sitemap/", "Sitemap")], "../") + f'<section class="abschnitt"><div class="wrap"><ul class="sitemap"><li><a href="../">Startseite</a></li>{sm}</ul></div></section>',
      [("sitemap/", "Sitemap")])


# ---------------------------------------------------------------- Ausgabe
def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    a = OUT / "assets"
    (a / "fonts").mkdir(parents=True)
    shutil.copy(HERE / "style.css", a / "style.css")
    shutil.copy(HERE / "logo-farbe.svg", a / "logo-farbe.svg")
    shutil.copy(HERE / "favicon.svg", a / "favicon.svg")
    shutil.copy(HERE / "favicon.ico", a / "favicon.ico")
    shutil.copy(HERE / "favicon-32.png", a / "favicon-32.png")
    shutil.copy(HERE / "apple-touch-icon.png", a / "apple-touch-icon.png")
    shutil.copy(HERE / "og-image.png", a / "og-image.png")
    for f in (HERE / "fonts").iterdir():
        shutil.copy(f, a / "fonts" / f.name)
    js = (ROOT / "assets" / "site.js").read_text(encoding="utf-8")
    assert "(max-width: 47.99rem)" in js
    js = js.replace("(max-width: 47.99rem)", "(max-width: 79.99rem)") + "\n" + (C.HERE / "v2.js").read_text(encoding="utf-8")
    (a / "site.js").write_text(js, encoding="utf-8")
    for path, (title, desc, content, crumbs, extra) in P.items():
        target = OUT / path / "index.html" if path else OUT / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rahmen(path, title, desc, content, crumbs, extra), encoding="utf-8")
    nf = rahmen("404/", "Seite nicht gefunden", "Diese Seite gibt es nicht.",
                kopf("Seite nicht gefunden", f"Diese Seite gibt es leider nicht. Zur Startseite oder rufen Sie uns an: {TEL}.", "", None, "../"))
    (OUT / "404.html").write_text(nf.replace('href="../', 'href="' + BASE).replace('src="../', 'src="' + BASE), encoding="utf-8")
    C.bilder_kopieren(OUT)
    alle = []
    for f in sorted(OUT.rglob("*.html")):
        t = f.read_text(encoding="utf-8")
        alle += [re.sub(r"<[^>]+>", "", m) for m in re.findall(r'<span class="ph-k">Platzhalter:</span> (.*?)</span>(?=[^<]*(?:<|$))', t)]
        alle += re.findall(r"\[\[PLATZHALTER: (.*?)\]\]", t)
    seen = list(dict.fromkeys([re.sub(r"<[^>]+>", "", x) for x in alle]))
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs/platzhalter-v4.md").write_text("# Platzhalter in Entwurf 4\n\n" + "\n".join(f"{i+1}. {p}" for i, p in enumerate(seen)) + "\n", encoding="utf-8")
    print(f"Entwurf 4: {len(P)} Seiten, {len(seen)} Platzhalter")


if __name__ == "__main__":
    main()
