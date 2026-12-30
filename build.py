#!/usr/bin/env python3
"""Builds site/ from content/. Run it after every change to content/, site.css or a script."""
import hashlib
import html
import json
import re
from pathlib import Path

from drawings import demo, demo_data, draw, sign

ROOT = Path(__file__).parent
SITE, CONTENT = ROOT / "site", ROOT / "content"
HOME = "https://evercost.app"
SECTIONS = {"features": "Features", "guides": "Guides"}
MARK = "M195.57 512a316.43 316.43 0 1 0 632.87 0a316.43 316.43 0 1 0 -632.87 0ZM316.43 391.13H707.57V483.47H316.43ZM316.43 540.53H707.57V632.87H316.43Z"


def read(path):
    """A page is 'key: value' lines, a line with ---, then HTML."""
    head, body = path.read_text().split("\n---\n", 1)
    page = dict(line.split(": ", 1) for line in head.splitlines())
    name = path.relative_to(CONTENT).with_suffix("").as_posix()
    page["url"] = "/" if name == "index" else f"/{name.removesuffix('/index')}/"
    page["section"] = name.split("/")[0] if "/" in name else ""
    page["body"] = body
    return page


def versioned(name):
    # The address changes with the file, so nobody sees an old copy after an update.
    return f"/{name}?v={hashlib.sha256((SITE / name).read_bytes()).hexdigest()[:8]}"


def script(data):
    return f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'


def trail(page, pages):
    """The page's parents, then the page itself."""
    steps = [("Evercost", "/")]
    if page["section"] and page["url"] != f"/{page['section']}/":
        steps.append((SECTIONS[page["section"]], f"/{page['section']}/"))
    return steps + [(page["name"], page["url"])]


def data(page, pages):
    if page["url"] == "/":
        return script({"@context": "https://schema.org", "@type": "WebSite", "name": "Evercost", "url": HOME + "/"})
    found = [script({
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": n, "name": name, "item": HOME + url}
            for n, (name, url) in enumerate(trail(page, pages), 1)
        ],
    })]
    if page["section"] == "guides" and page["url"] != "/guides/":
        us = {"@type": "Organization", "name": "Evercost", "url": HOME + "/"}
        found.append(script({
            "@context": "https://schema.org", "@type": "Article", "headline": page["title"],
            "description": page["description"], "datePublished": page["published"], "dateModified": page["updated"],
            "image": f"{HOME}/preview.png", "mainEntityOfPage": HOME + page["url"], "author": us, "publisher": us,
        }))
    return "\n".join(found)


def cards(pages, heading="h2"):
    return '<div class="cards">' + "".join(
        f'<div><{heading}><a href="{p["url"]}">{html.escape(p["name"])}</a></{heading}><p>{html.escape(p["summary"])}</p></div>'
        for p in pages
    ) + "</div>"


def footer(pages):
    def links(title, chosen):
        return f"<div><h2>{title}</h2><ul>" + "".join(
            f'<li><a href="{p["url"]}">{html.escape(p["name"])}</a></li>' for p in chosen) + "</ul></div>"

    def inside(section):
        return [p for p in pages if p["section"] == section and p["url"] != f"/{section}/"]

    tools = [p for p in pages if "calculator" in p["url"]]
    return (
        "<footer>" + links("Features", inside("features")) + links("Guides", inside("guides")) + links("Tools", tools)
        + '<div><h2>Evercost</h2><ul><li><a href="/">Home</a></li><li><a href="/support/">Support</a></li><li><a href="/privacy/">Privacy</a></li></ul></div>'
        + "<p>Evercost needs macOS 15, iOS 18, iPadOS 18 or Android 10, or later. Suggestions from Apple Intelligence need version 26 and a device that supports it.</p></footer>"
    )


