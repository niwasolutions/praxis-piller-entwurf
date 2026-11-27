#!/usr/bin/env python3
"""Erzeugt die statische Beispielwebsite der Praxis Piller nach ../site/."""
import json, os, shutil, html
from pathlib import Path

ROOT = Path(__file__).parent
THEME = os.environ.get("THEME", "v1")
OUT = ROOT.parent / ("site" if THEME == "v1" else "site-" + THEME)
D = json.loads((ROOT / "data/praxis.json").read_text(encoding="utf-8"))
PH_LIST = []

def cms(key, default):
    """Markiert einen Block, den Entwurf 2 aus den Inhaltsdaten (inhalte/*.json) ersetzen darf.
    Entwurf 1 nutzt immer den Standardinhalt (bleibt unverändert)."""
    return f"\x00CMS:{key}\x00{default}\x00/CMS\x00"

def cms_default(text):
    import re
    return re.sub(r"\x00CMS:[a-z]+\x00(.*?)\x00/CMS\x00", lambda m: m.group(1), text, flags=re.S)

def ph(text, inline=True):
    PH_LIST.append(text)
    tag = "span" if inline else "div"
    return (f'<{tag} class="ph"><strong class="ph-label">Bitte festlegen:</strong> '
            f'[[PLATZHALTER: {text}]]</{tag}>')

TEL = f'<a class="tel" href="tel:{D["telefon_link"]}">{D["telefon_anzeige"]}</a>'
H, T = D["standorte"]
def addr(s):
    return f'{s["strasse"]}<br>{s["plz"]} {s["ort"]}'

def email_ph():
    return ph("gültige E-Mail-Adresse. Auf der heutigen Website stehen kontakt@praxis-piller.de (Fußzeile, Kontaktseite) und info@praxis-piller.de (Impressum, Karriere, Datenschutz).")

def zeiten_block():
    v = D["oeffnungszeiten"]["varianten"]
    items = "".join(f"<li><strong>Fassung {k}:</strong> {val}</li>" for k, val in v.items())
    return cms("zeiten", ph("verbindliche Öffnungszeiten. Die heutige Website und Google nennen drei verschiedene Fassungen.", inline=False)
            + f'<details class="varianten"><summary>Die drei bisherigen Fassungen anzeigen</summary><ul>{items}</ul></details>'
            + f'<p>{D["oeffnungszeiten"]["gemeinsam"]}</p>')

NAV = [
    ("physiotherapie/", "Physiotherapie"),
    ("ergotherapie/", "Ergotherapie"),
    ("therapiehof/", "Therapiehof"),
    ("ihr-besuch/", "Ihr Besuch"),
    ("anfahrt/", "Anfahrt"),
    ("kontakt/", "Kontakt"),
    ("leichte-sprache/", "Leichte Sprache"),
]
FOOT = [
    ("", "Startseite"), ("physiotherapie/", "Physiotherapie"), ("ergotherapie/", "Ergotherapie"),
    ("handtherapie/", "Handtherapie"), ("therapiehof/", "Therapiehof"), ("hausbesuch/", "Hausbesuch"),
    ("kurse/", "Kurse und Massage"), ("praxis-team/", "Praxis und Team"), ("karriere/", "Karriere"),
]
FOOT2 = [
    ("termin/", "Termin anfragen"), ("kontakt/", "Kontakt"), ("anfahrt/", "Anfahrt"),
    ("leichte-sprache/", "Leichte Sprache"), ("barrierefreiheit/", "Barrierefreiheit"),
    ("impressum/", "Impressum"), ("datenschutz/", "Datenschutz"), ("sitemap/", "Sitemap"),
]

def schema(path, title, crumbs):
    base = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Physiotherapy", "@id": "#hauptpraxis", "name": D["kurzname"],
             "telephone": D["telefon_schema"],
             "address": {"@type": "PostalAddress", "streetAddress": H["strasse"], "postalCode": H["plz"],
                          "addressLocality": H["ort"], "addressCountry": "DE"}},
            {"@type": "MedicalBusiness", "@id": "#therapiehof", "name": "Therapiehof Praxis Piller Ergotherapie",
             "parentOrganization": {"@id": "#hauptpraxis"},
             "address": {"@type": "PostalAddress", "streetAddress": T["strasse"], "postalCode": T["plz"],
                          "addressLocality": T["ort"], "addressCountry": "DE"}},
        ]}
    if crumbs:
        base["@graph"].append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (u, n) in enumerate(crumbs)]})
    return json.dumps(base, ensure_ascii=False, indent=1)

def page(path, title, desc, h1, body, crumb=None):
    if THEME == "v2":
        import theme_v2
        return theme_v2.page(path, title, desc, h1, body, crumb, globals())
    if THEME == "v3":
        import theme_v3
        return theme_v3.page(path, title, desc, h1, body, crumb, globals())
    body = cms_default(body)
    depth = path.count("/")
    pre = "../" * depth if depth else "./"
    def L(p):
        return pre + p if p else (pre if pre != "./" else "./")
    nav = "".join(
        f'<li><a href="{L(p)}"{" aria-current=\"page\"" if p == path else ""}>{n}</a></li>' for p, n in NAV)
    foot1 = "".join(f'<li><a href="{L(p)}">{n}</a></li>' for p, n in FOOT)
    foot2 = "".join(f'<li><a href="{L(p)}">{n}</a></li>' for p, n in FOOT2)
    bc = ""
    crumbs = []
    if path:
        crumbs = [("./", "Startseite")]
        trail = f'<li><a href="{L("")}">Startseite</a></li>'
        if crumb:
            trail += f'<li><a href="{L(crumb[0])}">{crumb[1]}</a></li>'
        trail += f'<li><span aria-current="page">{h1}</span></li>'
        bc = f'<nav class="breadcrumb" aria-label="Brotkrumen"><ol>{trail}</ol></nav>'
        crumbs = [("Startseite", "Startseite"), (h1, h1)]
        crumbs = [(L(""), "Startseite"), (path, h1)]
    ld = schema(path, title, crumbs if path else None)
    return f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; form-action 'none'; base-uri 'self'; object-src 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{title} (Entwurf) | Praxis Piller</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="stylesheet" href="{pre}assets/style.css">
