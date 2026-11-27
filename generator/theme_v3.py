"""Entwurf 3: Stil des ursprünglichen Entwurfs 2 (Commit ef6cc7f, Apple-Stil) in Praxisgelb.
Gleiche Grundinhalte wie Entwurf 1 (build.py) und dieselben pflegbaren Inhalte wie Entwurf 2
(../inhalte/*.json über Pages CMS, Logik in theme_v2.py). Aufruf über build.py mit THEME=v3."""
import re, shutil
from pathlib import Path
import theme_v2 as cmsmod

HERE = Path(__file__).parent / "themes" / "v3"
MQ_V1 = "(max-width: 47.99rem)"
MQ_V3 = "(max-width: 68.74rem)"


def assets(root, out):
    a = out / "assets"
    shutil.copy(HERE / "style.css", a / "style.css")
    shutil.copy(HERE / "logo-wortmarke-dunkel.png", a / "logo-wortmarke-dunkel.png")
    js = (root / "assets" / "site.js").read_text(encoding="utf-8")
    assert MQ_V1 in js
    js = (js.replace(MQ_V1, MQ_V3) + "\n" + (HERE / "reveal.js").read_text(encoding="utf-8")
          + "\n" + (cmsmod.HERE / "v2.js").read_text(encoding="utf-8"))
    (a / "site.js").write_text(js, encoding="utf-8")
    cmsmod.bilder_kopieren(out)


def _bands(body):
    """Teilt den Seiteninhalt an <h2> der obersten Ebene in Bänder (nur Startseite)."""
    parts = re.split(r"\n(?=<h2)", body)
    out = []
    for i, part in enumerate(parts):
        tone = "band-soft" if i % 2 == 0 else "band-white"
        out.append(f'<div class="band {tone}"><div class="wrap">\n{part}\n</div></div>')
    return "\n".join(out)


def page(path, title, desc, h1, body, crumb, g):
    D, H, T, NAV, FOOT, FOOT2 = g["D"], g["H"], g["T"], g["NAV"], g["FOOT"], g["FOOT2"]
    addr, TEL, schema, html = g["addr"], g["TEL"], g["schema"], g["html"]
    depth = path.count("/")
    pre = "../" * depth if depth else "./"
    body = cmsmod.cms_v2(body, pre)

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
    logo = f'<img src="{pre}assets/logo-wortmarke-dunkel.png" alt="Praxis Piller Startseite" width="674" height="27">'

    if path == "":
        cut = body.index('<h2 id="leistungen">')
        intro, rest = body[:cut], body[cut:]
        content = f"""<section class="hero" aria-labelledby="titel">
<div class="wrap hero-inner">
<p class="eyebrow">Praxis Piller in Memmingen</p>
<h1 id="titel">{h1}</h1>
{intro}
</div>
</section>
{_bands(rest)}"""
    else:
        lead = ""
        m = re.match(r'\s*(<p class="lead">.*?</p>)\s*', body, re.S)
        if m:
            lead, body = m.group(1), body[m.end():]
        content = f"""<div class="page-hero"><div class="wrap">
{bc}
<h1>{h1}</h1>
{lead}
</div></div>
<div class="wrap content">
{body}
</div>"""

    return f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; form-action 'none'; base-uri 'self'; object-src 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#f5f5f7">
<title>{title} (Entwurf 3) | Praxis Piller</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="stylesheet" href="{pre}assets/style.css">
<link rel="icon" href="{pre}assets/favicon.svg" type="image/svg+xml">
<script src="{pre}assets/site.js" defer></script>
<script type="application/ld+json">
{ld}
</script>
</head>
<body class="v3">
<a class="skip" href="#inhalt">Zum Inhalt springen</a>
<aside class="draft" aria-label="Hinweis zum Beispielentwurf"><p><strong>Beispielentwurf von NiWa Solutions, Entwurf 3.</strong> Dies ist nicht die offizielle Website der Praxis Piller. Die offizielle Website ist www.praxis-piller.de.</p></aside>
<header class="site-header">
  <div class="bar wrap-wide">
    <a class="brand" href="{L("")}">{logo}</a>
    <div class="mobile-actions">
      <a class="pill pill-tel" href="tel:{D["telefon_link"]}">Anrufen<span class="sr-only">: {D["telefon_anzeige"]}</span></a>
      <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="hauptmenue" hidden>Menü</button>
    </div>
    <nav class="main-nav" id="hauptmenue" aria-label="Hauptmenü"><ul>{nav}</ul></nav>
    <div class="head-actions">
      <a class="pill pill-primary" href="{L("termin/")}">Termin anfragen</a>
    </div>
  </div>
</header>
{cmsmod.hinweis_banner()}
<main id="inhalt" tabindex="-1">
{content}
</main>
<footer class="site-footer">
  <div class="wrap-wide foot-grid">
    <section aria-labelledby="f-kontakt">
      <h2 id="f-kontakt" class="foot-logo"><a href="{L("")}">{logo}</a></h2>
      <p><strong>Hauptpraxis</strong><br>{addr(H)}<br>{H["zusatz"]}</p>
      <p><strong>Therapiehof (Ergotherapie)</strong><br>{addr(T)}</p>
      <p>Telefon: {TEL}</p>
    </section>
    <nav aria-label="Leistungen und Praxis"><h2>Leistungen und Praxis</h2><ul>{foot1}</ul></nav>
    <nav aria-label="Service und Rechtliches"><h2>Service und Rechtliches</h2><ul>{foot2}</ul></nav>
  </div>
  <p class="wrap-wide draft-foot">Beispielentwurf 3 von NiWa Solutions, Stand 27.11.2026. Kein Versand von Formulardaten, keine Cookies, kein Tracking. Offizielle Website: www.praxis-piller.de.</p>
</footer>
</body>
</html>
"""
