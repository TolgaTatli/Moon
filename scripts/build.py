#!/usr/bin/env python3
"""Builds the hub (index.html, en/index.html), sitemap.xml, llms.txt and the per-tool snippets from data/*.json.
Standard library only. Run from the repo root: python3 -I scripts/build.py"""
import json, html, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://camino.earth/"
OUT2 = "https://azcourthelp.org/all-documents/published/eviction-2/accion-de-desalojo-formulario/876-04-hoja-de-informacion-legal-sobre-el-desalojo-de-vivienda/file"
E = lambda s: html.escape(s, quote=True)
sites = json.load(open(f"{ROOT}/data/sites.json", encoding="utf-8"))
links = json.load(open(f"{ROOT}/data/links.json", encoding="utf-8"))
by = {s["slug"]: s for s in sites}

# links.json check: heat links to the hub only, everyone else has 2 to 3 relations, all relations exist
for slug, rel in links.items():
    assert slug in by, slug
    assert all(r in by and r != slug for r in rel), (slug, rel)
    assert (slug == "calor-ayuda-phx" and rel == []) or 2 <= len(rel) <= 3, (slug, rel)

T = {
 "es": dict(lang="es", locale="es_US", alt="en_US", url=SITE, other=SITE + "en/",
  title="Ayuda en Phoenix: herramientas gratis en español e inglés",
  desc="Ayuda gratis en español e inglés en Phoenix y Arizona: derechos, DACA, escuela, estafas, un familiar detenido y calor. Sin rastreo, sin cookies, sin anuncios.",
  imgalt="Ayuda en Phoenix: herramientas gratis en español e inglés. Sin rastreo.",
  h1="Ayuda en Phoenix", skip="Ir al contenido", switch="Idioma / Language",
  lead="Ayuda en Phoenix reúne herramientas gratuitas, en español e inglés, para familias inmigrantes y personas que buscan ayuda en Phoenix y Arizona: tus derechos, DACA, la escuela, estafas, un familiar detenido y el calor.",
  who="Cada herramienta resume lo que dicen las fuentes oficiales y te lleva a ayuda gratuita. No damos asesoría legal. Son páginas sencillas que funcionan en el celular y no te piden nada.",
  h_tools="Herramientas", h_jobs="Para quienes buscan trabajo", h_how="Cómo funciona", h_out="Más ayuda gratis de otras organizaciones",
  out_note="Estas herramientas no son nuestras. Las hacen otras organizaciones y te llevan a su sitio.",
  out_name="AZ Eviction Help (Arizona Bar Foundation)", out_line="Si te llegó un aviso de desalojo o papeles de la corte: herramienta gratuita en español e inglés, del Arizona Bar Foundation. Los plazos son cortos, ábrela hoy.",
  out_href="https://azevictionhelp.org/es", out_tag="Sitio de otra organización, se abre en azevictionhelp.org",
  out2_name="AZCourtHelp: hoja de información legal sobre el desalojo (español)", out2_line="Hoja oficial en español sobre la acción de desalojo de vivienda.", out2_tag="Documento de otra organización, se abre en azcourthelp.org",
  how=["Es gratis. No hay cuentas, ni cookies, ni anuncios, ni rastreo.", "Lo que escribes en una herramienta no sale de tu teléfono o computadora.", "Cada página dice de dónde salen sus datos y cuándo se revisaron.", "El texto en español todavía no lo ha revisado una persona hablante nativa."],
  foot="Este sitio solo enlaza a otras páginas. Sin rastreo, sin cookies, sin anuncios. Está alojado en GitHub Pages, que puede guardar registros estándar de visitas que nosotros no podemos ver ni controlar.",
  ldname="Ayuda en Phoenix", itemname="Herramientas de Ayuda en Phoenix", href_suffix=""),
 "en": dict(lang="en", locale="en_US", alt="es_US", url=SITE + "en/", other=SITE,
  title="Help in Phoenix: free tools in Spanish and English",
  desc="Free help in Spanish and English in Phoenix and Arizona: your rights, DACA, school, scams, a detained relative and heat. No tracking, no cookies, no ads.",
  imgalt="Help in Phoenix: free tools in Spanish and English. No tracking.",
  h1="Help in Phoenix", skip="Skip to content", switch="Idioma / Language",
  lead="Help in Phoenix gathers free tools, in Spanish and English, for immigrant families and people looking for help in Phoenix and Arizona: your rights, DACA, school, scams, a detained relative and the heat.",
  who="Each tool sums up what official sources say and points you to free help. We do not give legal advice. They are simple pages that work on a phone and ask you for nothing.",
  h_tools="Tools", h_jobs="For people looking for work", h_how="How it works", h_out="More free help from other organizations",
  out_note="These tools are not ours. Other organizations run them and they open on their own site.",
  out_name="AZ Eviction Help (Arizona Bar Foundation)", out_line="If you got an eviction notice or court papers: a free tool in English and Spanish from the Arizona Bar Foundation. Deadlines are short, so open it today.",
  out_href="https://azevictionhelp.org/", out_tag="Another organization's site, opens at azevictionhelp.org",
  out2_name="AZCourtHelp: eviction legal information sheet (Spanish)", out2_line="Official sheet in Spanish about the housing eviction action.", out2_tag="Another organization's document, opens at azcourthelp.org",
  how=["It is free. No accounts, no cookies, no ads, no tracking.", "What you type in a tool never leaves your device.", "Each page says where its facts come from and when they were checked.", "The Spanish text has not yet been read by a native speaker."],
  foot="This site only links to other pages. No tracking, no cookies, no ads. It is hosted on GitHub Pages, which may keep standard visit logs that we cannot see or control.",
  ldname="Help in Phoenix", itemname="Help in Phoenix tools", href_suffix="?lang=en"),
}