<link rel="icon" href="{pre}assets/favicon.svg" type="image/svg+xml">
<script src="{pre}assets/site.js" defer></script>
<script type="application/ld+json">
{ld}
</script>
</head>
<body>
<a class="skip" href="#inhalt">Zum Inhalt springen</a>
<header class="site-header">
  <p class="draft"><strong>Beispielentwurf von NiWa Solutions.</strong> Dies ist nicht die offizielle Website der Praxis Piller. Die offizielle Website ist www.praxis-piller.de.</p>
  <div class="bar wrap">
    <a class="brand" href="{L("")}"><span class="brand-name">Praxis Piller</span><span class="brand-sub">Physiotherapie und Ergotherapie in Memmingen</span></a>
    <div class="head-actions">
      <a class="btn btn-ghost" href="tel:{D["telefon_link"]}"><span class="sr-only">Anrufen: </span>{D["telefon_anzeige"]}</a>
      <a class="btn btn-primary" href="{L("termin/")}">Termin anfragen</a>
    </div>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="hauptmenue" hidden>Menü</button>
  </div>
  <nav class="main-nav wrap" id="hauptmenue" aria-label="Hauptmenü"><ul>{nav}</ul></nav>
</header>
<main id="inhalt" tabindex="-1">
<div class="wrap">
{bc}
<h1>{h1}</h1>
{body}
</div>
</main>
<footer class="site-footer">
  <div class="wrap foot-grid">
    <section aria-labelledby="f-kontakt">
      <h2 id="f-kontakt">Praxis Piller</h2>
      <p><strong>Hauptpraxis</strong><br>{addr(H)}<br>{H["zusatz"]}</p>
      <p><strong>Therapiehof (Ergotherapie)</strong><br>{addr(T)}</p>
      <p>Telefon: {TEL}</p>
    </section>
    <nav aria-label="Leistungen und Praxis"><h2>Leistungen und Praxis</h2><ul>{foot1}</ul></nav>
    <nav aria-label="Service und Rechtliches"><h2>Service und Rechtliches</h2><ul>{foot2}</ul></nav>
  </div>
  <p class="wrap draft-foot">Beispielentwurf von NiWa Solutions, Stand 27.11.2026. Kein Versand von Formulardaten, keine Cookies, kein Tracking. Offizielle Website: www.praxis-piller.de.</p>
</footer>
</body>
</html>
"""

CTA = f"""<aside class="cta" aria-labelledby="cta-h">
<h2 id="cta-h">Termin anfragen oder anrufen</h2>
<p>Rufen Sie uns an: {TEL}. Oder senden Sie eine kurze <a href="TERMIN">Terminanfrage</a>.</p>
<p class="small">Therapie ersetzt keine ärztliche Abklärung. Für die meisten Behandlungen brauchen Sie eine ärztliche Verordnung.</p>
</aside>"""
def cta(path):
    pre = "../" * path.count("/")
    return CTA.replace("TERMIN", pre + "termin/")

NOTFALL = '<p class="notfall"><strong>Bei Notfällen:</strong> Notruf <a href="tel:112">112</a>. Ärztlicher Bereitschaftsdienst: <a href="tel:116117">116117</a>.</p>'

def foto(text):
    return f'<div class="foto" role="note"><span>Foto folgt: {text}</span></div>'

pages = {}

# Startseite
pages[""] = ("Physiotherapie und Ergotherapie in Memmingen",
 "Praxis Piller in Memmingen: Physiotherapie, Ergotherapie, Handtherapie, Hausbesuche und Kurse. Lindentorstraße 22, Telefon 08331 48989.",
 "Physiotherapie und Ergotherapie in Memmingen",
 f"""<p class="lead">Wir begleiten Kinder, Erwachsene und ältere Menschen. Gemeinsam arbeiten wir an Beweglichkeit, Selbstständigkeit und Alltag. Dabei stimmen wir uns mit Ärztinnen, Ärzten und Angehörigen ab.</p>
<div class="hero-actions">
<a class="btn btn-primary btn-big" href="termin/">Termin anfragen</a>
<a class="btn btn-ghost btn-big" href="tel:{D["telefon_link"]}">Anrufen: {D["telefon_anzeige"]}</a>
</div>
<p>Die Praxis gibt es seit 30 Jahren. {ph("Gründungsjahr bestätigen, die heutige Website nennt nur „seit 30 Jahren“.")}</p>

<h2 id="leistungen">Unsere Leistungen</h2>
<ul class="cards">
<li><h3><a href="physiotherapie/">Physiotherapie</a></h3><p>Krankengymnastik, Manuelle Therapie, Training am Gerät und mehr.</p></li>
<li><h3><a href="ergotherapie/">Ergotherapie</a></h3><p>Für Kinder, Erwachsene und Senioren. Ziel ist mehr Selbstständigkeit im Alltag.</p></li>
<li><h3><a href="handtherapie/">Handtherapie</a></h3><p>Nach Operationen und Verletzungen an der Hand.</p></li>
<li><h3><a href="therapiehof/">Therapiehof</a></h3><p>Unsere Zweigstelle für Ergotherapie mit Tieren, Stadtweiherstraße 88.</p></li>
<li><h3><a href="hausbesuch/">Hausbesuch</a></h3><p>Wenn Sie nicht in die Praxis kommen können und Ihr Rezept es vorsieht.</p></li>
<li><h3><a href="kurse/">Kurse und Massage</a></h3><p>Rückenschule, Yoga und weitere Kurse. Entspannungsmassagen, auch als Gutschein.</p></li>
</ul>
{cms("meldungen", "")}
<h2>Zwei Standorte in Memmingen</h2>
<div class="two">
<section aria-labelledby="s1"><h3 id="s1">Hauptpraxis</h3><p>{addr(H)}<br>{H["zusatz"]}</p><p><a href="anfahrt/">Anfahrt und Parken</a></p></section>
<section aria-labelledby="s2"><h3 id="s2">Therapiehof (Ergotherapie)</h3><p>{addr(T)}<br>{T["zusatz"]}</p><p><a href="therapiehof/">Mehr zum Therapiehof</a></p></section>
</div>

<h2>Öffnungszeiten</h2>
{zeiten_block()}

<h2>So läuft Ihr Besuch ab</h2>
<ol class="steps">
<li>Sie bekommen von Ihrer Ärztin oder Ihrem Arzt eine Verordnung (Rezept).</li>
<li>Sie rufen uns an oder senden eine <a href="termin/">Terminanfrage</a>.</li>
<li>Wir vereinbaren mit Ihnen die Termine.</li>
<li>Zum ersten Termin bringen Sie Ihre Verordnung mit. Mehr dazu unter <a href="ihr-besuch/">Ihr Besuch</a>.</li>
</ol>

<h2>Wir suchen Verstärkung</h2>
<p>Wir suchen Ergotherapeuten, Physiotherapeuten und Lymphtherapeuten (m/w/d). <a href="karriere/">Zu den offenen Stellen</a></p>
{foto("Empfang und Team")}
""")

pages["physiotherapie/"] = ("Physiotherapie in Memmingen",
 "Physiotherapie und Krankengymnastik in der Praxis Piller, Memmingen: Therapiebereiche und Therapieformen im Überblick.",
 "Physiotherapie und Krankengymnastik",
 f"""<p class="lead">Physiotherapie hilft bei Problemen mit Bewegung, Haltung und Körperfunktion. Wir üben gezielt Beweglichkeit, Kraft, Koordination und Gleichgewicht. Wir behandeln Menschen jeden Alters, auf ärztliche Verordnung oder als Selbstzahler.</p>