def article(page, pages, buttons):
    by_url = {p["url"]: p for p in pages}
    *parents, _ = trail(page, pages)
    parents = parents if len(parents) > 1 else []
    crumbs = " / ".join(f'<a href="{url}">{name}</a>' for name, url in parents)
    out = [f'<nav class="crumbs" aria-label="Breadcrumb">{crumbs}</nav>'] if crumbs else []
    out += [f'<h1>{html.escape(page["heading"])}</h1>']
    out.append(f'<p class="intro">{page["intro"]}</p>')
    if "published" in page:
        year, month, day = map(int, page["updated"].split("-"))
        names = "January February March April May June July August September October November December".split()
        out.append(f'<p class="date">Updated <time datetime="{page["updated"]}">{names[month - 1]} {day}, {year}</time></p>')
    out.append(page["body"].strip())
    if "app" in page:
        out.append(f'<section class="app"><h2>Evercost for Mac, iPhone, iPad and Android</h2><p>{page["app"]}</p>\n{buttons}</section>')
    if "related" in page:
        chosen = [by_url[url] for url in page["related"].split()]
        out.append(f'<section class="next"><h2 class="hide">Read next</h2>{cards(chosen, "h3")}</section>')
    return '<main class="page">\n' + "\n".join(out) + "\n</main>"


def render(page, pages, buttons):
    chosen = [p for p in pages if p["section"] == page["section"] and p is not page]
    is_home = page["url"] == "/"
    if is_home:
        # The price has its own place above the buttons here, which leaves room for all three in one row.
        buttons = re.sub(r'<p class="price">.*?</p>\n', "", buttons).replace("<span>Get for ", '<span><span class="hide">Get for </span>')
    page = {**page, "body": page["body"].replace("{{buttons}}", buttons).replace("{{demo}}", demo())}
    styles = f'\n<link rel="stylesheet" href="{versioned("home.css")}">' if is_home else ""
    scripts = f'<script type="application/json" id="demo-data">{json.dumps(demo_data())}</script>\n<script src="{versioned("home.js")}"></script>\n' if is_home else ""
    if "{{cards}}" in page["body"]:
        page["body"] = page["body"].replace("{{cards}}", cards(chosen))
    page["body"] = re.sub(r"\{\{draw (\w+): (.*?)\}\}", draw, page["body"])
    page["body"] = re.sub(r"\{\{icon (\S+)\}\}", sign, page["body"])
    page["body"] = re.sub(r"\{\{file (\S+)\}\}", lambda m: versioned(m[1]), page["body"])
    main = f'<main>\n{page["body"].strip()}\n</main>' if is_home else article(page, pages, buttons)
    title, description = html.escape(page["title"]), html.escape(page["description"])

    def menu(url, name):
        inside = page["section"] and url == f"/{page['section']}/"
        current = ' aria-current="page"' if page["url"] == url else ' aria-current="true"' if inside else ""
        return f'<a href="{url}"{current}>{name}</a>'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{HOME}{page["url"]}">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:site_name" content="Evercost">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{HOME}{page["url"]}">
<meta property="og:type" content="{"article" if "published" in page else "website"}">
<meta property="og:image" content="{HOME}/preview.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Evercost on the Mac and on iPhone with a list of fixed expenses, their monthly total and what is left of the income">
<meta name="twitter:card" content="summary_large_image">
<meta name="color-scheme" content="light dark">
<link rel="stylesheet" href="{versioned("site.css")}">
<link rel="stylesheet" href="{versioned("app.css")}">{styles}
{data(page, pages)}
</head>
<body>
<div class="wrap">
<header>
<a class="brand" href="/"><svg viewBox="188 188 648 648" aria-hidden="true"><path fill-rule="evenodd" d="{MARK}"/></svg>Evercost</a>
<nav aria-label="Main">{menu("/features/", "Features")}{menu("/guides/", "Guides")}{menu("/fixed-expenses-calculator/", "Calculator")}{menu("/support/", "Support")}</nav>
</header>
{main}
{footer(pages)}
</div>
{scripts}<script src="{versioned("site.js")}"></script>
</body>
</html>
"""


def main():
    scaled = re.sub(r"(-?[\d.]+)px", r"calc(var(--u)*\1)", (CONTENT / "app.css").read_text())
    (SITE / "app.css").write_text(scaled)
    pages = sorted((read(p) for p in CONTENT.rglob("*.html") if not p.name.startswith("_")), key=lambda p: int(p["order"]))
    buttons = (CONTENT / "_buttons.html").read_text().strip()
    for page in pages:
        target = SITE / page["url"].strip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(page, pages, buttons))
    urls = "".join(f"  <url>\n    <loc>{HOME}{p['url']}</loc>\n    <lastmod>{p['updated']}</lastmod>\n  </url>\n" for p in pages)
    (SITE / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    print(f"{len(pages)} pages")


main()
