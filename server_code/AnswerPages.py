"""Pages for search engines and people without JavaScript: /answers, /answers/<slug>, /answers-sitemap.xml, and the
"what changed" feed as RSS (/changes.xml) and JSON Feed (/changes.json).

The app itself lives behind #addresses, which search engines skip. These pages carry the same answers (KB.ANSWERS in
theme/assets/jb-kb.js, copied to kb_data.py by tools/build_kb.py) as plain HTML with canonical addresses, sources with
the day they were read, and links into the app. Nothing is sent by email: people follow the feed.
"""
import datetime as dt
import html
import json
import re
from email.utils import format_datetime

import anvil
import anvil.server

from .kb_data import KB

SITE = "https://jevbuddy.yourupskill.com"
E = html.escape
ANSWERS = {a["slug"]: a for a in KB["ANSWERS"]}
KINDS = {"breaks": "Can break your code", "check": "Check this", "new": "New"}
INDEPENDENT = "An independent guide by Arkvital. Not made or approved by TypeSafe or OpenRouter."
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def day(iso):
    y, m, d = (int(x) for x in iso.split("-"))
    return "%d %s %d" % (d, MONTHS[m - 1], y)


CSS = """
:root{--bg:#fff;--soft:#f4f4f4;--ink:#111;--muted:#4b5058;--line:#d6d6d6;--red:#e30613;--on:#fff;color-scheme:light}
@media (prefers-color-scheme:dark){:root{--bg:#0e0e0e;--soft:#1c1c1c;--ink:#f2f2f2;--muted:#b4b4b4;--line:#333;--red:#ff4747;--on:#111;color-scheme:dark}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:400 1.06rem/1.6 Archivo,"Helvetica Neue",Helvetica,Arial,sans-serif}
a{color:var(--red);text-underline-offset:.2em}:focus-visible{outline:3px solid var(--red);outline-offset:2px}
.wrap{max-width:1080px;margin:0 auto;padding:0 20px}
.top{display:flex;gap:20px;flex-wrap:wrap;align-items:center;border-bottom:2px solid var(--ink);padding:14px 0}
.top a{color:var(--ink);text-decoration:none;font-weight:600;padding:8px 0}.top .brand{font-weight:800;font-size:1.15rem;margin-right:auto}.top b{color:var(--red)}
.top a:hover{text-decoration:underline}
h1{font-size:clamp(2rem,5.4vw,3.5rem);line-height:1.04;letter-spacing:-.03em;margin:28px 0 18px;max-width:20ch;text-wrap:balance}
h2{font-size:1.3rem;letter-spacing:-.01em;margin:0 0 12px}p,li{max-width:66ch;text-wrap:pretty}
.crumbs{margin:26px 0 0;color:var(--muted);font-size:.95rem}.crumbs a{color:var(--muted)}
.short{font-size:1.3rem;line-height:1.45;border-left:8px solid var(--red);padding-left:20px;margin:0 0 30px;max-width:46ch}
.row{display:grid;grid-template-columns:minmax(0,1fr);gap:8px 40px;border-top:1px solid var(--line);padding:24px 0}
@media(min-width:820px){.row{grid-template-columns:230px minmax(0,1fr)}}
.row>*{min-width:0}.row>div>:first-child{margin-top:0}
pre{background:var(--soft);padding:16px;overflow-x:auto;font:.88rem/1.55 "IBM Plex Mono",ui-monospace,Consolas,monospace}
code{font-family:"IBM Plex Mono",ui-monospace,Consolas,monospace;font-size:.92em;overflow-wrap:anywhere}pre code{font-size:1em;overflow-wrap:normal}
ul{padding-left:1.15em}.plain{list-style:none;padding:0;margin:0}.plain li{padding:12px 0;border-bottom:1px solid var(--line);max-width:none}.plain li:first-child{padding-top:0}
.plain a{font-weight:650}.plain small{display:block;color:var(--muted);font-size:.96rem;margin-top:3px;max-width:70ch}
.btn{display:inline-block;background:var(--red);color:var(--on);padding:13px 20px;font-weight:650;text-decoration:none;margin:0 10px 10px 0}
.btn.second{background:none;color:var(--ink);box-shadow:inset 0 0 0 2px var(--ink)}
footer{border-top:2px solid var(--ink);margin-top:40px;padding:22px 0 44px;color:var(--muted);font-size:.95rem}footer a{color:var(--ink)}
"""