<h2>Für wen?</h2>
<ul>
<li><strong>Erwachsene und Jugendliche:</strong> zum Beispiel nach Operationen oder Verletzungen an Knie, Hüfte oder Schulter, bei Verspannungen oder Haltungsproblemen.</li>
<li><strong>Menschen mit neurologischen Erkrankungen:</strong> zum Beispiel nach Schlaganfall, bei Parkinson oder Multipler Sklerose. Wir üben Gleichgewicht, Koordination und Gehen.</li>
<li><strong>Ältere Menschen:</strong> Wir üben, sicher zu gehen und selbstständig zu bleiben. Ein Ziel ist, Stürzen vorzubeugen.</li>
</ul>
<h2>Therapiebereiche</h2>
<ul class="cols">
<li>Chirurgie und Traumatologie (Unfallfolgen)</li><li>Innere Medizin</li><li>Neurologie</li><li>Orthopädie</li><li>Onkologie</li><li>Pädiatrie (Kinder)</li><li>Sportphysiotherapie und Therapie am Gerät</li>
</ul>
<h2>Therapieformen</h2>
<dl class="defs">
<dt>Krankengymnastik (KG)</dt><dd>Übungen für Beweglichkeit, Kraft und Haltung.</dd>
<dt>KG nach Bobath</dt><dd>Ein Konzept für Menschen mit Erkrankungen des Nervensystems.</dd>
<dt>KG am Gerät</dt><dd>Gezieltes Training an Trainingsgeräten unter Anleitung.</dd>
<dt>KG nach Brügger</dt><dd>Ein Konzept mit Schwerpunkt auf Haltung im Alltag.</dd>
<dt>Manuelle Therapie</dt><dd>Untersuchung und Behandlung von Gelenken mit den Händen.</dd>
<dt>PNF</dt><dd>Propriozeptive Neuromuskuläre Fazilitation: Bewegungsmuster werden mit Anleitung geübt.</dd>
<dt>Triggerpunktbehandlung</dt><dd>Behandlung verhärteter Stellen im Muskel.</dd>
<dt>Kinesiologisches Tapen</dt><dd>Elastische Klebebänder auf der Haut.</dd>
<dt>Schlingentisch und Traktion</dt><dd>Übungen, bei denen Körperteile in Schlingen hängen, und sanfter Zug an Gelenken.</dd>
<dt>Skoliosebehandlung nach Schroth</dt><dd>Übungen bei einer seitlichen Verbiegung der Wirbelsäule. {ph("Schreibweise bestätigen: heute „Lennart-Schroth“, fachlich üblich „Lehnert-Schroth“.")}</dd>
<dt>Beckenbodengymnastik</dt><dd>Übungen für die Muskeln des Beckenbodens. {ph("Konzept bestätigen: heute „Tanzbergkonzept“, vermutlich Tanzberger-Konzept.")}</dd>
<dt>Atemgymnastik</dt><dd>Übungen für eine bewusste und ruhige Atmung.</dd>
<dt>Galileo Vibrationstraining</dt><dd>Training auf einer Platte, die vibriert.</dd>
<dt>Schröpfen</dt><dd>Eine Massageform mit kleinen Saugglocken auf der Haut.</dd>
<dt>Rückenschule und Muskelaufbau</dt><dd>Übungen und Wissen für einen kräftigen Rücken.</dd>
<dt>Osteoporosegymnastik, Fitnessgymnastik, Yoga</dt><dd>Gymnastik in der Gruppe. Mehr unter <a href="../kurse/">Kurse</a>.</dd>
</dl>
<p>{ph("Bieten Sie auch Massage, Lymphdrainage und Sportmassage an? Diese stehen bisher nur in der Seitenbeschreibung der heutigen Website.")}</p>
{foto("Behandlungsraum mit Schlingentisch")}
{cta("physiotherapie/")}""")

pages["ergotherapie/"] = ("Ergotherapie in Memmingen",
 "Ergotherapie in der Praxis Piller, Memmingen: für Kinder, Erwachsene und Senioren. Vier Behandlungsformen, auch als Hausbesuch.",
 "Ergotherapie",
 f"""<p class="lead">Ergotherapie hilft Menschen, im Alltag selbstständig zu handeln. Das kann die Schule sein, der Beruf oder das Leben zu Hause. Wir üben ganz praktisch, was im Alltag wichtig ist.</p>
<h2>Für wen?</h2>
<ul>
<li><strong>Kinder:</strong> Fein- und Grobmotorik, Konzentration, Ausdauer, Gleichgewicht und Wahrnehmung. Auch bei Entwicklungsverzögerungen oder ADHS. Wir üben zum Beispiel Anziehen, Stifthaltung und Spielen.</li>
<li><strong>Erwachsene mit neurologischen Erkrankungen:</strong> zum Beispiel nach Schlaganfall, bei Parkinson, Multipler Sklerose oder Demenz. Wir üben Bewegung, Gedächtnis und Tagesstruktur.</li>
<li><strong>Nach Unfällen oder Operationen:</strong> Alltagsbewegungen neu lernen, Gelenkschutz, Beratung zu Hilfsmitteln.</li>
<li><strong>Ältere Menschen:</strong> Selbstständigkeit erhalten und sicher bewegen.</li>
</ul>
<h2>Vier Behandlungsformen</h2>
<dl class="defs">
<dt>Sensomotorisch-perzeptive Behandlung</dt><dd>Grob- und Feinmotorik, Schreibbewegungen, Gleichgewicht und Koordination.</dd>
<dt>Motorisch-funktionelle Behandlung</dt><dd>Nach Verletzungen an Arm und Hand, Umgang mit Hilfsmitteln, <a href="../handtherapie/">Handtherapie</a> und Narbenbehandlung.</dd>
<dt>Psychisch-funktionelle Behandlung</dt><dd>Den Tag strukturieren, Handlungen planen, Probleme lösen, Selbstvertrauen stärken.</dd>
<dt>Hirnleistungstraining</dt><dd>Konzentration, Gedächtnis und Aufmerksamkeit üben.</dd>
</dl>
<h2>Ergotherapie zu Hause</h2>
<p>Ihre Ärztin oder Ihr Arzt kann Ergotherapie auch als Hausbesuch verordnen. Mehr unter <a href="../hausbesuch/">Hausbesuch</a>.</p>
<h2>Ergotherapie auf dem Therapiehof</h2>
<p>In unserer Zweigstelle arbeitet Sabine Horn mit Tieren. Mehr unter <a href="../therapiehof/">Therapiehof</a>.</p>
{foto("Ergotherapieraum")}
{cta("ergotherapie/")}""")

pages["handtherapie/"] = ("Handtherapie in Memmingen",
 "Handtherapie in der Praxis Piller, Memmingen: nach Operationen und Verletzungen an der Hand. Anlässe und Methoden.",
 "Handtherapie",
 f"""<p class="lead">Unsere Hände brauchen wir für fast alles im Alltag. Nach einer Operation oder Verletzung üben wir mit Ihnen Schritt für Schritt.</p>
