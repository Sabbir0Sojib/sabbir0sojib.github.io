# Page generator for sabbir0sojib.github.io. Run: python3 .impeccable/build-pages.py
import os, re, glob, datetime, json, shutil, filecmp, html as _html
from urllib.parse import unquote
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the repository folder
VER = "20261231c"   # bump to force browsers to load new CSS/JS
NAV = [("index.html","Profile"),("research.html","Research"),("projects.html","Projects"),("maps.html","Maps"),("gallery.html","Gallery"),("fun.html","Fun")]
CUR = ' aria-current="page"'
SITE = "https://sabbir0sojib.github.io/"
def content(name):
    with open(os.path.join(OUT, "content", name + ".json"), encoding="utf-8") as f:
        return json.load(f)

# Profile links and site text come from Pages CMS (content/profile.json, content/site.json), never typed here
_PROFILE, _SITE_TEXT = content("profile"), content("site")
def _first_email(p):
    for e in p.get("emails") or []:
        addr = e.get("address") if isinstance(e, dict) else e
        if addr: return str(addr).strip()
    return ""
EMAIL = _first_email(_PROFILE)
ORCID_ID = str(_PROFILE.get("orcid") or "").strip()
ORCID = "https://orcid.org/" + ORCID_ID if ORCID_ID else ""
LINKEDIN = str(_PROFILE.get("linkedin") or "").strip()
GITHUB = str(_PROFILE.get("github") or "").strip()
def _profile_links(item):
    """Utility bar and footer links, in the order ORCID, LinkedIn, GitHub, Email; empty fields are left out."""
    e = lambda u: _html.escape(u, quote=True)
    links = []
    if ORCID: links.append(f'<a href="{e(ORCID)}" target="_blank" rel="me noopener">{icon("orcid")}ORCID</a>')
    if LINKEDIN: links.append(f'<a href="{e(LINKEDIN)}" target="_blank" rel="me noopener">{icon("linkedin")}LinkedIn</a>')
    if GITHUB: links.append(f'<a href="{e(GITHUB)}" target="_blank" rel="me noopener">{icon("github")}GitHub</a>')
    if EMAIL: links.append(f'<a href="mailto:{e(EMAIL)}">{icon("envelope")}Email</a>')
    return links
AUTHOR_LINE = " ".join(str(_SITE_TEXT.get("author_line") or "").split()).rstrip(".")   # one sentence with full name, field and university
FOOTER_TAGLINE = _html.escape(_SITE_TEXT.get("footer_tagline") or "")
FOOTER_TEXT = _html.escape(str(_SITE_TEXT.get("footer") or "").replace("{year}", str(datetime.date.today().year)))

def slug(t):
    """Page name for a map, the same rule as mapSlug() in assets/js/site.js."""
    return re.sub(r"[^a-z0-9]+", "-", str(t or "").lower().replace("&", " and ")).strip("-")[:80].rstrip("-")   # at most 80 characters

OWNER_CITE = "Islam, M.S."
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
def short_title(r):
    """A research title short enough for search results: the optional short title from Pages CMS, else the
    part before a colon when the title is long, else the full title."""
    title = " ".join(str(r.get("title") or "").split())
    short = " ".join(str(r.get("short_title") or "").split())
    if short: return short
    return title.split(":")[0].strip() if len(title) > 70 and ":" in title else title

def research_slug(r):
    """Page name for a research item: the first 8 words of its title and its year (the same rule as researchSlug() in site.js)."""
    words = [w for w in slug(r.get("title", "")).split("-") if w][:8]
    year = re.sub(r"[^0-9]", "", str(r.get("year") or ""))
    return "-".join(words + ([year] if year else []))
def nice_date(r):
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", str(r.get("date") or ""))
    return f"{MONTHS[int(m[2]) - 1]} {int(m[3])}, {m[1]}" if m else str(r.get("year") or "")
def split_authors(text):
    """ "Ali, M.Y., Islam, M.S., and Islam, M.R." -> ["Ali, M.Y.", "Islam, M.S.", "Islam, M.R."] """
    return [a.strip() for a in re.findall(r"[A-Z][\w'\- ]*?,\s*(?:[A-Z]\.\s*)+", text or "")]

def research_kind(r):
    """poster, manuscript (not accepted yet), project (field work), thesis or paper."""
    rtype, status = str(r.get("type") or "").lower(), str(r.get("status") or "").lower()
    return ("poster" if "poster" in status else "manuscript" if rtype == "journal" and not re.search(r"publish|accept", status)
            else "project" if rtype in ("field", "other") else "thesis" if rtype == "thesis" else "paper")
def journal_parts(venue):
    """ "Journal, volume, article number" as typed in Pages CMS -> its three parts; all empty while a manuscript is only submitted."""
    parts = [x.strip() for x in str(venue or "").split(",")]
    if not parts[0] or parts[0].lower().startswith("submitted"): return "", "", ""
    number = lambda i: parts[i] if len(parts) > i and parts[i].isdigit() else ""
    return parts[0], number(1), number(2)
def doi_of(r):
    m = re.match(r"https?://(?:dx\.)?doi\.org/(10\.\S+)$", str(r.get("link") or "").strip(), re.I)
    return m[1] if m else ""
def went_public(r):
    """The day an item was presented or published, for search engines. A journal can print next year on a paper that is
    already online, and a date in the future confuses them, so the Last update day (not shown) is used then."""
    if research_kind(r) == "manuscript": return ""
    online = str(r.get("updated") or "") if re.search(r"publish", str(r.get("status") or ""), re.I) else ""
    return str(r.get("date") or online or r.get("year") or "")
def part_of(r):
    """Structured data for where an item appeared: a journal and its volume, or a conference."""
    if str(r.get("type") or "").lower() != "journal":
        return {"@type": "CreativeWork", "name": str(r["venue"]).strip()} if str(r.get("venue") or "").strip() else None
    journal, volume, _ = journal_parts(r.get("venue"))
    if not journal: return None
    periodical = {"@type": "Periodical", "name": journal}
    return {"@type": "PublicationVolume", "volumeNumber": volume, "isPartOf": periodical} if volume else periodical

def newest_first(items):
    """Newest first by date; items with only a year come after the dated items of that year (same as newestFirst() in site.js)."""
    base = lambda x: str(x.get("date") or (str(x.get("year") or "0000")[:4] + "-00"))
    key = lambda x: str(x.get("order_date") or "") or max(base(x), str(x.get("updated") or ""))   # optional "updated" date moves an item up, unseen
    return [x for _, x in sorted(enumerate(items), key=lambda p: (key(p[1]), -p[0]), reverse=True)]

def ld(data):
    return '  <script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"

def clip(text, n=158, whole=90):
    """Shorten text to at most n characters: end at the last full sentence when that leaves at least
    `whole` characters, otherwise at a word, with an ellipsis."""
    text = " ".join(str(text).split())
    if len(text) <= n: return text
    ends = [m.end() for m in re.finditer(r"[a-z0-9)%]{2}[.!?](?=\s)", text[: n + 1])]   # not "M.S." or "B.Sc."
    if ends and ends[-1] >= whole: return text[: ends[-1]]
    return text[:n].rsplit(" ", 1)[0].rstrip(",;:.") + "…"

SEARCH_LEN = 158   # about what Google shows under a title
def shorten(text, room):
    """At most `room` characters that never stop mid thought: up to a full sentence, else to the end of a clause."""
    text = " ".join(str(text or "").split())
    if len(text) > room:
        sentences = [m.end() for m in re.finditer(r"[a-z0-9)%]{2}[.!?](?=\s)", text[: room + 1])]   # not "M.S." or "B.Sc."
        clauses = [m.start() for m in re.finditer(r"[:;](?=\s)", text[:room])]
        commas = [m.start() for m in re.finditer(r",(?=\s)", text[:room])]
        cut = next((c[-1] for c in (sentences, clauses, commas) if c and c[-1] >= 55), 0)
        text = text[:cut] if cut else text[: room - 1].rsplit(" ", 1)[0].rstrip(",;:.") + "…"
    return text if not text or text[-1] in ".!?…" else text + "."
def search_text(body, who):
    """The text under a title in search results: what the page shows first, then who made it."""
    return f"{shorten(body, SEARCH_LEN - len(who) - 1)} {who}".strip()

# The same person on every page: many people are called Md Sabbir Islam, and the ORCID tells search engines which one
OWNER = "Md Sabbir Islam"
AUTHOR = {"@type": "Person", "@id": SITE + "#person", "name": OWNER, "url": SITE, **({"sameAs": ORCID} if ORCID else {})}