def frame(title, desc, path, body, ld, robots="index, follow, max-image-preview:large, max-snippet:-1"):
    url = SITE + path
    return ("""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(t)s</title><meta name="description" content="%(d)s"><link rel="canonical" href="%(u)s"><meta name="robots" content="%(r)s">
<meta property="og:type" content="article"><meta property="og:site_name" content="Jev Buddy"><meta property="og:title" content="%(t)s">
<meta property="og:description" content="%(d)s"><meta property="og:url" content="%(u)s"><meta property="og:image" content="%(o)s/_/theme/og-image.png">
<meta name="twitter:card" content="summary_large_image"><link rel="icon" href="/_/theme/icon.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="What changed in Jev" href="%(o)s/changes.xml">
<script type="application/ld+json">%(ld)s</script><style>%(css)s</style></head>
<body><div class="wrap"><header class="top"><a class="brand" href="/">Jev<b>Buddy</b></a><a href="/#learn">Guide</a><a href="/#run">Try the code</a><a href="/answers">Questions</a></header>
<main>%(body)s</main>
<footer><p>%(ind)s</p><p><a href="/#changes">What changed</a> · <a href="/changes.xml">RSS feed</a> · <a href="/about">About</a> · Contact developer: <a href="https://arkvital.com">arkvital.com</a></p></footer></div></body></html>"""
            % {"t": E(title), "d": E(desc), "u": E(url), "r": robots, "o": SITE, "css": CSS, "body": body, "ind": INDEPENDENT,
               "ld": json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")})


def _crumbs_ld(items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + p}
                                                           for i, (n, p) in enumerate(items)]}


def sources(keys):
    rows = [KB["SRC"][k] for k in keys]
    return '<ul class="plain">%s</ul>' % "".join('<li><a href="%s" rel="noopener">%s</a><small>Read on %s</small></li>'
                                                 % (E(u), E(t), day(d)) for t, u, d in rows)


def answer_html(a):
    path = "/answers/" + a["slug"]
    read = max(KB["SRC"][k][2] for k in a["src"])
    more = [x for x in KB["ANSWERS"] if x["topic"] == a["topic"] and x["slug"] != a["slug"]][:5]
    links = "".join('<li><a href="/#%s">%s</a></li>' % (E(go), E(label)) for go, label in a["see"])
    body = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="/answers">All questions</a></nav><h1>%s</h1><p class="short">%s</p>'
            '<section class="row"><h2>The details</h2><div>%s</div></section>'
            '<section class="row"><h2>Do it now</h2><ul class="plain">%s</ul></section>'
            '<section class="row"><h2>Where this comes from</h2>%s</section>' % (E(a["q"]), E(a["short"]), a["body"], links, sources(a["src"])))
    if more:
        body += '<section class="row"><h2>Related questions</h2><ul class="plain">%s</ul></section>' % "".join(_item(x) for x in more)
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", a["body"]))).strip()
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "TechArticle", "headline": a["q"], "description": a["short"], "url": SITE + path, "mainEntityOfPage": SITE + path, "inLanguage": "en",
         "articleBody": a["short"] + " " + text, "dateModified": read, "isAccessibleForFree": True, "image": SITE + "/_/theme/og-image.png",
         "author": {"@type": "Organization", "name": "Arkvital", "url": "https://arkvital.com"}, "publisher": {"@type": "Organization", "name": "Arkvital", "url": "https://arkvital.com"},
         "citation": [KB["SRC"][k][1] for k in a["src"]]},
        _crumbs_ld([("Jev Buddy", "/"), ("Questions", "/answers"), (a["q"], path)])]}
    return frame(a["q"], a["short"], path, body, ld)


def _item(a):
    return '<li><a href="/answers/%s">%s</a><small>%s</small></li>' % (E(a["slug"]), E(a["q"]), E(a["short"]))


def index_html():
    title = "%d questions developers ask about Jev" % len(ANSWERS)
    desc = "Short, sourced answers about the Jev decision model: price, limits, errors, versions, privacy, open-source alternatives and when not to use it."
    body = "<h1>%s</h1><p class=\"short\">Short answers, each with its sources and the day we read them.</p>" % E(title)
    for tid, name in KB["TOPICS"]:
        body += '<section class="row"><h2>%s</h2><ul class="plain">%s</ul></section>' % (E(name), "".join(_item(a) for a in KB["ANSWERS"] if a["topic"] == tid))
    body += '<p style="padding-top:26px"><a class="btn" href="/#fit">Should I use Jev? Five questions</a><a class="btn second" href="/#learn/quickstart">Your first call</a></p>'
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": title, "description": desc, "url": SITE + "/answers", "mainEntity": {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": SITE + "/answers/" + s, "name": a["q"]} for i, (s, a) in enumerate(ANSWERS.items())]}},
        _crumbs_ld([("Jev Buddy", "/"), ("Questions", "/answers")])]}
    return frame(title, desc, "/answers", body, ld)