<p>{ph("Wer bei Ihnen Handtherapie macht und mit welcher Qualifikation.")}</p>
<h2>Wann kommt Handtherapie in Frage?</h2>
<ul class="cols">
<li>nach Operationen an der Hand</li><li>Verletzungen von Sehnen und Weichteilen</li><li>Morbus Sudeck (CRPS)</li><li>Arthrose</li><li>chronische Polyarthritis</li><li>nach Amputationen</li><li>Verletzungen von Nerven</li><li>Probleme mit Narben</li>
</ul>
<h2>Was wir machen</h2>
<ul class="cols">
<li>Gelenke vorsichtig bewegen (Gelenkmobilisation)</li><li>Manuelle Behandlung</li><li>Wärme und Kälte: heiße Rolle, Paraffinbad, Kryotherapie</li><li>Muskeln kräftigen und stabilisieren</li><li>Narbenbehandlung</li><li>Training des Tastsinns</li><li>Tape</li><li>Schienen</li><li>Gelenkschutz im Alltag</li><li>Stumpfabhärtung und Prothesentraining</li>
</ul>
{cta("handtherapie/")}""")

pages["therapiehof/"] = ("Therapiehof Ergotherapie Memmingen",
 "Therapiehof der Praxis Piller, Stadtweiherstraße 88 in Memmingen: Ergotherapie auf Rezept und privat, Leitung Sabine Horn.",
 "Therapiehof: Ergotherapie mit Tieren",
 f"""<p class="lead">Seit 1. Januar 2026 hat die Praxis Piller eine Zweigstelle für Ergotherapie: den Therapiehof in der Stadtweiherstraße 88 in Memmingen. Hier gibt es Ergotherapie auf Rezept und privat.</p>
<h2>Leitung: Sabine Horn</h2>
{foto("Sabine Horn (nur mit ihrer Zustimmung)")}
<p>Sabine Horn ist Diplom-Ergotherapeutin und hat eine Weiterbildung zur tiergestützten Therapeutin. Sie hat den Therapiehof aufgebaut. Seit 1. Januar 2026 gehört er zur Praxis Piller. Dadurch ist Ergotherapie dort jetzt auch auf Kassenrezept möglich.</p>
<p>Sie arbeitet mit Pferden, Hunden und Nutztieren. Die Tiere begleiten die Therapie. Ziel ist, dass sich Kinder und Erwachsene wohlfühlen und gern mitmachen.</p>
<h2>Gut zu wissen</h2>
<ul>
<li>Telefon und Zeiten am Therapiehof: {ph("eigene Telefonnummer und Zeiten oder Hinweis, dass alles über die Hauptpraxis läuft.")}</li>
<li>Hinweise zu Tierhaaren, Allergien, Kleidung und Hygiene: {ph("Hinweise für Allergiker und passende Kleidung.")}</li>
<li>Zugang und Parken: {ph("Anfahrt, Parken und Barrierefreiheit am Therapiehof.")}</li>
</ul>
<p>Mehr über den Hof: <a href="https://natierlich-fit.de/" rel="noopener">natierlich-fit.de</a> (externe Website). {ph("Verlinkung mit Frau Horn abstimmen.")}</p>
{cta("therapiehof/")}""")

pages["hausbesuch/"] = ("Hausbesuch Physiotherapie und Ergotherapie Memmingen",
 "Hausbesuche der Praxis Piller in Memmingen: Physiotherapie und Ergotherapie zu Hause, passend zur ärztlichen Verordnung.",
 "Hausbesuch",
 f"""<p class="lead">Sie können aus gesundheitlichen Gründen nicht in die Praxis kommen? Dann kommen wir zu Ihnen nach Hause. Voraussetzung ist eine passende ärztliche Verordnung.</p>
<h2>So geht es</h2>
<ol class="steps">
<li>Ihre Ärztin oder Ihr Arzt verordnet die Behandlung als Hausbesuch.</li>
<li>Sie oder Ihre Angehörigen rufen uns an: {TEL}. Oder Sie senden eine <a href="../termin/">Terminanfrage</a>.</li>
<li>Wir vereinbaren die Termine mit Ihnen.</li>
</ol>
<p>Einzugsgebiet: {ph("In welchem Umkreis machen Sie Hausbesuche?")}</p>
{cta("hausbesuch/")}""")

pages["kurse/"] = ("Kurse und Massage in Memmingen",
 "Kurse der Praxis Piller in Memmingen: Yoga, Rückenschule, Beckenboden, Osteoporose, Fitness. Entspannungsmassage auch als Gutschein.",
 "Kurse und Entspannungsmassage",
 f"""<h2>Unsere Kurse</h2>
{cms("kurse", f"""<ul class="cards">
<li><h3>Yoga</h3><p>Neu bei uns.</p></li>
<li><h3>Rückenschule</h3><p>Übungen und Wissen für einen kräftigen Rücken.</p></li>
<li><h3>Beckenbodengymnastik</h3><p>Übungen für die Muskeln des Beckenbodens.</p></li>
<li><h3>Osteoporosegymnastik</h3><p>Gymnastik bei Osteoporose.</p></li>
<li><h3>Fitnessgymnastik</h3><p>Gymnastik für Kraft und Beweglichkeit.</p></li>
<li><h3>Gerätetherapie</h3><p>Training an Geräten für Kinder, Jugendliche und Erwachsene.</p></li>
<li><h3>Marburger Konzentrationstraining</h3><p>Ein Training für Konzentration und Arbeitsverhalten.</p></li>
</ul>
<p>Termine, Preise und Gruppengröße: {ph("Kurstermine, Preise, Gruppengröße und ob Krankenkassen etwas bezuschussen.")}</p>""")}
<p>Anmeldung und Fragen: {TEL}</p>
<h2>Entspannungsmassage und Gutscheine</h2>
<p>Sie möchten sich etwas Gutes tun? Wir bieten Entspannungsmassagen ohne Rezept an. Sie können eine Massage auch als Gutschein verschenken.</p>
<p>Dauer, Preis und Kauf eines Gutscheins: {ph("Massagearten, Dauer, Preise und wie man einen Gutschein bekommt.")}</p>
{cta("kurse/")}""")

pages["ihr-besuch/"] = ("Ihr Besuch in der Praxis Piller",
 "Was Sie zum Termin in der Praxis Piller in Memmingen mitbringen, wie Absagen funktionieren und wie der erste Termin abläuft.",
 "Ihr Besuch bei uns",
 f"""<p class="lead">Hier finden Sie das Wichtigste vor Ihrem ersten Termin.</p>
