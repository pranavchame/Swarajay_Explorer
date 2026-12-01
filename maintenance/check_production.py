"""Offline contract checks for canonical Pages routes, redirects, shared previews and headers."""
import argparse
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

from seo_publish import clean_path, IMAGE, SITEMAP


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.meta = {}
        self.canonical = []
        self.hrefs = []
        self.blocks = []
        self.in_schema = False

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if values.get("id"):
            self.ids.add(values["id"])
        if tag == "link" and values.get("rel") == "canonical":
            self.canonical.append(values["href"])
        if tag == "meta":
            self.meta[values.get("property") or values.get("name")] = values.get("content", "")
        if tag == "script" and values.get("type") == "application/ld+json":
            self.in_schema = True
        if tag == "a" and "href" in values:
            self.hrefs.append(values["href"])

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_schema = False

    def handle_data(self, data):
        if self.in_schema:
            self.blocks.append(json.loads(data))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.root.resolve()
    rows = json.loads((root / "reports/seo-inventory.json").read_text(encoding="utf8"))
    base = json.loads((root / "reports/seo-status.json").read_text(encoding="utf8"))["production_url"]
    tree = ET.parse(root / "sitemap.xml").getroot()
    errors = []
    def check(ok, message):
        if not ok:
            errors.append(message)

    entries = tree.findall(f"{{{SITEMAP}}}url")
    locations = [entry.findtext(f"{{{SITEMAP}}}loc") for entry in entries]
    modifications = {url: entry.findtext(f"{{{SITEMAP}}}lastmod", "") for url, entry in zip(locations, entries)}
    images = [e.text for e in tree.iter(f"{{{IMAGE}}}loc")]
    for attr in ("title", "description", "canonical_url"):
        check(len({r[attr] for r in rows}) == len(rows), f"Duplicate {attr}")
    check(set(locations) == {r["canonical_url"] for r in rows} and len(locations) == len(rows), "Sitemap and index differ")
    check("Sitemap: "+base+"sitemap.xml" in (root/"robots.txt").read_text(), "Missing sitemap directive")
    def exists(url):
        return url.startswith(base) and (root/unquote(url[len(base):])).is_file()
    check(all(exists(u) for u in images), "Missing full-size sitemap photograph")
    pages = {}
    for r in rows:
        p = Page()
        p.feed((root / r["path"]).read_text(encoding="utf8"))
        route = "/" + clean_path(r["path"])
        pages[route] = p
        url = base + route.lstrip("/")
        check(p.canonical == [url] and p.meta.get("og:url") == url, f"{route} canonical/social URL mismatch")
        page_entities = [node for block in p.blocks for node in block.get("@graph", [])
                         if node.get("@id") == url + "#webpage"]
        check(len(page_entities) == 1 and page_entities[0].get("url") == url,
              f"{route} has no matching graph entity")
        check(modifications.get(url) == r["last_modified"] and len(page_entities) == 1
              and page_entities[0].get("dateModified", "") == r["last_modified"], f"{route} has inconsistent modification dates")
        check(p.meta.get("twitter:image") == p.meta.get("og:image") and exists(p.meta.get("og:image", "")), f"{route} missing branded image")
        check("noindex" not in p.meta.get("robots", ""), f"{route} sitemap lists a noindex page")
    directory = set(pages["/sitemap"].hrefs)
    for f in json.loads((root/"data/forts.json").read_text(encoding="utf8")):
        check(clean_path(f["url"]) in directory, "Missing directory link for "+f["name"])
    rules = {}
    for line in (root / "_redirects").read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        source,dest,status = line.split()
        parsed = urlsplit(dest)
        check(source not in rules and source not in pages, f"Redirect shadows {source}")
        check(status=="301" and parsed.path in pages, f"Invalid destination for {source}")
        if parsed.fragment and parsed.path in pages:
            check(parsed.fragment in pages[parsed.path].ids, f"Missing target fragment for {source}")
        rules[source] = dest
    check(not any(urlsplit(dest).path in rules for dest in rules.values()), "Redirect chain or loop")
    for old,dest in {"/raigad1.html":"/forts/raigad/","/contact":"/about#connect","/Maps.html":"/maps","/kholapur":"/districts/kolhapur/"}.items():
        check(rules.get(old)==dest, f"Legacy example failed: {old}")
    staged_headers = (root / "_headers").read_text()
    for header in ("Content-Security-Policy:", "X-Content-Type-Options: nosniff", "X-Frame-Options: DENY", "Permissions-Policy:", "Referrer-Policy:"):
        check(header in staged_headers, "Missing "+header)
    check("script-src 'self'" in staged_headers and "worker-src 'self' blob:" in staged_headers and "https://*.maptiler.com" in staged_headers, "Map/CSP directives missing")
    error_page = Page()
    error_page.feed((root / "404.html").read_text(encoding="utf8"))
    check("noindex" in error_page.meta.get("robots", ""), "Missing noindex on error page")
    check(all(urlsplit(h).scheme or h.startswith(("/", "#")) for h in error_page.hrefs), "Nested 404 contains relative links")
    result = {"status":"FAIL" if errors else "PASS","pages":len(rows),"dated_pages":sum(bool(value) for value in modifications.values()),
              "image_entries":len(images),"permanent_redirects":len(rules),
              "scope":"Offline file, metadata, graph, image, sitemap, rule and destination/fragment checks. Live Cloudflare response routing, preview scrapers, Search Console and production headers require a deployment.",
              "errors":errors}
    (root/"reports/production-check.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    print(json.dumps(result, indent=2))
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