def missing_html():
    return frame("We don't have that question", "This page doesn't exist.", "/answers",
                 '<h1>We don\'t have that question</h1><p class="short">It may have moved.</p><p><a class="btn" href="/answers">All questions</a></p>',
                 {"@context": "https://schema.org", "@type": "WebPage", "name": "Not found"}, robots="noindex")


def sitemap_xml():
    rows = [("/answers", KB["checked"])] + [("/answers/" + s, max(KB["SRC"][k][2] for k in a["src"])) for s, a in ANSWERS.items()]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n'
            % "\n".join("<url><loc>%s%s</loc><lastmod>%s</lastmod></url>" % (SITE, E(p), d) for p, d in rows))


# ------------------------------------------------------------------------------------------- the feed: only what matters
def feed_items():
    """Newest first. An announced change with a future date is in the feed from the day we read about it."""
    out = []
    for c in KB["CHANGES"]:
        if c["matters"]:
            seen = min(c["date"], KB["SRC"][c["src"][0]][2])
            out.append(dict(c, published=seen, url=SITE + "/#changes/" + c["id"], label=KINDS[c["kind"]],
                            text="%s What to do: %s Source: %s" % (c["what"], c["act"], KB["SRC"][c["src"][0]][1])))
    return sorted(out, key=lambda c: c["published"], reverse=True)


def rss():
    def when(d):
        return format_datetime(dt.datetime.fromisoformat(d).replace(hour=12, tzinfo=dt.timezone.utc))
    items = "".join("<item><title>%s</title><link>%s</link><guid isPermaLink=\"false\">jevbuddy-%s</guid><pubDate>%s</pubDate><category>%s</category>"
                    "<description>%s</description></item>\n" % (E(c["title"]), E(c["url"]), E(c["id"]), when(c["published"]), E(c["label"]), E(c["text"]))
                    for c in feed_items())
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>What changed in Jev (Jev Buddy)</title>'
            '<link>%s/#changes</link><atom:link href="%s/changes.xml" rel="self" type="application/rss+xml"/>'
            "<description>Changes in Jev, its SDKs, providers and open-source alternatives that can touch your code. %s</description><language>en</language>\n%s</channel></rss>\n"
            % (SITE, SITE, E(INDEPENDENT), items))


def json_feed():
    return json.dumps({"version": "https://jsonfeed.org/version/1.1", "title": "What changed in Jev (Jev Buddy)", "home_page_url": SITE + "/#changes",
                       "feed_url": SITE + "/changes.json", "description": INDEPENDENT, "language": "en",
                       "items": [{"id": "jevbuddy-" + c["id"], "url": c["url"], "title": c["title"], "content_text": c["text"], "tags": [c["label"]],
                                  "date_published": c["published"] + "T12:00:00Z"} for c in feed_items()]}, ensure_ascii=False, indent=1)


def _send(status, kind, text):
    return anvil.server.HttpResponse(status, anvil.BlobMedia(kind + "; charset=utf-8", text.encode("utf-8")), headers={"Cache-Control": "public, max-age=3600"})


# Root addresses need @anvil.server.route (hosted Anvil). The local open-source App Server may lack it: then the same
# pages answer under /_/api/ (testing only; the canonical address stays the same).
ROUTE = getattr(anvil.server, "route", None) or anvil.server.http_endpoint


@ROUTE("/answers")
def answers_index(**params):
    return _send(200, "text/html", index_html())


@ROUTE("/answers/:slug")
def answers_page(slug, **params):
    a = ANSWERS.get((slug or "").strip().lower())
    return _send(200, "text/html", answer_html(a)) if a else _send(404, "text/html", missing_html())


@ROUTE("/answers-sitemap.xml")
def answers_sitemap(**params):
    return _send(200, "application/xml", sitemap_xml())


@ROUTE("/changes.xml")
def changes_rss(**params):
    return _send(200, "application/rss+xml", rss())


@ROUTE("/changes.json")
def changes_json(**params):
    return _send(200, "application/feed+json", json_feed())