<h2>Was bringe ich mit?</h2>
<ul><li>Ihre ärztliche Verordnung (Rezept)</li><li>{ph("weitere Dinge, zum Beispiel Versichertenkarte, Handtuch, bequeme Kleidung, Befunde.")}</li></ul>
<h2>Muss ich etwas zuzahlen?</h2>
<p>Das hängt von Ihrer Versicherung ab. {ph("Zuzahlung, Befreiung und Privatrezept kurz erklären.")}</p>
<h2>Was passiert beim ersten Termin?</h2>
<p>{ph("Ablauf des ersten Termins: Gespräch, Befund, erste Behandlung, Dauer.")}</p>
<h2>Ich kann einen Termin nicht wahrnehmen</h2>
<p>Bitte sagen Sie so früh wie möglich telefonisch ab: {TEL}. {ph("Absagefrist und ob eine Ausfallgebühr gilt.")}</p>
<h2>Folgerezept</h2>
<p>{ph("Wie läuft es mit einem Folgerezept, und wer kümmert sich darum?")}</p>
<h2>Zugang zur Praxis</h2>
<p>Die Hauptpraxis liegt im Erdgeschoss des Postgebäudes. {ph("Stufen, Türbreiten, barrierefreies WC und Parkplatz für Menschen mit Behinderung.")}</p>
{cta("ihr-besuch/")}""")

pages["praxis-team/"] = ("Praxis und Team",
 "Die Praxis Piller in Memmingen: zehn Behandlungsräume und ein Team aus Physiotherapie, Ergotherapie, Massage und Service.",
 "Praxis und Team",
 f"""<h2>Die Praxis</h2>
<p>Unsere Hauptpraxis hat zehn Behandlungsräume. Dazu gehören Räume für Physiotherapie und Ergotherapie und ein Trainingsraum mit Geräten.</p>
<div class="two">{foto("Empfang")}{foto("Trainingsraum")}</div>
<h2>Das Team</h2>
<p>Bei uns arbeiten Physiotherapeutinnen und Physiotherapeuten, Ergotherapeutinnen und Ergotherapeuten, Masseurinnen und Masseure und unser Team am Empfang. Wir bilden uns regelmäßig weiter.</p>
<p>Die Praxis führen Nikolas und Birgit Piller. {ph("Inhaberschaft und Rollen bestätigen.")} Den Therapiehof leitet Sabine Horn.</p>
{cms("team", f"""<p>{ph("Teammitglieder mit Namen, Foto und Schwerpunkt, nur mit Einwilligung.")}</p>""")}
{foto("Teamfoto (nur mit Einwilligung aller Personen)")}
{cta("praxis-team/")}""")

pages["anfahrt/"] = ("Anfahrt Praxis Piller Memmingen",
 "Anfahrt zur Praxis Piller, Lindentorstraße 22 in Memmingen, und zum Therapiehof, Stadtweiherstraße 88. Bus, Auto, Parken.",
 "Anfahrt und Standorte",
 f"""<h2>Hauptpraxis</h2>
<address>Praxis Piller<br>{addr(H)}<br>{H["zusatz"]}</address>
<p>Die Praxis liegt zentral in der Memminger Innenstadt.</p>
<h3>Mit Bus oder Bahn</h3>
<p>Fahren Sie bis zum Bus-Bahnhof Memmingen. Von dort gehen Sie etwa 300 Meter zu Fuß zum Postgebäude gegenüber dem Gerberplatz.</p>
<h3>Mit dem Auto</h3>
<p>Fahren Sie Richtung Gerberplatz. Parkplätze gibt es:</p>
<ul><li>direkt vor dem Gebäude</li><li>rund um den Gerberplatz</li><li>im Parkhaus Neue Schranne</li><li>im Parkhaus Schwesterstraße</li><li>im Parkhaus Steinbogenstraße</li></ul>
<p><a href="https://www.openstreetmap.org/search?query=Lindentorstra%C3%9Fe%2022%2C%2087700%20Memmingen" rel="noopener">Hauptpraxis auf OpenStreetMap ansehen</a> (externe Website. Beim Öffnen werden Daten an OpenStreetMap übertragen.)</p>
<h2>Therapiehof (Ergotherapie)</h2>
<address>Therapiehof Praxis Piller<br>{addr(T)}</address>
<p>{ph("Anfahrt und Parken am Therapiehof.")}</p>
<p><a href="https://www.openstreetmap.org/search?query=Stadtweiherstra%C3%9Fe%2088%2C%2087700%20Memmingen" rel="noopener">Therapiehof auf OpenStreetMap ansehen</a> (externe Website)</p>
{cta("anfahrt/")}""")

pages["termin/"] = ("Terminanfrage",
 "Unverbindliche Terminanfrage bei der Praxis Piller in Memmingen. Ohne Gesundheitsdaten. Oder rufen Sie an: 08331 48989.",
 "Termin anfragen",
 f"""<p class="lead">Sie möchten einen Termin? Am schnellsten geht es am Telefon: {TEL}. Oder Sie senden uns hier eine kurze Anfrage. Wir melden uns bei Ihnen. {ph("Wie schnell antwortet die Praxis?")}</p>
