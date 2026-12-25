#!/usr/bin/env python3
"""Checks the built pages: links, pictures, headings, titles and the sitemap."""
import re
import sys
from collections import Counter
from pathlib import Path

SITE = Path(__file__).parent / "site"
pages = sorted(SITE.rglob("*.html"))
problems, titles, descriptions = [], Counter(), Counter()
sitemap = (SITE / "sitemap.xml").read_text()


def exists(address):
    path = SITE / re.split(r"[?#]", address)[0].lstrip("/")
    return (path / "index.html").is_file() if address.split("#")[0].endswith("/") else path.is_file()


for page in pages:
    text = page.read_text()
    name = "/" + page.parent.relative_to(SITE).as_posix().strip(".")
    name = name if name == "/" else name + "/"
    title = re.search(r"<title>(.*?)</title>", text)[1]
    description = re.search(r'name="description" content="(.*?)"', text)[1]
    titles[title] += 1
    descriptions[description] += 1
    if len(title) > 70: problems.append(f"{name}: title has {len(title)} characters")
    if not 80 <= len(description) <= 165: problems.append(f"{name}: description has {len(description)} characters")
    if len(re.findall(r"<h1[ >]", text)) != 1: problems.append(f"{name}: needs one main heading")
    if f"<loc>https://evercost.app{name}</loc>" not in sitemap: problems.append(f"{name}: not in the sitemap")
    if "{{" in text: problems.append(f"{name}: unfilled placeholder")
    for address in re.findall(r'(?:href|src)="(/[^"]*)"', text):
        if not exists(address): problems.append(f"{name}: missing {address}")
    for image in re.findall(r"<img [^>]*>", text):
        if 'alt="' not in image or 'width="' not in image: problems.append(f"{name}: picture without alt or size")
problems += [f"used twice: {text}" for text, count in (titles + descriptions).items() if count > 1]
print("\n".join(problems) or f"{len(pages)} pages are fine")
sys.exit(bool(problems))