def card(s, L):
    n = s["title_" + L["lang"]]; l = s["line_" + L["lang"]]
    suffix = "?lang=es" if (s["slug"] == "fresh-start-resume" and L["lang"] == "es") else L["href_suffix"]  # Fresh Start Resume opens in English unless told
    return f'<li><a class="card" href="{SITE}{s["slug"]}/{suffix}"><span class="t">{E(n)}</span><span class="l">{E(l)}</span></a></li>'

def page(L):
    tools = [s for s in sites if s["group"] == "tools"]; jobs = [s for s in sites if s["group"] == "jobs"]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": L["url"] + "#page", "url": L["url"], "name": L["title"], "description": L["desc"], "inLanguage": L["lang"],
         "mainEntity": {"@id": L["url"] + "#list"}},
        {"@type": "ItemList", "@id": L["url"] + "#list", "name": L["itemname"], "numberOfItems": len(sites),
         "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": s["title_" + L["lang"]], "url": SITE + s["slug"] + "/"} for i, s in enumerate(tools + jobs)]}]}
    es_on = ' aria-current="page"' if L["lang"] == "es" else ""; en_on = ' aria-current="page"' if L["lang"] == "en" else ""
    howli = "".join(f"<li>{E(x)}</li>" for x in L["how"])
    pre = "../" if L["lang"] == "en" else ""
    return f'''<!DOCTYPE html>
<html lang="{L["lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(L["title"])}</title>
<meta name="description" content="{E(L["desc"])}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{L["url"]}">
<link rel="alternate" hreflang="es" href="{SITE}">
<link rel="alternate" hreflang="en" href="{SITE}en/">
<link rel="alternate" hreflang="x-default" href="{SITE}">
<meta property="og:site_name" content="{E(L["ldname"])}">
<meta property="og:title" content="{E(L["title"])}">
<meta property="og:description" content="{E(L["desc"])}">
<meta property="og:image" content="{SITE}og-hub.png">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{E(L["imgalt"])}">
<meta property="og:url" content="{L["url"]}">
<meta property="og:type" content="website">
<meta property="og:locale" content="{L["locale"]}">
<meta property="og:locale:alternate" content="{L["alt"]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(L["title"])}">
<meta name="twitter:description" content="{E(L["desc"])}">
<meta name="twitter:image" content="{SITE}og-hub.png">
<meta name="twitter:image:alt" content="{E(L["imgalt"])}">
<meta name="theme-color" content="#1d4e89">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; img-src 'self' data:; manifest-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, indent=1)}</script>
<link rel="stylesheet" href="/styles.css">
</head>
<body>
<a class="skip" href="#main">{E(L["skip"])}</a>
<header class="top">
  <p class="brand">{E(L["h1"])}</p>
  <nav class="langs" aria-label="{E(L["switch"])}">
    <a href="{SITE}" hreflang="es" lang="es" aria-label="ES, Español"{es_on}>ES</a>
    <a href="{SITE}en/" hreflang="en" lang="en" aria-label="EN, English"{en_on}>EN</a>
  </nav>
</header>
<main id="main" tabindex="-1">
<div class="wrap">
<h1>{E(L["h1"])}</h1>
<p class="lead">{E(L["lead"])}</p>
<p>{E(L["who"])}</p>
<section aria-labelledby="h-tools">
<h2 id="h-tools">{E(L["h_tools"])}</h2>
<ul class="cards">
{chr(10).join(card(s, L) for s in tools)}
</ul>
</section>
<section aria-labelledby="h-jobs">
<h2 id="h-jobs">{E(L["h_jobs"])}</h2>
<ul class="cards">
{chr(10).join(card(s, L) for s in jobs)}
</ul>
</section>
<section aria-labelledby="h-out">
<h2 id="h-out">{E(L["h_out"])}</h2>
<p>{E(L["out_note"])}</p>
<ul class="cards">
<li><a class="card" href="{L["out_href"]}" rel="noopener noreferrer"><span class="t">{E(L["out_name"])}</span><span class="l">{E(L["out_line"])}</span><span class="l">{E(L["out_tag"])}</span></a></li>
<li><a class="card" href="{OUT2}" rel="noopener noreferrer"><span class="t">{E(L["out2_name"])}</span><span class="l">{E(L["out2_line"])}</span><span class="l">{E(L["out2_tag"])}</span></a></li>
</ul>
</section>
<section aria-labelledby="h-how" class="panel">
<h2 id="h-how">{E(L["h_how"])}</h2>
<ul class="list">{howli}</ul>
</section>
</div>
</main>
<footer>
  <p>{E(L["foot"])}</p>
</footer>
</body>
</html>
'''