<div class="hinweis" role="note">
<p><strong>Bitte schreiben Sie keine Beschwerden oder Gesundheitsdaten.</strong> Das besprechen wir persönlich.</p>
<p>Das ist eine Anfrage, noch kein fester Termin.</p>
</div>
{NOTFALL}
<p class="demo-note"><strong>Hinweis zum Entwurf:</strong> Dieses Formular sendet nichts. Es zeigt nur, wie die Anfrage später aussehen kann. Eine Anbindung an die Praxissoftware ist später möglich. {ph("Welche Praxissoftware nutzen Sie, und kann sie Online-Termine?")}</p>
<noscript><p class="hinweis">Im Entwurf braucht das Formular JavaScript. Bitte rufen Sie an: {D["telefon_anzeige"]}.</p></noscript>
<div id="fehler" class="fehler" role="alert" tabindex="-1" hidden></div>
<form id="terminform" class="form" novalidate>
<p class="small">Pflichtfelder sind mit „Pflicht“ markiert.</p>
<div class="field">
<label for="name">Ihr Name <span class="req">(Pflicht)</span></label>
<input id="name" name="name" type="text" autocomplete="name" required aria-describedby="name-err">
<p class="err" id="name-err" hidden></p>
</div>
<fieldset>
<legend>Wie erreichen wir Sie? <span class="req">(mindestens eines: Pflicht)</span></legend>
<div class="field"><label for="tel">Telefon</label><input id="tel" name="tel" type="tel" autocomplete="tel" aria-describedby="kontakt-err"></div>
<div class="field"><label for="email">E-Mail</label><input id="email" name="email" type="email" autocomplete="email" aria-describedby="kontakt-err email-err"><p class="err" id="email-err" hidden></p></div>
<p class="err" id="kontakt-err" hidden></p>
</fieldset>
<fieldset>
<legend>Welcher Standort? <span class="req">(Pflicht)</span></legend>
<div class="choice"><input type="radio" id="st1" name="standort" value="haupt"><label for="st1">Hauptpraxis, Lindentorstraße 22</label></div>
<div class="choice"><input type="radio" id="st2" name="standort" value="hof"><label for="st2">Therapiehof, Stadtweiherstraße 88</label></div>
<div class="choice"><input type="radio" id="st3" name="standort" value="egal" aria-describedby="standort-err"><label for="st3">Egal</label></div>
<p class="err" id="standort-err" hidden></p>
</fieldset>
<fieldset>
<legend>An welchen Tagen passt es Ihnen?</legend>
<div class="choices-row">
<div class="choice"><input type="checkbox" id="d1" name="tag" value="Mo"><label for="d1">Montag</label></div>
<div class="choice"><input type="checkbox" id="d2" name="tag" value="Di"><label for="d2">Dienstag</label></div>
<div class="choice"><input type="checkbox" id="d3" name="tag" value="Mi"><label for="d3">Mittwoch</label></div>
<div class="choice"><input type="checkbox" id="d4" name="tag" value="Do"><label for="d4">Donnerstag</label></div>
<div class="choice"><input type="checkbox" id="d5" name="tag" value="Fr"><label for="d5">Freitag</label></div>
</div>
</fieldset>
<fieldset>
<legend>Welche Tageszeit passt?</legend>
<div class="choice"><input type="radio" id="z1" name="zeit" value="vormittag"><label for="z1">Vormittag</label></div>
<div class="choice"><input type="radio" id="z2" name="zeit" value="nachmittag"><label for="z2">Nachmittag</label></div>
<div class="choice"><input type="radio" id="z3" name="zeit" value="egal"><label for="z3">Egal</label></div>
</fieldset>
<div class="hp" aria-hidden="true"><label for="website">Bitte leer lassen</label><input id="website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
<div class="choice"><input type="checkbox" id="ds" name="datenschutz" aria-describedby="ds-err"><label for="ds">Ich habe die <a href="../datenschutz/">Datenschutzhinweise</a> gelesen. Meine Angaben dürfen für die Antwort auf meine Anfrage genutzt werden. <span class="req">(Pflicht)</span></label></div>
<p class="err" id="ds-err" hidden></p>
<button class="btn btn-primary btn-big" type="submit">Anfrage absenden (Demo)</button>
</form>
<div id="status" class="status" role="status" tabindex="-1"></div>
""")

pages["karriere/"] = ("Karriere bei der Praxis Piller",
 "Jobs in Memmingen: Die Praxis Piller sucht Ergotherapeuten, Physiotherapeuten und Lymphtherapeuten (m/w/d) in Voll- oder Teilzeit.",
 "Arbeiten bei der Praxis Piller",
 f"""<p class="lead">Sie arbeiten gern mit Menschen und sind herzlich im Umgang mit Patientinnen und Patienten? Dann passen Sie zu uns.</p>
<h2>Wir suchen ab sofort</h2>
{cms("stellen", """<ul class="cards">
<li><h3>Ergotherapeut (m/w/d)</h3><p>Vollzeit oder Teilzeit</p></li>
<li><h3>Physiotherapeut (m/w/d)</h3><p>Vollzeit oder Teilzeit</p></li>
<li><h3>Lymphtherapeut (m/w/d)</h3><p>Vollzeit oder Teilzeit</p></li>
</ul>""")}
<h2>Was wir bieten</h2>
<ul><li>eine modern ausgestattete Praxis</li><li>regelmäßige Fort- und Weiterbildungen</li><li>ein großes Team</li><li>Berufseinsteiger sind willkommen</li></ul>
<p>{ph("Gehalt oder Gehaltsrahmen, Arbeitszeiten, weitere Vorteile.")}</p>
<h2>So bewerben Sie sich</h2>
<p>Rufen Sie uns an: {TEL}. Oder schreiben Sie uns eine E-Mail: {email_ph()}</p>
<p>Eine kurze Nachricht reicht für den ersten Kontakt. {ph("Ansprechperson für Bewerbungen.")}</p>
""")

pages["kontakt/"] = ("Kontakt Praxis Piller Memmingen",
 "Kontakt zur Praxis Piller in Memmingen: Telefon 08331 48989, Lindentorstraße 22 und Therapiehof Stadtweiherstraße 88.",
 "Kontakt",
 f"""<div class="two">
<section aria-labelledby="k1"><h2 id="k1">Telefon</h2><p class="big">{TEL}</p></section>
<section aria-labelledby="k2"><h2 id="k2">E-Mail</h2><p>{email_ph()}</p><p class="small">Bitte senden Sie keine Gesundheitsdaten per E-Mail.</p></section>
</div>
<h2>Termin anfragen</h2>
<p>Nutzen Sie unsere <a href="../termin/">Terminanfrage</a> oder rufen Sie an.</p>
<h2>Adressen</h2>
<div class="two">
<address><strong>Hauptpraxis</strong><br>{addr(H)}<br>{H["zusatz"]}</address>
<address><strong>Therapiehof (Ergotherapie)</strong><br>{addr(T)}</address>
</div>
<p><a href="../anfahrt/">Anfahrt und Parken</a></p>
<h2>Öffnungszeiten</h2>
{zeiten_block()}
{NOTFALL}
""")

pages["leichte-sprache/"] = ("Leichte Sprache",
 "Informationen über die Praxis Piller in Memmingen in Leichter Sprache.",
 "Praxis Piller in Leichter Sprache",
 f"""<div class="ls">