import subprocess
def changed(*paths):
    """Date a file last changed in git (YYYY-MM-DD), so sitemap dates are real, not the build day."""
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", *paths], cwd=OUT, capture_output=True, text=True, timeout=20).stdout.strip()
        return out or datetime.date.today().isoformat()
    except Exception:
        return datetime.date.today().isoformat()

def research_text(r):
    """The text under a research page's title in search results: the Description for Google from Pages CMS, or else
    the summary, the abstract or the full title, then what it is and where it appeared."""
    clean = lambda k: " ".join(str(r.get(k) or "").split())
    own, kind, title, venue, year = clean("google_description"), research_kind(r), clean("title"), clean("venue"), clean("year")
    if own: return clip(own, 165)
    note = clean("note")
    if kind == "project":   # field work: his role, not his project
        role = f"{OWNER}: {note[0].lower() + note[1:]}" if note else f"With {OWNER}."
        return search_text(", ".join(filter(None, [title, venue, year])), role)
    tag = re.search(r"\(([^()]{2,24})\)", venue)
    event, who = tag[1] if tag else venue.split(",")[0], f"{kind.capitalize()} by {OWNER}"
    if clean("type").lower() == "conference": who += f", presented at {event}, {nice_date(r)}" if event else ""
    elif kind == "manuscript": who += f", {clean('status').lower()}" if clean("status") else ""
    elif year: who += f", {year}"
    short = short_title(r)
    rest = title[len(short):].lstrip(": ") if title.startswith(short + ":") else title if short != title else ""
    return search_text(note or clean("abstract") or rest or venue, who + ".")