def write(p, t):
    os.makedirs(os.path.dirname(os.path.join(ROOT, p)) or ".", exist_ok=True)
    open(os.path.join(ROOT, p), "w", encoding="utf-8").write(t)

write("index.html", page(T["es"]))
write("en/index.html", page(T["en"]))

# sitemap: hub es and en, then every tool URL exactly as served
def url(loc, alts=True):
    a = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{h}" href="{hr}"/>' for h, hr in (("es", SITE), ("en", SITE + "en/"), ("x-default", SITE))) if alts else ""
    return f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>2026-11-28</lastmod>{a}\n  </url>\n"
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + url(SITE) + url(SITE + "en/")
for s in sites: sm += f"  <url>\n    <loc>{SITE}{s['slug']}/</loc>\n  </url>\n"
write("sitemap.xml", sm + "</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n")

# llms.txt: factual, one line per tool, checked-on dates from each tool's docs/SOURCES.md
lt = "# Ayuda en Phoenix / Help in Phoenix\n\n> A hub of free web tools in Spanish and English for people in Phoenix and Arizona: immigration rights, DACA renewal timing, school enrollment, notary fraud, a detained relative, heat, sober living and scam checks, and a resume builder. Each tool summarizes official sources, links to free help and says when its facts were checked. No tracking, no cookies, no ads, no accounts. Not legal advice.\n\n## Tools\n"
for s in sites:
    ck = f" (facts checked on {s['checked']})" if s["checked"] else " (no outside facts to check)"
    lt += f"- [{s['title_en']} / {s['title_es']}]({SITE}{s['slug']}/): {s['line_en']}{ck}\n"
lt += f"\n## Pages\n- [Hub in Spanish]({SITE}): the list above, in Spanish.\n- [Hub in English]({SITE}en/): the list above, in English.\n\n## Limits\n- The tools give information from official sources. They do not give legal, medical or career advice.\n- The Spanish text has not yet been reviewed by a native speaker.\n- The sites are hosted on GitHub Pages, which may keep standard visit logs that the authors cannot see.\n"
write("llms.txt", lt)

# per-tool "Más ayuda" snippets (the HTML each tool PR inserts before </main>)
def snippet(slug):
    rel = links[slug]
    # English readers keep English: the same links with ?lang=en are in a second set shown only in English
    items_en = ""
    for r in rel:
        s = by[r]
        items_en += f'<a class="btn secondary" href="{SITE}{r}/?lang=en">{E(s["title_en"])}</a>'
    hub_es = f'<a class="btn secondary" href="{SITE}">Ayuda en Phoenix: todas las herramientas</a>'
    hub_en = f'<a class="btn secondary" href="{SITE}en/" lang="en">Help in Phoenix: all the tools</a>'
    es_block = f'<div class="es"><h2 id="mas-ayuda-h">Más ayuda</h2><p>Otras páginas gratuitas que te pueden servir.</p><div class="calls">{"".join(f"""<a class="btn secondary" href="{SITE}{r}/">{E(by[r]["title_es"])}</a>""" for r in rel)}{hub_es}</div></div>'
    en_block = f'<div class="en" lang="en"><h2 id="mas-ayuda-h-en">More help</h2><p>Other free pages that may help.</p><div class="calls">{items_en}{hub_en}</div></div>'
    if not rel:
        es_block = f'<div class="es"><h2 id="mas-ayuda-h">Más ayuda</h2><p>Más páginas gratuitas para Phoenix y Arizona.</p><div class="calls">{hub_es}</div></div>'
        en_block = f'<div class="en" lang="en"><h2 id="mas-ayuda-h-en">More help</h2><p>More free pages for Phoenix and Arizona.</p><div class="calls">{hub_en}</div></div>'
    return f'<section class="panel no-print" id="mas-ayuda">{es_block}{en_block}</section>'
for slug in links: write(f"snippets/{slug}.html", snippet(slug) + "\n")
print("built", len(sites), "sites")