<p class="hinweis" role="note">Diese Seite ist in Leichter Sprache.<br>Sie ist ein Entwurf.<br>Eine Prüf-Gruppe hat den Text noch nicht geprüft.</p>
<h2>Wer sind wir?</h2>
<p>Wir sind die Praxis Piller.<br>Unsere Praxis ist in Memmingen.<br>Wir machen Physio-Therapie.<br>Und wir machen Ergo-Therapie.</p>
<h2>Was ist Physio-Therapie?</h2>
<p>Bei der Physio-Therapie machen Sie Übungen.<br>Die Übungen sind für Ihren Körper.<br>Sie können sich dann besser bewegen.</p>
<h2>Was ist Ergo-Therapie?</h2>
<p>Bei der Ergo-Therapie üben Sie Dinge aus dem Alltag.<br>Zum Beispiel: sich anziehen.<br>Oder: mit einem Stift schreiben.<br>Dann schaffen Sie mehr allein.</p>
<h2>Wo sind wir?</h2>
<p>Unsere Adresse ist:<br>Lindentor-Straße 22<br>87700 Memmingen</p>
<p>Die Praxis ist im Post-Gebäude.<br>Sie ist im Erdgeschoss.<br>Gehen Sie durch den Haupt-Eingang.<br>Dann links.</p>
<p>Wir haben noch einen zweiten Ort.<br>Das ist der Therapie-Hof.<br>Dort gibt es Tiere.<br>Die Adresse ist:<br>Stadtweiher-Straße 88<br>87700 Memmingen</p>
<h2>Wie bekomme ich einen Termin?</h2>
<p>Rufen Sie uns an.<br>Unsere Telefon-Nummer ist:<br>{TEL}</p>
<p>Sie brauchen meistens ein Rezept.<br>Das Rezept bekommen Sie von Ihrem Arzt.<br>Oder von Ihrer Ärztin.<br>Bringen Sie das Rezept mit.</p>
<h2>Wir kommen auch zu Ihnen nach Hause</h2>
<p>Sie können nicht in die Praxis kommen?<br>Dann kommen wir zu Ihnen.<br>Dafür brauchen Sie ein Rezept.<br>Auf dem Rezept steht dann: Haus-Besuch.</p>
<h2>Wann haben wir offen?</h2>
<p>{ph("Öffnungszeiten in Leichter Sprache, sobald sie feststehen.")}</p>
<h2>Notfall</h2>
<p>Bei einem Notfall rufen Sie die Nummer <a href="tel:112">112</a> an.</p>
</div>
""")

pages["barrierefreiheit/"] = ("Erklärung zur Barrierefreiheit",
 "Erklärung zur Barrierefreiheit des Website-Entwurfs der Praxis Piller in Memmingen.",
 "Erklärung zur Barrierefreiheit",
 f"""<p class="hinweis" role="note">Entwurf. Diese Erklärung gilt für die Beispielseite. Vor einem Echtbetrieb bitte fachlich prüfen lassen.</p>
<h2>Unser Ziel</h2>
<p>Diese Website soll für alle Menschen gut nutzbar sein. Wir richten uns nach den Web Content Accessibility Guidelines (WCAG) 2.2, Stufe AA.</p>
<h2>Wie wir prüfen</h2>
<p>Alle Seiten wurden am 27.11.2026 automatisch mit dem Werkzeug axe-core geprüft. Die Bedienung mit der Tastatur wurde stichprobenartig getestet. Ein Test mit Screenreadern und mit Menschen mit Behinderung steht noch aus.</p>
<h2>Was noch fehlt</h2>
<ul>
<li>Viele Angaben sind noch Platzhalter, zum Beispiel die Öffnungszeiten.</li>
<li>Es gibt noch keine echten Fotos.</li>
<li>Die Seite in Leichter Sprache ist noch nicht von einer Prüfgruppe geprüft.</li>
<li>Informationen in Gebärdensprache sind geplant.</li>
<li>Das Terminformular sendet im Entwurf nichts.</li>
<li>Angaben zur Barrierefreiheit der Praxisräume fehlen noch. {ph("Zugang, Türen, WC, Parken.")}</li>
</ul>
<h2>Rechtlicher Rahmen</h2>
<p>Das Barrierefreiheitsstärkungsgesetz (BFSG) gilt seit 28. Juni 2025 für bestimmte Dienstleistungen im elektronischen Geschäftsverkehr. Eine reine Informationsseite mit unverbindlicher Anfrage fällt typischerweise nicht darunter. Eine verbindliche Online-Buchung kann darunter fallen. Kleinstunternehmen sind ausgenommen. Ob das für die Praxis gilt, ist noch nicht geprüft. Diese Seite ist trotzdem barrierefrei gebaut.</p>
<h2>Barrieren melden</h2>
<p>Sie finden eine Barriere? Bitte sagen Sie uns Bescheid: Telefon {TEL}, E-Mail {email_ph()}</p>
<p>Stand: 27.11.2026</p>
""")

pages["impressum/"] = ("Impressum",
 "Impressum des Website-Entwurfs der Praxis Piller, Memmingen.",
 "Impressum",
 f"""<p class="hinweis" role="note">Entwurf für die Beispielseite. Keine Rechtsberatung. Vor einem Echtbetrieb rechtlich prüfen lassen. Die Angaben stammen aus dem Impressum der heutigen Website www.praxis-piller.de.</p>
<h2>Angaben nach § 5 Digitale-Dienste-Gesetz (DDG)</h2>
<p>Praxis Piller<br>Nikolas und Birgit Piller<br>{addr(H)}</p>
<p>{ph("offizieller Praxisname, Rechtsform und vertretungsberechtigte Personen.")}</p>
<h2>Kontakt</h2>
<p>Telefon: {TEL}<br>E-Mail: {email_ph()}</p>
<h2>Berufsbezeichnungen</h2>
<p>Staatlich anerkannte Krankengymnastin, verliehen in Bayern (Deutschland)<br>Staatlich anerkannter Ergotherapeut, verliehen in Bayern (Deutschland)</p>
<p>{ph("Welche Person trägt welche Berufsbezeichnung? Weitere Berufsbezeichnungen im Team?")}</p>
<h2>Berufsrechtliche Regelungen</h2>
<p>Gesetz über die Berufe in der Physiotherapie (Masseur- und Physiotherapeutengesetz, MPhG)<br>{ph("Ergotherapeutengesetz (ErgThG) ergänzen und Fundstellen prüfen.")}</p>
<h2>Zuständige Aufsichtsbehörde</h2>
<p>Gesundheitsamt der Stadt Memmingen<br>Buxacher Straße 16<br>87700 Memmingen</p>
<h2>Mitgliedschaft</h2>
<p>Deutscher Verband für Physiotherapie, Landesverband Bayern e. V.<br>Leibstraße 24<br>85540 Haar</p>
<h2>Berufshaftpflichtversicherung</h2>
<p>AachenMünchener Versicherung AG<br>AachenMünchener-Platz 1<br>52064 Aachen</p>
<p>{ph("Versicherung noch aktuell? Geltungsbereich?")}</p>
<h2>Umsatzsteuer</h2>
<p>{ph("Umsatzsteuer-Identifikationsnummer, falls vorhanden.")}</p>
<h2>Hinweis zu diesem Entwurf</h2>
<p>Diese Beispielseite hat NiWa Solutions erstellt (niwa.solutions). Sie ist nicht die offizielle Website der Praxis. Die offizielle Website ist www.praxis-piller.de.</p>
""")

pages["datenschutz/"] = ("Datenschutzerklärung",
 "Datenschutzerklärung des Website-Entwurfs der Praxis Piller, Memmingen.",
 "Datenschutzerklärung",
 f"""<p class="hinweis" role="note">Entwurf für die Beispielseite. Keine Rechtsberatung. Vor einem Echtbetrieb rechtlich prüfen lassen.</p>