def moved_page(old, to, label):
    """A tiny page at an old address that takes people, and Google, straight to the new one. GitHub Pages has no
    server redirects; Google treats an instant refresh as a permanent move, so the old address keeps its value."""
    write(old, f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{_html.escape(label)} | {OWNER}</title>
  <link rel="canonical" href="{SITE}{to}">
  <meta http-equiv="refresh" content="0; url=/{to}">
  <script>location.replace("/{to}" + location.search + location.hash);</script>
</head>
<body><p><a href="/{to}">{_html.escape(label)}</a></p></body>
</html>
''')
def moved_to(path):
    """Where a moved_page() points ("research/x.html"), or "" for a normal page."""
    with open(os.path.join(OUT, path), encoding="utf-8") as f: m = re.search(r'http-equiv="refresh" content="0; url=/([^"]+)"', f.read(3000))
    return m[1] if m else ""
def tidy_folder(folder, made, find_new, section, label):
    """After the pages of a folder are written: a page whose title changed (so its address did too) becomes a
    moved_page(); a page whose item was deleted goes away; the bare folder address opens the section's page."""
    new_home = {}
    for f in sorted(glob.glob(os.path.join(OUT, folder, "*.html"))):
        base = os.path.basename(f)
        if base in made or base == "index.html" or moved_to(f"{folder}/{base}"): continue
        with open(f, encoding="utf-8") as h: new_home[base] = find_new(base, h.read())
    for f in sorted(glob.glob(os.path.join(OUT, folder, "*.html"))):
        base = os.path.basename(f)
        if base in made or base == "index.html": continue
        to = new_home[base] if base in new_home else os.path.basename(moved_to(f"{folder}/{base}"))
        if to in new_home: to = new_home[to]   # moved twice: go straight to the last address
        if to in made: moved_page(f"{folder}/{base}", f"{folder}/{to}", made[to])
        else: os.remove(f)
    moved_page(f"{folder}/index.html", section, label)

def person_jsonld():
    """Structured data for search engines, built from content/profile.json on every build."""
    p = content("profile")
    orcid = "https://orcid.org/" + p["orcid"] if p.get("orcid") else None
    data = {
        "@context": "https://schema.org",
        "@type": "Person",
        "@id": SITE + "#person",
        "name": p.get("name"),
        "alternateName": ["Sabbir Islam Sojib", "Md. Sabbir Islam", "Sabbir0Sojib"],   # "Md." is how journals print it
        "description": AUTHOR_LINE or " ".join(str(p.get("bio") or "").split()),
        "url": SITE,
        "image": SITE + p.get("photo", "").lstrip("/"),
        "jobTitle": p.get("role"),
        "affiliation": {"@type": "CollegeOrUniversity", "name": "Pabna University of Science and Technology"},
        "address": {"@type": "PostalAddress", "addressLocality": "Pabna", "addressCountry": "BD"},
        "knowsAbout": ["GIS", "Remote sensing", "Cartography"] + p.get("interests", []),
        "knowsLanguage": [str(x).split(",")[0].strip() for x in p.get("languages", []) if str(x).strip()],
        "award": [f'{a.get("text", "")} ({a.get("year", "")})'.replace(" ()", "") for a in p.get("awards", []) if a.get("text")],
        "sameAs": [u for u in (orcid, p.get("linkedin"), p.get("github"), p.get("scholar"), p.get("researchgate"), p.get("academia")) if u],
    }
    data.pop("@context")
    data = {"@context": "https://schema.org", "@type": "ProfilePage", "url": SITE, "name": f'{p.get("name")}, {p.get("role")}',
            "dateModified": changed("content/profile.json"), "mainEntity": data}
    site = {"@context": "https://schema.org", "@type": "WebSite", "name": p.get("name"), "alternateName": ["Sabbir Islam Sojib", "Md Sabbir Islam, GIS and Remote Sensing"], "url": SITE}
    dump = lambda d: json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
    return f'  <script type="application/ld+json">{dump(data)}</script>\n  <script type="application/ld+json">{dump(site)}</script>\n'

SHARE = SITE + "assets/img/share-card.jpg"   # 1200x630 link preview, built from .impeccable/share-card.html
def icon(n, cls="i"): return f'<svg class="{cls}" aria-hidden="true"><use href="assets/icons.svg?v={VER}#{n}"/></svg>'
ARROW = icon("arrow")

def page(fname, title, desc, body, extra_head="", extra_js="", og=None):
    url = SITE if fname in ("index.html", "404.html") else SITE + fname
    here = "maps.html" if fname.startswith("maps/") else "research.html" if fname.startswith("research/") else fname
    nav = "\n".join(f'          <a href="{h}"{CUR if h==here else ""}>{t}</a>' for h,t in NAV)
    og_img, og_w, og_h, og_alt = og or (SHARE, 1200, 630, "Md Sabbir Islam, Remote Sensing and Geospatial Deep Learning")
    foot_nav = "\n".join(f'          <li><a href="{h}">{t}</a></li>' for h,t in NAV)
    return f'''<!doctype html>
<html lang="en" data-v="{VER}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'sha256-WZRJfWvsnNCPcxzZwvyhovnZGqhZaC+8gPGPRbx6wTk='; style-src 'self' 'unsafe-inline'; img-src 'self' data: https://server.arcgisonline.com https://tiles.maps.eox.at; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'; upgrade-insecure-requests">
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="author" content="Md Sabbir Islam">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Md Sabbir Islam">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="{og_img}">
  <meta property="og:image:width" content="{og_w}">
  <meta property="og:image:height" content="{og_h}">
  <meta property="og:image:alt" content="{og_alt}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="{og_img}">
  <meta name="theme-color" content="#0F3B24">
  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
  <link rel="icon" href="assets/favicon-48.png" sizes="48x48" type="image/png">
  <link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
  <link rel="preload" href="assets/fonts/archivo-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="assets/fonts/newsreader-latin.woff2" as="font" type="font/woff2" crossorigin>
{extra_head}  <link rel="stylesheet" href="assets/css/site.css?v={VER}">
  <script>document.documentElement.classList.add("js");</script>
  <script src="assets/js/site.js?v={VER}" defer></script>
{extra_js}</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <div class="utility" role="region" aria-label="Profiles and email">
    <div class="wrap utility__row">
{chr(10).join("      " + l for l in _profile_links("bar"))}
    </div>
  </div>
  <header class="site-head">
    <div class="wrap site-head__row">
      <a class="brand" href="index.html">Md Sabbir Islam</a>
      <div class="site-head__end">
        <nav class="nav" id="site-nav" aria-label="Main">
{nav}
        </nav>
        <a class="pill head-cta" href="index.html#contact">{icon("envelope")}Email me</a>
        <button class="pill nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Open menu">
          <span class="nav-toggle__label">Menu</span>{icon("menu","i i--menu")}{icon("close","i i--close")}
        </button>
      </div>
    </div>
  </header>

  <main id="main">
{body}
  </main>

  <footer class="site-foot">
    <div class="wrap site-foot__grid">
      <div class="site-foot__id">
        <p class="site-foot__name">Md Sabbir Islam</p>
        <p class="site-foot__tag" data-site="footer_tagline">{FOOTER_TAGLINE}</p>
      </div>
      <nav aria-label="Footer">
        <p class="site-foot__h">Pages</p>
        <ul class="site-foot__list site-foot__list--2">
{foot_nav}
        </ul>
      </nav>
      <div>
        <p class="site-foot__h">Elsewhere</p>
        <ul class="site-foot__list">
{chr(10).join("          <li>" + l + "</li>" for l in ([x for x in _profile_links("foot") if "mailto:" in x] + [x for x in _profile_links("foot") if "mailto:" not in x]))}
        </ul>
      </div>
    </div>
    <div class="wrap site-foot__base">
      <p data-site="footer">{FOOTER_TEXT}</p>
      <a class="site-foot__top" href="#top">Back to top</a>
    </div>
  </footer>
</body>
</html>
'''
def write(f, s):
    with open(os.path.join(OUT, f), "w", encoding="utf-8", newline="\n") as fh: fh.write(s)

def absolutize(html):
    """404.html is served at any missing address (for example /a/b/c), so every link must start at the site root."""
    html = html.replace('href="assets/', 'href="/assets/').replace('src="assets/', 'src="/assets/')
    html = html.replace('href="index.html#', 'href="/#').replace('href="index.html"', 'href="/"')
    for h, _ in NAV:
        html = html.replace(f'href="{h}"', f'href="/{h}"')
    return html

def chips(label, items):
    b = "\n".join(f'        <button class="chip" type="button" data-filter="{k}" aria-pressed="{"true" if i==0 else "false"}">{t}</button>' for i,(k,t) in enumerate(items))
    return f'      <div class="chips" role="toolbar" aria-label="{label}">\n{b}\n      </div>'

LIGHTBOX = f'''    <dialog class="lightbox" aria-labelledby="lb-title">
      <div class="lightbox__bar">
        <p id="lb-title" class="lightbox__title"></p>
        <div class="lightbox__tools">
          <template data-lb-original><a class="icon-btn" target="_blank" rel="noopener" aria-label="Open original image">{icon("arrow")}</a></template>
          <button class="icon-btn" type="button" data-lb-prev aria-label="Previous">{icon("prev")}</button>
          <button class="icon-btn" type="button" data-lb-next aria-label="Next">{icon("next")}</button>
          <button class="icon-btn" type="button" data-lb-close aria-label="Close" autofocus>{icon("close")}</button>
        </div>
      </div>
      <div class="lightbox__view"><img class="lightbox__img" src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" alt=""></div>
      <p class="lightbox__meta"></p>
    </dialog>'''

# ======================= PAGE SHELLS (content comes from content/*.json) =======================
NOSCRIPT = '      <noscript><p class="list-empty">This page needs JavaScript to show its content.</p></noscript>'
def image_dims(path):
    try:
        from PIL import Image
        with Image.open(os.path.join(OUT, str(path).lstrip("/"))) as im: return im.size
    except Exception:
        return (1600, 1200)

def maps_jsonld():
    maps = [m for m in newest_first(content("maps")) if m.get("image")]
    return ld({"@context": "https://schema.org", "@type": "CollectionPage", "name": "GIS maps of Bangladesh by Md Sabbir Islam",
               "url": SITE + "maps.html", "author": AUTHOR,
               "mainEntity": {"@type": "ItemList", "itemListElement": [
                   {"@type": "ListItem", "position": i + 1, "url": SITE + "maps/" + slug(m["title"]) + ".html", "name": m["title"]}
                   for i, m in enumerate(maps)]}})

def gallery_jsonld():
    items = []
    for g in content("gallery"):
        if not g.get("image"): continue
        w, h = image_dims(g["image"])
        items.append({"@type": "ImageObject", "contentUrl": SITE + g["image"].lstrip("/"), "name": g.get("title", ""),
                      "caption": g.get("caption", ""), "width": w, "height": h})
    return ld({"@context": "https://schema.org", "@type": "ImageGallery", "name": "Gallery of Md Sabbir Islam",
               "url": SITE + "gallery.html", "about": AUTHOR, "associatedMedia": items})

def projects_jsonld():
    items = []
    for i, p in enumerate(newest_first(content("projects"))):
        tools = [t.strip() for t in str(p.get("tools") or "").split(",") if t.strip()]
        langs = [t for t in tools if t in ("Python", "R", "JavaScript")]
        items.append({"@type": "ListItem", "position": i + 1, "item": {
            "@type": "SoftwareSourceCode", "name": p.get("title"), "description": p.get("description", ""),
            "codeRepository": p.get("repo"), "author": AUTHOR, "dateCreated": p.get("date") or p.get("year"),
            "keywords": ", ".join(tools), **({"programmingLanguage": langs} if langs else {}), **({"citation": p["paper"]} if str(p.get("paper") or "").startswith("http") else {})}})
    return ld({"@context": "https://schema.org", "@type": "ItemList", "name": "Projects by Md Sabbir Islam", "itemListElement": items})

def research_jsonld():
    kinds = {"journal": "ScholarlyArticle", "conference": "ScholarlyArticle", "poster": "ScholarlyArticle", "thesis": "Thesis"}
    items = []
    for i, r in enumerate(newest_first(content("research"))):
        art = {"@type": kinds.get(str(r.get("type") or "").lower(), "CreativeWork"), "name": r.get("title"),
               "headline": r.get("title"), "contributor" if research_kind(r) == "project" else "author": AUTHOR, "datePublished": went_public(r),
               "creativeWorkStatus": r.get("status", ""), "about": r.get("note", ""), "isPartOf": part_of(r)}
        if r.get("link"): art["url"] = r["link"]
        if str(r.get("title") or "").strip(): art["url"] = SITE + "research/" + research_slug(r) + ".html"
        full = lambda v: v if str(v).startswith("http") else SITE + str(v).lstrip("/")
        if r.get("poster"): art["image"] = full(r["poster"])
        if doi_of(r): art["sameAs"] = "https://doi.org/" + doi_of(r)
        items.append({"@type": "ListItem", "position": i + 1, "item": {k: v for k, v in art.items() if v}})
    return ld({"@context": "https://schema.org", "@type": "ItemList", "name": "Research by Md Sabbir Islam", "itemListElement": items})
FUN_LD = ld({"@context": "https://schema.org", "@type": "WebApplication", "name": "Geography games: Pin the Place and Satellite Detective",
             "url": SITE + "fun.html", "applicationCategory": "GameApplication", "operatingSystem": "Any web browser",
             "description": "Free geography games on real satellite maps: find Bangladesh divisions, districts and upazilas, 167 countries and world wonders, or name famous places seen from space.",
             "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "author": AUTHOR, "inLanguage": "en"})

write("index.html", page("index.html","Md Sabbir Islam | GIS and Remote Sensing Researcher, Bangladesh",
  "Md Sabbir Islam (Sabbir Islam Sojib), GIS and remote sensing researcher at Pabna University of Science and Technology (PUST), Bangladesh. Maps and research.",
  f"""    <section class="band band--hero" aria-labelledby="name">
      <div class="wrap" data-render="hero" aria-busy="true">
{NOSCRIPT}
      </div>
    </section>

    <div class="wrap">
      <dl class="glance" data-render="glance" aria-label="At a glance"></dl>

      <section class="home-sec" aria-labelledby="h-maps">
        <div class="sec-head">
          <h2 class="sec-title" id="h-maps" data-site="home_maps_title">Latest maps</h2>
          <a class="more-link" href="maps.html"><span data-count="maps">See all maps</span></a>
        </div>
        <div class="bento" data-render="home-maps" aria-busy="true"></div>
      </section>

      <section class="split" aria-labelledby="h-research">
        <div class="split__head">
          <h2 class="sec-title" id="h-research" data-site="home_research_title">Recent research</h2>
          <a class="more-link" href="research.html">Read all research</a>
        </div>
        <ol class="cites" data-render="home-research" aria-busy="true"></ol>
      </section>

      <section class="home-sec" aria-labelledby="h-projects">
        <div class="sec-head">
          <h2 class="sec-title" id="h-projects" data-site="home_projects_title">Projects</h2>
          <a class="more-link" href="projects.html">See all projects</a>
        </div>
        <div class="pgrid" data-render="home-projects" aria-busy="true"></div>
      </section>

      <div data-render="about" aria-busy="true"></div>
    </div>

    <section class="contact-sec" id="contact" aria-labelledby="contact-title">
      <div class="wrap" data-render="contact" aria-busy="true"></div>
    </section>

{LIGHTBOX}""", extra_head=person_jsonld()))

write("research.html", page("research.html","GIS and Remote Sensing Research and Publications | Md Sabbir Islam","Research by Md Sabbir Islam: urban tree mapping with UAV and deep learning, traffic congestion in Dhaka, lightning hazard in Bangladesh and air quality.", f"""    <div class="band">
      <div class="wrap">
        <header class="page-head">
          <h1 class="page-head__title" data-site="research_title">Research</h1>
          <p class="page-head__lede" data-site="research_intro">Papers, manuscripts and field work, newest first</p>
        </header>
      </div>
    </div>
    <div class="wrap">
      <div class="publications" data-render="research" aria-busy="true"></div>
      <p class="list-empty" hidden>Nothing here yet.</p>
{NOSCRIPT}
    </div>
{LIGHTBOX}""", extra_head=research_jsonld()))

write("projects.html", page("projects.html","GIS and remote sensing projects on GitHub | Md Sabbir Islam","GIS and remote sensing code on GitHub by Md Sabbir Islam: Earth Engine, Python and deep learning projects on cyclones, heat, water and trees.", f"""    <div class="band">
      <div class="wrap">
        <header class="page-head">
          <h1 class="page-head__title" data-site="projects_title">Projects</h1>
          <p class="page-head__lede" data-site="projects_intro">Projects with open repositories on GitHub, newest first</p>
        </header>
      </div>
    </div>
    <div class="wrap">
      <div class="proj-list" data-render="repos" aria-busy="true"></div>
      <p class="list-empty" hidden>No projects yet.</p>
{NOSCRIPT}
    </div>""", extra_head=projects_jsonld()))

write("maps.html", page("maps.html","GIS Maps of Bangladesh | Md Sabbir Islam","GIS maps of Bangladesh by Md Sabbir Islam: cyclone tracks, floods, sea level rise, tree cover loss, elevation, wind, groundwater and land use.", f"""    <div class="band">
      <div class="wrap wrap--wide">
        <header class="page-head">
          <h1 class="page-head__title" data-site="maps_title">Maps</h1>
          <p class="page-head__lede" data-site="maps_intro">Maps from my research and projects, newest first. Click any map to see it full size.</p>
        </header>
      </div>
    </div>
    <div class="wrap wrap--wide">
      <div class="chips" role="toolbar" aria-label="Filter maps by tag" data-chips hidden></div>
      <div class="project-grid map-wall" data-render="maps" aria-busy="true"></div>
      <p class="list-empty" hidden>No maps with this tag yet.</p>
{NOSCRIPT}
      <section class="block block--more" aria-labelledby="more-work" data-render-wrap="projects-more" hidden>
        <h2 id="more-work" class="block__title">More maps</h2>
        <ul class="more" data-render="projects-more"></ul>
      </section>
    </div>

{LIGHTBOX}""", extra_head=maps_jsonld()))

def gallery_desc():
    """The Gallery's search description, built from the photo events in Pages CMS (newest first), so it never goes stale."""
    events = []
    for g in content("gallery"):
        ev = str(g.get("event") or "").split(",")[0].strip()
        if ev and re.sub(r"[^a-z0-9]+", "", ev.lower()) not in [re.sub(r"[^a-z0-9]+", "", x.lower()) for x in events]: events.append(ev)
    lead, text = "Conference and fieldwork photos of Md Sabbir Islam", ""
    for i in range(len(events), 0, -1):
        text = lead + ": " + ", ".join(events[:i]) + (", and more." if i < len(events) else ".")
        if len(text) <= 158: return text
    return lead + "."
write("gallery.html", page("gallery.html","Conference and Fieldwork Photos | Md Sabbir Islam",_html.escape(gallery_desc()), f"""    <div class="band">
      <div class="wrap">
        <header class="page-head">
          <h1 class="page-head__title" data-site="gallery_title">Gallery</h1>
          <p class="page-head__lede" data-site="gallery_intro">Photos from conferences, fieldwork and community events</p>
        </header>
      </div>
    </div>
    <div class="wrap">
      <div class="gallery gallery--photos" data-render="gallery" aria-busy="true"></div>
      <p class="list-empty" hidden>Photos are on the way.</p>
{NOSCRIPT}
    </div>

{LIGHTBOX}""", extra_head=gallery_jsonld()))

# ======================= FUN (game) =======================
fun = f"""    <div class="band">
      <div class="wrap">
        <header class="page-head page-head--compact">
          <h1 class="page-head__title" data-site="fun_title">Geography games</h1>
          <p class="page-head__lede" data-site="fun_intro">Pin places on a blank satellite map, or name a place seen from space. Play with Bangladesh or the whole world.</p>
        </header>
      </div>
    </div>
    <div class="wrap">
      <div class="gametabs" role="tablist" aria-label="Games">
        <button class="gametab is-on" type="button" role="tab" id="tab-pin" aria-selected="true" aria-controls="game-pin" data-gametab="pin">
          <span class="gametab__icon">{icon("crosshair")}</span><span class="gametab__text"><b>Pin the Place</b><small>Find places on a blank satellite map</small></span>
        </button>
        <button class="gametab" type="button" role="tab" id="tab-detective" aria-selected="false" aria-controls="game-detective" data-gametab="detective" tabindex="-1">
          <span class="gametab__icon">{icon("layers")}</span><span class="gametab__text"><b>Satellite Detective</b><small>Name a place seen from space</small></span>
        </button>
      </div>

      <section id="game-pin" role="tabpanel" aria-labelledby="tab-pin" data-gamebox="pin">
      <div class="game" data-game>
        <div class="game__levels" data-levels></div>

        <aside class="game__panel" aria-live="polite">
          <div class="game__top">
            <ol class="game__dots" data-dots aria-hidden="true"></ol>
            <p class="game__score"><span data-score>0</span> pts</p>
          </div>

          <div class="game__stage" data-stage="ask">
            <p class="game__round" data-round>Round 1 of 5</p>
            <p class="game__ask">Where is <b data-place>…</b>?</p>
            <p class="game__hint" data-hint></p>
            <button class="btn btn--primary game__btn" type="button" data-lock disabled>Lock in guess</button>
            <p class="game__tip game__pointertip">Tap the map to drop a pin. Tap again to move it.</p>
            <p class="game__tip game__keytip">Arrow keys move the map. Enter drops a pin in the center, and Enter again locks it in.</p>
          </div>

          <div class="game__stage" data-stage="result" hidden>
            <p class="game__verdict" data-verdict></p>
            <p class="game__points">+<span data-points>0</span> points</p>
            <p class="game__fact" data-fact></p>
            <button class="btn btn--primary game__btn" type="button" data-next>Next place</button>
          </div>

          <div class="game__stage" data-stage="end" hidden>
            <p class="game__round" data-endlevel></p>
            <p class="game__final"><span data-final>0</span><span class="game__of"> / 5000</span></p>
            <p class="game__rating" data-rating></p>
            <p class="game__best" data-best></p>
            <ol class="game__recap" data-recap></ol>
            <div class="btn-row">
              <button class="btn btn--primary" type="button" data-again>Play again</button>
            </div>
          </div>
        </aside>

        <div class="game__map">
          <div id="game-map" tabindex="0" aria-label="Unlabeled satellite map of Bangladesh. Click or tap to drop a pin. With the keyboard, arrow keys move the map and Enter drops a pin in the center, and Enter again locks it in."></div>
          <p class="game__loading" data-loading>Loading map…</p>
          <div class="game__float" data-float hidden>
            <button class="btn btn--primary" type="button" data-lock-float disabled>Lock in guess</button>
          </div>
        </div>
      </div>
      </section>

      <section id="game-detective" role="tabpanel" aria-labelledby="tab-detective" data-gamebox="detective" hidden>
        <div class="game game--detective" data-detective>
          <div class="game__levels"><div class="regions" role="group" aria-label="Region" data-dregions></div></div>

          <aside class="game__panel" aria-live="polite">
            <div class="game__top">
              <ol class="game__dots" data-ddots aria-hidden="true"></ol>
              <p class="game__score"><span data-dscore>0</span> pts</p>
            </div>

            <div class="game__stage" data-dstage="ask">
              <p class="game__round" data-dround>Round 1 of 5</p>
              <p class="game__ask">Which place is this?</p>
              <p class="game__hint" data-dseen></p>
              <div class="choices" data-dchoices></div>
              <p class="game__tip" data-dtip>This answer is worth <b data-dworth>1,000</b> points. Zooming out shows more, for fewer points.</p>
              <button class="btn game__zoom" type="button" data-dzoom>{icon("expand")}Zoom out</button>
              <p class="game__verdict" data-dverdict></p>
              <p class="game__fact" data-dfact></p>
              <button class="btn btn--primary game__btn" type="button" data-dnext hidden>Next place</button>
            </div>

            <div class="game__stage" data-dstage="end" hidden>
              <p class="game__round" data-dendlevel></p>
              <p class="game__final"><span data-dfinal>0</span><span class="game__of"> / 5000</span></p>
              <p class="game__rating" data-drating></p>
              <p class="game__best" data-dbest></p>
              <ol class="game__recap" data-drecap></ol>
              <div class="btn-row">
                <button class="btn btn--primary" type="button" data-dagain>Play again</button>
              </div>
            </div>
          </aside>

          <div class="game__map">
            <div id="detective-map" role="img" aria-label="Satellite view of the place to name"></div>
            <p class="game__loading" data-dloading>Loading…</p>
          </div>
        </div>
      </section>

      <section class="howto" aria-labelledby="howto-title">
        <div class="howto__intro">
          <h2 class="sec-title" id="howto-title" data-site="fun_howto_title">How to play</h2>
          <p data-site="fun_howto">Pick a game and a region, Bangladesh or the whole world. In Pin the Place, tap the map to drop a pin and lock in your guess: a pin inside the right area, or right on the landmark, scores 1,000 points, and the further away it lands, the fewer points you get. In Satellite Detective, name the place you see from above; zooming out helps, but lowers the points (1,000, 600 or 300). Bangladesh covers 8 divisions, 64 districts, 544 upazilas and city thanas, and famous landmarks; World covers 167 countries and famous places.</p>
        </div>
        <h3 class="howto__sub" data-site="fun_places_title">Landmarks in the games</h3>
        <div class="howto__lists">
          <div><p class="howto__list-title">Bangladesh</p><ul class="namelist" data-render="places" aria-busy="true"></ul></div>
          <div><p class="howto__list-title">World</p><ul class="namelist" data-render="world-places" aria-busy="true"></ul></div>
        </div>
        <p class="howto__credit">Boundaries: geoBoundaries (BBS and OCHA, CC BY 3.0 IGO) and Natural Earth (public domain). Imagery: Esri World Imagery, with Sentinel-2 cloudless by EOX as a fallback.</p>
      </section>
    </div>"""
write("fun.html", page("fun.html","Geography games: Pin the Place, Satellite Detective | Md Sabbir Islam","Free geography games on real satellite maps: find Bangladesh districts, 167 countries and world wonders, or name famous places seen from space.", fun,
    extra_head=f'  <link rel="stylesheet" href="assets/vendor/leaflet/leaflet.css">\n' + FUN_LD,
    extra_js=f'  <script src="assets/vendor/leaflet/leaflet.js" defer></script>\n  <script src="assets/js/game.js?v={VER}" defer></script>\n  <script src="assets/js/detective.js?v={VER}" defer></script>\n'))

# ======================= 404 (GitHub Pages serves it for any missing address) =======================
nf = page("404.html", "Page not found | Md Sabbir Islam", "This page does not exist. Go to the home page of Md Sabbir Islam.", f"""    <section class="band band--hero band--404" aria-labelledby="nf-title">
      <div class="wrap">
        <div class="notfound">
          <p class="notfound__code mono">404</p>
          <h1 class="notfound__title" id="nf-title" data-site="notfound_title">This page is off the map</h1>
          <p class="notfound__text" data-site="notfound_text">The page you are looking for does not exist or has moved</p>
          <div class="hero__actions">
            <a class="pill" href="index.html">Go to the home page</a>
            <a class="btn btn--ghost" href="maps.html">See all maps</a>
          </div>
        </div>
      </div>
    </section>""")
nf = nf.replace('<meta name="description"', '<meta name="robots" content="noindex">\n  <meta name="description"', 1)
nf = re.sub(r'\n  <(?:link rel="canonical"|meta property="og:url")[^>]*>', "", nf)   # a missing page is not the home page
write("404.html", absolutize(nf))

# ======================= Image sizes, so pages reserve space before images load =======================
def image_sizes():
    from PIL import Image
    sizes = {}
    root = os.path.join(OUT, "assets", "img")
    for dirpath, _, files in os.walk(root):
        for f in files:
            if f.lower().rsplit(".", 1)[-1] in ("webp", "jpg", "jpeg", "png"):
                full = os.path.join(dirpath, f)
                try:
                    with Image.open(full) as im: sizes[os.path.relpath(full, OUT).replace(os.sep, "/")] = list(im.size)
                except Exception:
                    pass
    return dict(sorted(sizes.items()))
os.makedirs(os.path.join(OUT, "assets", "data"), exist_ok=True)
write("assets/data/image-sizes.json", json.dumps(image_sizes(), indent=0) + "\n")

# ======================= One page per map (maps/<slug>.html), for search engines and sharing =======================
LABELS = {"data source": "Data", "data sources": "Data", "data": "Data", "source": "Data", "method": "Method", "methods": "Method", "tools": "Tools", "tool": "Tools", "software": "Tools"}
def tidy_desc(text):
    """The description as tidy sentences: "Story. Data: X. Method: Y. Tools: Z." (matches tidyDesc() in site.js)"""
    story, facts = split_desc(text)
    story = story.rstrip(" .;,")
    return " ".join(([story + "."] if story else []) + [f"{k}: {v.rstrip(' .;,')}." for k, v in facts])
COPY_WIDTHS = (640, 1080)   # smaller copies made by .github/scripts/make-thumbs.py (same list as COPIES in site.js)
def small_srcset(img, width, sizes):
    """srcset offering the smaller copies (name.w640.webp, name.w1080.webp) that exist, plus the original."""
    key = img.lstrip("/")
    if not re.search(r"\.(webp|jpe?g|png)$", key, flags=re.I): return ""
    parts = []
    for cw in COPY_WIDTHS:
        copy = re.sub(r"\.(webp|jpe?g|png)$", f".w{cw}.webp", key, flags=re.I)
        if cw < width and os.path.exists(os.path.join(OUT, copy)): parts.append(f"/{_html.escape(copy, quote=True)} {cw}w")
    if not parts: return ""
    return f' srcset="{", ".join(parts)}, /{_html.escape(key, quote=True)} {width}w" sizes="{sizes}"'
def fit_sizes(w, h, vw, px, box):
    """sizes for an image shown whole inside a box of the given shape (same rule as fitSizes() in site.js):
    a tall map in a wide box shows narrower than the box, so it needs a smaller file."""
    k = min(1, (w / h) / box) if w and h else 1
    return f"(max-width: 820px) {max(24, round(vw * k))}vw, {max(160, round(px * k))}px"
def split_desc(text):
    """Split a map description into its story and labelled facts (Data, Method, Tools), as typed in Pages CMS."""
    text = str(text or "").strip()
    pat = re.compile(r"(?:^|(?<=[\n.;])\s*)(" + "|".join(sorted(map(re.escape, LABELS), key=len, reverse=True)) + r")\s*:\s*", re.I)
    parts = pat.split(text)
    story = " ".join(parts[0].split()).strip()
    facts = []
    for i in range(1, len(parts) - 1, 2):
        val = " ".join(parts[i + 1].split()).strip().rstrip(".").strip()
        if val: facts.append((LABELS[parts[i].lower()], val[0].upper() + val[1:]))
    return story, facts
def map_pages():
    maps = [m for m in newest_first(content("maps")) if m.get("image")]
    os.makedirs(os.path.join(OUT, "maps"), exist_ok=True)
    made, by_image = {}, {}   # page file -> title, map image -> page file
    for m in maps:
        name = slug(m["title"])
        if not name or name + ".html" in made:   # site.js links by the same rule, so a clash cannot be renamed here
            print(f'WARNING: map "{m["title"]}" gets the page name "maps/{name}.html", which is empty or used by another map. Give it a different title.')
        made[name + ".html"] = m["title"]
        img = "/" + m["image"].lstrip("/"); w, h = image_dims(img)
        by_image.setdefault(img, name + ".html")
        tags = [str(t).strip() for t in (m.get("tags") or []) if str(t or "").strip()]
        alt = m.get("image_alt") or f'{m["title"]}, map by Md Sabbir Islam'
        if "Sabbir" not in alt: alt = alt.rstrip(". ") + ". Map by Md Sabbir Islam."   # full name in every map's image description
        # Google shows about 60 characters; very long map titles go without the name (Google adds the site name itself)
        ptitle = (f"{m['title']} | Map by Md Sabbir Islam" if len(m["title"]) <= 38
                  else f"{m['title']} | Md Sabbir Islam" if len(m["title"]) <= 46 else m["title"])
        story, facts = split_desc(m.get("description"))
        about = " ".join(str(m.get("about") or "").split())
        # the facts already have their own list below the map, so the band never repeats them
        lead = story or about or f'{m["title"]}, a map by Md Sabbir Islam.'
        # in search results: what the map shows, with its title and data when they fit
        who = f"Map by {OWNER}" + ("." if "Bangladesh" in f'{m["title"]} {story or about}' else ", Bangladesh.")
        text = shorten(story or about, SEARCH_LEN - len(who) - 1)
        if len(f'{m["title"]}. {text} {who}') <= SEARCH_LEN: text = f'{m["title"]}. {text}'.strip()
        for k, v in facts:
            if k == "Data" and len(f"{text} {k}: {v}. {who}") <= SEARCH_LEN: text += f" {k}: {v}."
        desc = f"{text} {who}"
        same = [o for o in maps if o is not m and set(str(t).strip() for t in (o.get("tags") or [])) & set(tags)]
        others = (same + [o for o in maps if o is not m and o not in same])[:4]
        rows = [("Made by", "Md Sabbir Islam"), ("Year", str(m.get("year") or "")), ("Topic", ", ".join(tags))] + facts
        facts_html = "".join(f"<div><dt>{_html.escape(k)}</dt><dd>{_html.escape(v)}</dd></div>" for k, v in rows if v)
        about_html = f'<p class="mapabout__text">{_html.escape(about)}</p>' if about and about != lead else ""
        cards = "".join(
            f'<article class="pcard"><div class="mat pcard__media" aria-hidden="true"><img src="/{o["image"].lstrip("/")}" width="{ow}" height="{oh}"{small_srcset(o["image"], ow, fit_sizes(ow, oh, 92, 480, 16 / 9))} alt="" loading="lazy"></div>'
            f'<div class="pcard__top"><h3 class="pcard__title"><a href="/maps/{slug(o["title"])}.html">{_html.escape(o["title"])}</a></h3>'
            f'<span class="shot__year">{_html.escape(str(o.get("year") or ""))}</span></div>'
            + (f'<p class="pcard__text">{_html.escape(clip(split_desc(o.get("description", ""))[0], 140))}</p>' if split_desc(o.get("description", ""))[0] else "") + "</article>"
            for o in others for ow, oh in [image_dims("/" + o["image"].lstrip("/"))])
        data = {"@context": "https://schema.org", "@type": "Map", "name": m["title"], "description": " ".join(filter(None, [lead, about if about != lead else ""] + [f"{k}: {v}." for k, v in facts])),
                "url": SITE + "maps/" + name + ".html", "author": AUTHOR, "creator": AUTHOR,
                "dateCreated": m.get("date") or str(m.get("year") or ""), "datePublished": m.get("date") or str(m.get("year") or ""),
                "keywords": ", ".join(tags), "inLanguage": "en", "isPartOf": {"@type": "CollectionPage", "url": SITE + "maps.html"},
                "image": {"@type": "ImageObject", "contentUrl": SITE + img.lstrip("/"), "width": w, "height": h,
                          "caption": alt, "creator": AUTHOR, "creditText": "Md Sabbir Islam",
                          "copyrightNotice": "Md Sabbir Islam", "acquireLicensePage": SITE + "#contact"}}
        # Optional story map or interactive version (Pages CMS: link, link_label); only web addresses
        link = str(m.get("link") or "").strip()
        link = link if re.match(r"^https?://", link, re.I) else ""
        link_label = str(m.get("link_label") or "").strip() or "Open the interactive map"
        link_btn = (f'<a class="btn" href="{_html.escape(link, quote=True)}" target="_blank" rel="noopener">{_html.escape(link_label)}{ARROW}</a>' if link else "")
        if link: data["subjectOf"] = {"@type": "CreativeWork", "name": link_label.replace("Open the ", "").capitalize(), "url": link}
        crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": "Maps", "item": SITE + "maps.html"},
            {"@type": "ListItem", "position": 3, "name": m["title"], "item": SITE + "maps/" + name + ".html"}]}
        body = f"""    <div class="band">
      <div class="wrap">
        <header class="page-head page-head--compact">
          <h1 class="page-head__title">{_html.escape(m["title"])}</h1>
          <p class="page-head__lede">{_html.escape(lead)}</p>
        </header>
      </div>
    </div>
    <div class="wrap">
      <figure class="shot mapdetail">
        <button class="mat shot__btn" type="button" data-lightbox="m0" aria-label="View full size: {_html.escape(m["title"])}">
          <img src="{img}" width="{w}" height="{h}"{small_srcset(img, w, "(max-width: 820px) 92vw, 1100px")} style="aspect-ratio: {w} / {h}; width: min(100%, {w}px, calc(82vh * {w} / {h}))" fetchpriority="high" alt="{_html.escape(alt)}">
          <span class="shot__zoom" aria-hidden="true">{icon("expand")}View full size</span>
        </button>
        <figcaption hidden>
          <span class="shot__title">{_html.escape(m["title"])}</span>
          <span class="shot__meta">{_html.escape(lead)}</span>
        </figcaption>
      </figure>
      <p class="btn-row mapdetail__actions"><a class="pill" href="{img}" target="_blank" rel="noopener">Open the full image{ARROW}</a>{link_btn}</p>

      <section class="mapabout" aria-labelledby="about-map">
        <h2 class="sec-title" id="about-map">About this map</h2>
        {about_html}
        <dl class="mapfacts">{facts_html}</dl>
        {f'<p class="mapabout__use">{_html.escape(AUTHOR_LINE)}. <a href="index.html">See the profile</a></p>' if AUTHOR_LINE else ""}
        <p class="mapabout__use">Using this map: please credit Md Sabbir Islam and link to this page. For a full-resolution copy or permission to reuse it, <a href="/#contact">email me</a>.</p>
      </section>

      <section class="home-sec" aria-labelledby="more-maps">
        <div class="sec-head"><h2 class="sec-title" id="more-maps">More maps</h2><a class="more-link" href="maps.html">See all maps</a></div>
        <div class="pgrid">{cards}</div>
      </section>
    </div>

{LIGHTBOX}"""
        html = page("maps/" + name + ".html", _html.escape(ptitle, quote=True), _html.escape(desc, quote=True), body,
                    extra_head=ld(data) + ld(crumbs), og=(SITE + img.lstrip("/"), w, h, _html.escape(alt, quote=True)))
        write("maps/" + name + ".html", absolutize(html))
    def find_new(base, old):   # a map keeps its image when its title changes
        m = re.search(r'<img src="([^"]+)"[^>]*fetchpriority="high"', old)
        return by_image.get(_html.unescape(m[1]), "") if m else ""
    # the folder hides the short address /maps, which Google knew before the folder existed; the same goes for /research
    tidy_folder("maps", made, find_new, "maps.html", "GIS maps of Bangladesh")
    return maps
MAP_PAGES = map_pages()

# ======================= One page per paper or poster that has an abstract =======================
def research_pages():
    items = [r for r in newest_first(content("research")) if str(r.get("title") or "").strip()]   # every item gets a page
    os.makedirs(os.path.join(OUT, "research"), exist_ok=True)
    made, pdfs, named = {}, set(), []   # page file -> title, PDF files, (item, page file)
    full = lambda v: v if str(v).startswith("http") else SITE + str(v).lstrip("/")
    e = lambda v: _html.escape(str(v), quote=True)
    for r in items:
        name = research_slug(r)
        if not name or name + ".html" in made:
            print(f'WARNING: research item "{r.get("title")}" gets the page name "research/{name}.html", which is empty or used by another item.')
        made[name + ".html"] = str(r["title"]).strip()
        named.append((r, name + ".html"))
        url = SITE + "research/" + name + ".html"
        title, venue = str(r.get("title") or "").strip(), str(r.get("venue") or "").strip()
        year, status = str(r.get("year") or "").strip(), str(r.get("status") or "").strip()
        conf = venue.split(", ")[0] if venue else ""
        rtype = str(r.get("type") or "").lower()
        kind = research_kind(r)
        abstract = " ".join(str(r.get("abstract") or "").split())
        note = " ".join(str(r.get("note") or "").split())
        keywords = [k.strip() for k in re.split(r"[;,]", str(r.get("keywords") or "")) if k.strip()]
        authors = str(r.get("authors") or "").strip()
        names = split_authors(authors)
        bold = lambda t: e(t).replace(e(OWNER_CITE), f"<b>{e(OWNER_CITE)}</b>")
        doi = doi_of(r); doi_url = "https://doi.org/" + doi if doi else ""   # a citation ends with the DOI
        cite_plain = " ".join(filter(None, [authors, f"({year})." if year else "", title.rstrip(".") + ".", (venue.rstrip(".") + ".") if venue else "", doi_url]))
        cite_html = " ".join(filter(None, [bold(authors), f"({e(year)})." if year else "", e(title.rstrip(".")) + ".", f"<i>{e(venue.rstrip('.'))}</i>." if venue else "",
                                           f'<a href="{e(doi_url)}" target="_blank" rel="noopener">https://doi.org/<wbr>{e(doi).replace("/", "/<wbr>", 1)}</a>' if doi else ""]))   # on phones it breaks after a slash
        if rtype == "conference" and conf: lede = f"{status or 'Presented'} at {conf}, {nice_date(r)}"
        elif rtype == "journal" and venue:
            v = venue[0].lower() + venue[1:] if venue.lower().startswith("submitted") else venue
            lede = f"{status}: {v}" if status else venue
        else: lede = ", ".join(filter(None, [venue, nice_date(r)]))
        lede_html = re.sub(r"(\([^()]{1,24}\))", r'<span class="nowrap">\1</span>', e(lede))   # keep "(ICPS-2026)" on one line
        poster, pdf, link = str(r.get("poster") or ""), str(r.get("pdf") or ""), str(r.get("link") or "").strip()
        # Google Scholar reads a PDF only from the folder of its page, and only up to 5 MB, so a copy sits beside the page
        upload = os.path.join(OUT, unquote(pdf).lstrip("/"))
        if pdf and not re.match(r"^https?://", pdf, re.I) and os.path.isfile(upload):
            if os.path.getsize(upload) > 5_000_000: print(f"WARNING: {pdf} is {os.path.getsize(upload) / 1e6:.1f} MB. Google Scholar only reads PDF files up to 5 MB.")
            pdf = "research/" + name + ".pdf"; beside = os.path.join(OUT, pdf); pdfs.add(name + ".pdf")
            if not os.path.isfile(beside) or not filecmp.cmp(upload, beside, shallow=False): shutil.copyfile(upload, beside)
        side = ""
        if poster:
            pimg = "/" + poster.lstrip("/"); pw, ph = image_dims(pimg)
            side += f"""
        <figure class="shot paper__poster">
          <button class="mat shot__btn" type="button" data-lightbox="p0" aria-label="View full size: the {kind}">
            <img src="{e(pimg)}" width="{pw}" height="{ph}"{small_srcset(pimg, pw, "(max-width: 820px) 92vw, 320px")} alt="{e(kind.capitalize() + ': ' + title)}">
            <span class="shot__zoom" aria-hidden="true">{icon("expand")}View full size</span>
          </button>
          <figcaption hidden><span class="shot__title">{e(title)}</span><span class="shot__meta">{e(venue)}</span></figcaption>
        </figure>"""
        btns = ""
        if pdf: btns += f'<a class="pill" href="/{e(pdf.lstrip("/"))}" target="_blank" rel="noopener">Open PDF{ARROW}</a><a class="btn" href="/{e(pdf.lstrip("/"))}" download>Download PDF</a>'
        if re.match(r"^https?://", link, re.I): btns += f'<a class="btn" href="{e(link)}" target="_blank" rel="noopener">Read the paper{ARROW}</a>'
        for p in content("projects"):   # the project whose Link to the paper is this paper
            if link and str(p.get("paper") or "").strip() == link and p.get("repo"): btns += f'<a class="btn" href="{e(p["repo"])}" target="_blank" rel="noopener">View the code{ARROW}</a>'
        if btns: side += f'\n        <p class="btn-row paper__actions">{btns}</p>'
        abs_pdf = str(r.get("abstract_pdf") or "").strip()
        if abs_pdf: side += f'\n        <p class="paper__more"><a class="link" href="/{e(abs_pdf.lstrip("/"))}" target="_blank" rel="noopener">Abstract book page (PDF){ARROW}</a></p>'
        about = (f'''
        <section aria-labelledby="abstract">
          <h2 class="sec-title" id="abstract">Abstract</h2>
          <p class="paper__abstract">{e(abstract)}</p>{{kw}}
        </section>''' if abstract else f'''
        <section aria-labelledby="summary">
          <h2 class="sec-title" id="summary">{"Role" if kind == "project" else "Summary"}</h2>
          <p class="paper__abstract">{e(note)}</p>{{kw}}
        </section>''' if note else "{kw}")
        kw_html = f'\n          <p class="paper__keywords"><span class="paper__label">Keywords</span>{e("; ".join(keywords))}</p>' if keywords else ""
        about = about.replace("{kw}", kw_html)
        aside = f'''
      <aside class="paper__side" aria-label="Poster and files">{side}
      </aside>''' if side else ""
        copy = (f'<button class="copy" type="button" data-copy="{e(cite_plain)}" aria-label="Copy the citation">'
                f'{icon("copy", "i i--copy")}{icon("check", "i i--check")}<span class="copy__label">Copy</span></button>')
        cite_sec = "" if kind == "project" else f'''
        <section aria-labelledby="cite">
          <h2 class="sec-title" id="cite">Cite this {kind}</h2>
          <div class="paper__cite"><p>{cite_html}</p>{copy}</div>
        </section>'''
        by_sec = f'''
        <section aria-labelledby="author">
          <h2 class="sec-title" id="author">About {OWNER}</h2>
          <p class="paper__by">{e(AUTHOR_LINE)}. <a href="index.html">See the profile</a></p>
        </section>''' if AUTHOR_LINE else ""
        # three other items, those about the same subject first, so readers and search engines find related work
        subject = lambda t: {w for w in re.findall(r"[a-z]{4,}", str(t).lower()) if w not in ("with", "using", "from", "analysis", "techniques", "bangladesh")}
        others = sorted((o for o in items if o is not r), key=lambda o: -len(subject(o["title"]) & subject(title)))[:3]
        more = "".join(f'''
          <li class="cite"><p class="cite__meta"><span class="num">{e(o.get("year") or "")}</span>{f"<span>{e(o['status'])}</span>" if o.get("status") else ""}</p>
            <p class="cite__title"><a href="/research/{research_slug(o)}.html">{e(o["title"])}</a></p>
            <p class="cite__venue">{e(o.get("venue") or "")}</p></li>''' for o in others)
        body = f"""    <div class="band">
      <div class="wrap">
        <header class="page-head page-head--compact page-head--paper">
          <h1 class="page-head__title">{e(title)}</h1>
          <p class="page-head__lede">{lede_html}</p>
        </header>
      </div>
    </div>
    <div class="wrap paper{"" if side else " paper--solo"}">
      <div class="paper__text">
        <p class="paper__authors">{bold(authors)}</p>{about}{cite_sec}{by_sec}
      </div>{aside}
    </div>
    <div class="wrap">
      <section class="home-sec" aria-labelledby="more-research">
        <div class="sec-head"><h2 class="sec-title" id="more-research">More research</h2><a class="more-link" href="research.html">See all research</a></div>
        <ol class="cites">{more}
        </ol>
      </section>
    </div>

{LIGHTBOX}"""
        # Google Scholar reads these citation_ tags; it lists only items whose abstract or full text is on the page
        metas = ([("citation_title", title)] + [("citation_author", OWNER if n == OWNER_CITE else n) for n in names]) if abstract else []
        if abstract:
            metas.append(("citation_publication_date", str(r.get("date") or year).replace("-", "/")))
            if rtype == "conference" and conf: metas.append(("citation_conference_title", conf))
            if rtype == "journal":
                journal, volume, article = journal_parts(venue)
                metas += [("citation_journal_title", journal), ("citation_volume", volume), ("citation_firstpage", article)]
                if not r.get("date") and "-" in went_public(r): metas.append(("citation_online_date", went_public(r).replace("-", "/")))
            metas.append(("citation_doi", doi))
            if pdf: metas.append(("citation_pdf_url", full(pdf)))
            metas += [("citation_abstract_html_url", url), ("citation_language", "en")]
            if keywords: metas.append(("citation_keywords", "; ".join(keywords)))
        head = "".join(f'  <meta name="{k}" content="{e(v)}">\n' for k, v in metas if v)
        art = {"@context": "https://schema.org", "@type": {"thesis": "Thesis", "field": "CreativeWork", "other": "CreativeWork"}.get(rtype, "ScholarlyArticle"),
               "headline": title, "name": title, "abstract": abstract, "description": note or " ".join(str(r.get("google_description") or "").split()),
               "contributor" if kind == "project" else "author": [AUTHOR if n == OWNER_CITE else {"@type": "Person", "name": n} for n in names] or AUTHOR,
               "datePublished": went_public(r), "inLanguage": "en", "url": url, "creativeWorkStatus": status,
               "isPartOf": part_of(r), "keywords": "; ".join(keywords)}
        if rtype == "journal" and journal_parts(venue)[2]: art["pageStart"] = journal_parts(venue)[2]
        if doi: art["identifier"] = {"@type": "PropertyValue", "propertyID": "DOI", "value": doi}
        if pdf: art["isAccessibleForFree"] = True
        if poster: art["image"] = full(poster)
        if pdf: art["encoding"] = {"@type": "MediaObject", "contentUrl": full(pdf), "encodingFormat": "application/pdf"}
        if re.match(r"^https?://", link, re.I): art["sameAs"] = link   # the paper at the publisher (DOI)
        crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": "Research", "item": SITE + "research.html"},
            {"@type": "ListItem", "position": 3, "name": title, "item": url}]}
        ptitle = short_title(r)   # the title in search results and link previews (the page itself shows the full title)
        if sum(1 for o in items if short_title(o) == ptitle) > 1:   # the same talk at two events: name the event
            tag = re.search(r"\(([^()]{2,24})\)", venue)
            ptitle += f" ({tag.group(1) if tag else year})"
        ptitle += " | Md Sabbir Islam"
        desc = research_text(r)
        og = (full(poster), *image_dims("/" + poster.lstrip("/")), e(kind.capitalize() + ": " + title)) if poster else None
        html = page("research/" + name + ".html", e(ptitle), e(desc), body,
                    extra_head=head + ld({k: v for k, v in art.items() if v}) + ld(crumbs), og=og)
        write("research/" + name + ".html", absolutize(html))
    for old in glob.glob(os.path.join(OUT, "research", "*.pdf")):
        if os.path.basename(old) not in pdfs: os.remove(old)
    words = lambda t: set(re.findall(r"\w+", str(t).lower()))
    def find_new(base, old):
        """The page an item moved to: only its year changed, or it has the same paper link or poster, or most of the same title."""
        stem = lambda f: re.sub(r"(-\d{4})?\.html$", "", f)
        for r, f in named:
            if stem(f) == stem(base): return f
        for r, f in named:
            if any(str(r.get(k) or "").strip() and e(str(r[k]).strip()) in old for k in ("link", "poster")): return f
        m = re.search(r'<h1 class="page-head__title">(.*?)</h1>', old, re.S); was = words(_html.unescape(m[1])) if m else set()
        score = lambda t: len(was & words(t)) / max(len(was | words(t)), 1)
        best = max(named, key=lambda x: score(x[0]["title"]), default=None)
        return best[1] if best and score(best[0]["title"]) >= 0.5 else ""
    tidy_folder("research", made, find_new, "research.html", "Research and publications")
    return items
RESEARCH_PAGES = research_pages()

# ======================= Sitemap and robots.txt for search engines =======================
today = datetime.date.today().isoformat()
def images_for(h):
    """Map and project images listed per page, so they can show up in Google Images."""
    items = {"maps.html": content("maps"), "projects.html": content("projects"), "index.html": content("maps")[:0]}.get(h, [])
    if h == "gallery.html": items = content("gallery")
    if h == "research.html": items = [{"image": r.get("poster")} for r in content("research") if r.get("poster") and not str(r["poster"]).startswith("http")]
    out = []
    for it in items:
        img = str(it.get("image") or "").lstrip("/")
        if img: out.append(f"    <image:image><image:loc>{_html.escape(SITE + img)}</image:loc></image:image>")
    return ("\n" + "\n".join(out) + "\n  ") if out else ""
GEN = ".impeccable/build-pages.py"
GEN_DATE = changed(GEN)
PAGE_SOURCES = {"index.html": ["content"], "research.html": ["content/research.json"], "projects.html": ["content/projects.json"],
                "maps.html": ["content/maps.json"], "gallery.html": ["content/gallery.json"], "fun.html": ["content/places.json", "content/world-places.json"]}
def map_date(m):
    d = str(m.get("date") or "")
    d = d if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) else changed("content/maps.json")
    return max(d, GEN_DATE)   # a page also changes when its template changes
urls = "\n".join(f"  <url><loc>{SITE if h == 'index.html' else SITE + h}</loc><lastmod>{changed(*PAGE_SOURCES.get(h, ['content']), GEN)}</lastmod>{images_for(h)}</url>" for h, _ in NAV)
urls += "".join(f"\n  <url><loc>{SITE}maps/{slug(m['title'])}.html</loc><lastmod>{map_date(m)}</lastmod>\n    <image:image><image:loc>{_html.escape(SITE + m['image'].lstrip('/'))}</image:loc></image:image>\n  </url>" for m in MAP_PAGES)
urls += "".join(f"\n  <url><loc>{SITE}research/{research_slug(r)}.html</loc><lastmod>{max(changed('content/research.json'), GEN_DATE)}</lastmod>"
                + (f"\n    <image:image><image:loc>{_html.escape(SITE + str(r['poster']).lstrip('/'))}</image:loc></image:image>" if r.get("poster") else "") + "\n  </url>" for r in RESEARCH_PAGES)
write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n{urls}\n</urlset>\n')
# llms.txt: a plain summary of the site for AI search tools (ChatGPT, Perplexity, Google AI Overviews)
def llms_txt():
    lines = ["# Md Sabbir Islam", "",
             f"> {AUTHOR_LINE}. Maps trees, floods, cyclones and land use from drone and satellite imagery.", "",
             "Also known as Sabbir Islam Sojib; papers print the name as Md. Sabbir Islam or Islam, M.S.", "",
             "## Education and experience", ""]
    p = content("profile"); one = lambda v: " ".join(str(v or "").split())
    lines += [f"- {one(x.get('title'))} ({one(x.get('when'))}): {one(x.get('detail'))}" for x in p.get("experience", [])]
    lines += ["", "## Awards", ""] + [f"- {one(a.get('text'))} ({one(a.get('year'))})" for a in p.get("awards", [])]
    lines += ["", "## Skills and interests", ""] + [f"- {one(s.get('group'))}: {one(s.get('items'))}" for s in p.get("skills", [])]
    lines += ["- Research interests: " + ", ".join(one(i) for i in p.get("interests", [])), "", "## Pages", ""]
    for h, name in NAV:
        lines.append(f"- [{name}]({SITE if h == 'index.html' else SITE + h})")
    lines += ["", "## Maps", ""]
    for m in MAP_PAGES:
        lines.append(f"- [{m['title']}]({SITE}maps/{slug(m['title'])}.html): " + tidy_desc(m.get("description", "")))
    lines += ["", "## Research", ""]
    for r in newest_first(content("research")):
        page_url = f"{SITE}research/{research_slug(r)}.html" if str(r.get("title") or "").strip() else ""
        facts = [str(r.get(k) or "").strip().rstrip(".") for k in ("status", "venue", "year")]
        lines.append((f"- [{r.get('title')}]({page_url})" if page_url else f"- {r.get('title')}") + ": " + ", ".join(filter(None, facts)) + "."
                     + (f" https://doi.org/{doi_of(r)}" if doi_of(r) else "") + (f" Abstract: {one(r['abstract'])}" if r.get("abstract") else ""))
    lines += ["", "## Projects (code on GitHub)", ""] + [f"- [{one(x.get('title'))}]({one(x.get('repo'))}): {one(x.get('description'))}" for x in newest_first(content("projects"))]
    lines += ["", "## Contact", ""] + ([f"- Email: {EMAIL}"] if EMAIL else []) + ([f"- ORCID: {ORCID}"] if ORCID else []) + [""]
    return "\n".join(lines)
write("llms.txt", llms_txt())
# The same pages as a plain list: Google also accepts a .txt sitemap (a backup when the XML one is slow to be read)
write("sitemap.txt", "\n".join([SITE if h == "index.html" else SITE + h for h, _ in NAV] + [f"{SITE}maps/{slug(m['title'])}.html" for m in MAP_PAGES] + [f"{SITE}research/{research_slug(r)}.html" for r in RESEARCH_PAGES]) + "\n")
write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n")
print("pages written")
