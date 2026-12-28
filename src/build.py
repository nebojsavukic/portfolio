"""Builds the English, German and Serbian pages: python3 src/build.py"""
import hashlib
import html
import json
import re
from pathlib import Path

SRC = Path(__file__).parent
ROOT = SRC.parent
SITE = "https://nebojsavukic.github.io/portfolio/"
# Changes with the stylesheet, so nobody sees a new page with an old style.
CSS = hashlib.sha256((ROOT / "style.css").read_bytes()).hexdigest()[:8]
LANGS = {"en": "", "de": "de/", "sr": "sr/"}
NAMES = {"en": "English", "de": "Deutsch", "sr": "Srpski"}


def switch(lang, up, page):
    """Links to the same page in every language."""
    links = []
    for code, folder in LANGS.items():
        current = ' aria-current="page"' if code == lang else ""
        links.append(f'<a href="{up}{folder}{page}" hreflang="{code}" lang="{code}"{current}>{NAMES[code]}</a>')
    return "".join(links)


def alternates(page):
    return "\n".join(
        f'<link rel="alternate" hreflang="{code}" href="{SITE}{folder}{page}">' for code, folder in LANGS.items()
    )


for template, page in (("home.html", ""), ("documents.html", "documents/")):
    source = (SRC / template).read_text()
    texts = json.loads((SRC / template).with_suffix(".json").read_text())
    for lang, folder in LANGS.items():
        up = "../" * (folder + page).count("/")
        values = {k: html.escape(v[lang], quote=True) for k, v in texts.items() if isinstance(v[lang], str)}
        values |= {
            "lang": "sr-Latn" if lang == "sr" else lang,
            "up": up,
            "home": f"{up}{folder}" or "./",
            "url": f"{SITE}{folder}{page}",
            "site": SITE,
            "css": f"{up}style.css?v={CSS}",
            "switch": switch(lang, up, page),
            "alternates": alternates(page),
            "demo": json.dumps(texts["demo"][lang], ensure_ascii=False) if "demo" in texts else "",
        }
        out = ROOT / folder / page / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(re.sub(r"\{\{(\w+)\}\}", lambda m: values[m[1]], source))
        print(out.relative_to(ROOT))