<h2>Das Wichtigste in Kürze</h2>
<ul>
<li>Diese Website setzt keine Cookies.</li>
<li>Wir nutzen keine Analyse und keine Werbung.</li>
<li>Wir laden keine Schriften, Karten oder Videos von anderen Anbietern.</li>
<li>Im Entwurf sendet das Terminformular nichts.</li>
<li>Bitte senden Sie uns über die Website keine Gesundheitsdaten.</li>
</ul>
<h2>1. Verantwortliche</h2>
<p>Praxis Piller, Nikolas und Birgit Piller<br>{addr(H)}<br>Telefon: {TEL}<br>E-Mail: {email_ph()}</p>
<p>Datenschutzbeauftragte Person: {ph("Ist eine Person benannt? Wenn ja, Kontakt.")}</p>
<h2>2. Hosting und Server-Protokolle</h2>
<p>Beim Aufruf der Website verarbeitet der Hosting-Anbieter technisch nötige Daten, zum Beispiel IP-Adresse, Datum, Uhrzeit und aufgerufene Seite. Das ist nötig, um die Website sicher auszuliefern. Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO.</p>
<p>{ph("Hosting-Anbieter, Serverstandort, Speicherdauer der Protokolle, Vertrag zur Auftragsverarbeitung.")}</p>
<h2>3. Keine Cookies, kein Tracking</h2>
<p>Wir speichern keine Informationen auf Ihrem Gerät und lesen keine aus, die nicht unbedingt nötig sind. Eine Einwilligung nach § 25 Telekommunikation-Digitale-Dienste-Datenschutz-Gesetz (TDDDG) ist deshalb nicht nötig. Wir nutzen keine Analyse-, Werbe- oder Social-Media-Dienste.</p>
<h2>4. Terminanfrage</h2>
<p>Im Echtbetrieb verarbeiten wir die Angaben aus der Terminanfrage: Name, Telefon oder E-Mail, Standort und Wunschzeit. Zweck ist die Vereinbarung eines Termins. Rechtsgrundlage ist Art. 6 Abs. 1 lit. b DSGVO. Die Übertragung ist verschlüsselt. Bitte schreiben Sie keine Gesundheitsdaten in das Formular.</p>
<p>Speicherdauer: {ph("Löschfrist für Anfragen.")}</p>
<p>In diesem Entwurf wird nichts gesendet oder gespeichert.</p>
<h2>5. Kontakt per Telefon und E-Mail</h2>
<p>Wenn Sie uns anrufen oder schreiben, nutzen wir Ihre Angaben nur, um Ihr Anliegen zu bearbeiten. Eine normale E-Mail ist nicht immer verschlüsselt. Bitte senden Sie deshalb keine Gesundheitsdaten per E-Mail.</p>
<h2>6. Bewerbungen</h2>
<p>Bewerbungen nutzen wir nur für das Bewerbungsverfahren. {ph("Löschfrist für Bewerbungen.")}</p>
<h2>7. Links zu anderen Websites</h2>
<p>Wir verlinken zum Beispiel auf OpenStreetMap und natierlich-fit.de. Erst wenn Sie auf einen solchen Link klicken, gelangen Daten an den anderen Anbieter.</p>
<h2>8. Ihre Rechte</h2>
<p>Sie haben das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch. Eine Einwilligung können Sie jederzeit widerrufen.</p>
<p>Sie können sich bei einer Datenschutz-Aufsichtsbehörde beschweren. Zuständig für die Praxis ist das Bayerische Landesamt für Datenschutzaufsicht (BayLDA) in Ansbach.</p>
<h2>9. Keine automatisierten Entscheidungen</h2>
<p>Wir treffen keine automatisierten Entscheidungen und erstellen keine Profile.</p>
<p>Stand: 27.11.2026 (Entwurf)</p>
""")

def sitemap_body():
    items = "".join(f'<li><a href="../{p}">{v[2]}</a></li>' for p, v in pages.items() if p not in ("sitemap/",))
    return f"<ul>{items.replace('href=\"../\"', 'href=\"../\"')}</ul>"
pages["sitemap/"] = ("Sitemap", "Alle Seiten des Website-Entwurfs der Praxis Piller.", "Sitemap", "")
pages["sitemap/"] = ("Sitemap", "Alle Seiten des Website-Entwurfs der Praxis Piller.", "Sitemap", sitemap_body())

CRUMB_PARENT = {"handtherapie/": ("ergotherapie/", "Ergotherapie")}

def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    for f in (ROOT / "assets").iterdir():
        shutil.copy(f, OUT / "assets" / f.name)
    for path, (title, desc, h1, body) in pages.items():
        target = OUT / path / "index.html" if path else OUT / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page(path, title, desc, h1, body, CRUMB_PARENT.get(path)), encoding="utf-8")
    # 404 mit absoluten Pfaden nicht möglich (Unterordner), daher Links zur Startseite relativ zur Wurzel des Projekts
    nf = page("404/", "Seite nicht gefunden", "Diese Seite gibt es nicht.", "Seite nicht gefunden",
              f"<p>Diese Seite gibt es leider nicht. Rufen Sie uns gern an: {TEL}.</p>")
    (OUT / "404.html").write_text(nf.replace('href="../', 'href="' + os.environ.get("BASE", "/")).replace('src="../', 'src="' + os.environ.get("BASE", "/")), encoding="utf-8")
    if THEME == "v2":
        import theme_v2
        theme_v2.assets(ROOT, OUT)
    if THEME == "v3":
        import theme_v3
        theme_v3.assets(ROOT, OUT)
    (OUT / "robots.txt").write_text("# Beispielentwurf von NiWa Solutions. Nicht indexieren.\nUser-agent: *\nDisallow: /\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    seen = []
    for p in PH_LIST:
        if p not in seen:
            seen.append(p)
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs/platzhalter.md").write_text("# Platzhalter in der Beispielseite\n\n" + "\n".join(f"{i+1}. {p}" for i, p in enumerate(seen)) + "\n", encoding="utf-8")
    print(f"{len(pages)} Seiten, {len(seen)} Platzhalter")

if __name__ == "__main__":
    main()
