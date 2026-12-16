"""Emit production metadata, image/site indexes and permanent redirects for Cloudflare Pages."""
import csv
import json
import os
import re
from collections import defaultdict
from datetime import date
from html import escape, unescape
from pathlib import Path, PurePosixPath
from urllib.parse import urljoin, urlsplit, urlunsplit
from xml.etree import ElementTree as ET

SITEMAP = "http://www.sitemaps.org/schemas/sitemap/0.9"
IMAGE = "http://www.google.com/schemas/sitemap-image/1.1"
TITLE = re.compile(r"<title>(.*?)</title>", re.I | re.S)
MAIN = re.compile(r'(<main\b[^>]*>).*?(</main>)', re.I | re.S)
LD = re.compile(r'<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>.*?</script>', re.I | re.S)
META = re.compile(r'<meta\b(?=[^>]*\b(?:name|property)="([^"]+)")(?=[^>]*\bcontent="([^"]*)")[^>]*>', re.I)
CANONICAL = re.compile(r'<link\b(?=[^>]*\brel="canonical")[^>]*>', re.I)
REDIRECT = re.compile(r'<meta\s+http-equiv="refresh"\s+content="0;url=([^"]+)">', re.I)
VERIFICATION_FILE = re.compile(r"(?:google[\w-]+|BingSiteAuth)\.html", re.I)


def clean_path(path):
    """Match Pages' canonical paths for ordinary .html pages and directory indexes."""
    if path == "index.html":
        return ""
    if path.endswith("/index.html"):
        return path[:-len("index.html")]
    return path.removesuffix(".html")


def replace_title(doc, title):
    return TITLE.sub(lambda m: "<title>" + escape(title) + "</title>", doc, count=1)


def update_meta(doc, tags):
    """Replace controlled tags including repeats, leaving custom metadata intact."""
    clean = META.sub(lambda m: "" if m[1] in tags else m[0], doc)
    additions = []
    for key, value in tags.items():
        if value:
            attr = "property" if key.startswith("og:") else "name"
            additions.append(f'<meta {attr}="{key}" content="{escape(value, quote=True)}">')
    return clean.replace("</head>", "".join(additions) + "</head>", 1)


def label_of(root, path):
    return unescape(TITLE.search((root / path).read_text(encoding="utf8"))[1]).split(" | ")[0]


def add_site_index(root, paths, forts):
    # Reuse the current shared header/footer and typography for a no-JS directory.
    shell = (root / "sources.html").read_text(encoding="utf8")
    groups = defaultdict(list)
    for fort in sorted(forts, key=lambda f: f["name"].casefold()):
        groups[fort["district"]].append(fort)
    fort_paths = {f["url"] for f in forts}
    sections = []
    for district, rows in sorted(groups.items()):
        items = "".join(f'<li><a href="{escape(clean_path(f["url"]))}">{escape(f["name"])}</a></li>' for f in rows)
        district_path = "districts/" + re.sub("[^a-z0-9]+", "-", district.lower()).strip("-") + "/"
        sections.append(f'<section><h2><a href="{district_path}">{escape(district)}</a></h2><ul>{items}</ul></section>')
    directory = "".join(f'<li><a href="{escape(p)}">{escape(label_of(root,p))}</a></li>' for p in paths
                        if p not in fort_paths and not p.startswith("districts/") and p != "sitemap.html")
    body = (f'<section class="wrap page-intro"><p class="eyebrow">SITE DIRECTORY</p><h1>Find a fort <em>by district.</em></h1>'
            f'<p class="lead">Browse all {len(forts)} catalogue records and the guides that connect them.</p></section>'
            f'<section class="wrap"><h2>Explore the site</h2><ul class="sitemap-sections">{directory}</ul></section>'
            f'<div class="wrap sitemap-districts">{"".join(sections)}</div>')
    shell = MAIN.sub(lambda m: m[1] + body + m[2], shell, count=1)
    shell = shell.replace('aria-current="page" ', '')
    shell = replace_title(shell, "Fort index by district & site directory | Swarajya Explorer")
    shell = update_meta(shell, {"description": "Browse Maharashtra’s fort records alphabetically within each district. Open the map, history timeline, photo journal and collections from one index."})
    shell = shell.replace("</head>", """<style>
.sitemap-districts{columns:3 15rem;column-gap:2.5rem;padding-block:2rem 5rem}
.sitemap-districts section{break-inside:avoid;margin:0 0 2rem}
.sitemap-districts h2{font-size:1.8rem;margin:0 0 .4rem}
.sitemap-sections{display:flex;flex-wrap:wrap;gap:.2rem 1.3rem;padding:0}
.sitemap-sections li,.sitemap-districts li{list-style:none}
.sitemap-districts ul{padding:0;margin:0}.sitemap-districts a,.sitemap-sections a{display:inline-block;padding:.24rem 0;text-underline-offset:.2em}
</style></head>""", 1)
    (root / "sitemap.html").write_text(shell, encoding="utf8")


def metadata(doc, base, path, fort, pics, last_modified, adsense_publisher):
    url = urljoin(base, clean_path(path))
    title = unescape(TITLE.search(doc)[1])
    attrs = {m[1]: unescape(m[2]) for m in META.finditer(doc)}
    desc = attrs.get("description", "")
    share = "assets/brand/share.jpg"
    if fort:
        candidate = f'assets/share/{fort["slug"]}.jpg'
        share = candidate if (Path(__file__).resolve().parents[1] / candidate).is_file() else "assets/brand/share.jpg"
        district = fort["district"]
        name = fort["name"]
        fort_name = name if "fort" in name.lower() else name + " Fort"
        topic = 'History' if fort.get('history') else 'Heritage Record'
        if pics: topic += ' & Photos'
        title = f'{fort_name}, {district} — {topic} | Swarajya Explorer'
        # Keep descriptions faithful to the information actually present in the entry.
        facets = []
        if pics:
            facets.append(f'{len(pics)} credited photograph' + ("s" if len(pics) != 1 else ""))
        if fort.get("architecture"):
            facets.append("documented features")
        if fort.get("difficulty"):
            facets.append("a source-based trek grade")
        if fort.get("latitude") is not None:
            facets.append("a monument map pin")
        if len(facets) > 1:
            facets = [", ".join(facets[:-1]) + " and " + facets[-1]]
        suffix = " Explore " + facets[0] + "." if facets else " Read the field reference and see which details still need verification."
        desc = f'{fort_name} in {district}, Maharashtra.' + suffix
        if fort.get('history'):
            detail = fort['history'].split('. ',1)[0].strip().rstrip('.')
            if 12 < len(detail) < 130: desc = f'{fort_name}, {district}: {detail}.' + suffix
    share_url = urljoin(base, share)
    photo_alt = f'{fort["name"]} · Swarajya Explorer' if fort else "Swarajya Explorer · Maharashtra fort guide"
    doc = replace_title(doc, title)
    doc = update_meta(doc, {"description": desc, "keywords": None, "og:title": title, "twitter:title": title,
                           "og:description": desc, "twitter:description": desc, "og:url": url, "og:image": share_url,
                           "og:image:type": "image/jpeg", "og:image:width": "1200", "og:image:height": "630",
                           "og:image:alt": photo_alt, "twitter:image": share_url, "twitter:image:alt": photo_alt})
    page = {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": desc,
            "inLanguage": "en-IN", "isPartOf": {"@id": base + "#website"}}
    if last_modified:
        page["dateModified"] = last_modified
    graph = [page]
    if path == "about.html":
        page["@type"] = "AboutPage"
    elif path in {"sources.html", "gallery.html", "forts.html", "districts.html", "sitemap.html"} or path.startswith(("districts/", "collections/")):
        page["@type"] = "CollectionPage"
    if path == "index.html":
        doc = update_meta(doc, {"google-adsense-account": adsense_publisher})
        graph.append({"@type": "WebSite", "@id": base + "#website", "url": base, "name": "Swarajya Explorer", "inLanguage": "en-IN"})
    crumbs = [("Home", base)]
    if path != "index.html":
        if fort:
            crumbs.append(("Explore forts", urljoin(base, "forts")))
        elif path.startswith("districts/"):
            crumbs.append(("Districts", urljoin(base, "districts")))
        crumbs.append(((fort or {}).get("name") or title.split(" | ")[0], url))
        page["breadcrumb"] = {"@id": url + "#breadcrumbs"}
        graph.append({"@type": "BreadcrumbList", "@id": url + "#breadcrumbs", "itemListElement":
                      [{"@type": "ListItem", "position": n, "name": label, "item": link} for n,(label,link) in enumerate(crumbs, 1)]})
    if fort:
        landmark = {"@type": "LandmarksOrHistoricalBuildings", "@id": url + "#fort", "name": fort["name"], "url": url,
                    "address": {"@type": "PostalAddress", "addressLocality": fort["district"], "addressRegion": "Maharashtra", "addressCountry": "IN"}}
        if fort.get("marathi_name"):
            landmark["alternateName"] = fort["marathi_name"]
        if fort.get("latitude") is not None:
            landmark["geo"] = {"@type": "GeoCoordinates", "latitude": fort["latitude"], "longitude": fort["longitude"]}
        if pics and fort.get("image_credit"):
            credit = fort["image_credit"]
            photo = {"@type": "ImageObject", "@id": url + "#photograph", "contentUrl": urljoin(base, credit["file"]),
                     "creditText": credit["artist"], "acquireLicensePage": credit["source"]}
            if credit.get("license_url"):
                photo["license"] = credit["license_url"]
            graph.append(photo)
            page["primaryImageOfPage"] = {"@id": photo["@id"]}
            landmark["image"] = {"@id": photo["@id"]}
        page["mainEntity"] = {"@id": landmark["@id"]}
        graph.append(landmark)
    markup = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    head = f'<link rel="canonical" href="{escape(url)}"><script type="application/ld+json">{markup}</script></head>'
    doc = CANONICAL.sub("", LD.sub("", doc)).replace("</head>", head, 1)
    return doc, {"path": path, "title": title, "description": desc, "canonical_url": url,
                 "last_modified": last_modified}


def fix_not_found(root):
    file = root / "404.html"
    doc = file.read_text(encoding="utf8")
    doc = update_meta(doc, {"robots": "noindex,follow"})
    # The same 404 file can be served at any depth. Keep on-page skip links local.
    def root_reference(match):
        attr, value = match.groups()
        if value and not value.startswith(("/", "#", "?")) and not urlsplit(value).scheme:
            value = "/" + value
        return attr + '="' + value + '"'
    doc = re.sub(r'\b(href|src|action|data-mascot-src)="([^"]*)"', root_reference, doc)
    (root / "404.html").write_text(doc, encoding="utf8")


def redirects(root, paths):
    """Handle exact legacy addresses; a returning fort always owns its address again."""
    canonicals = {"/" + clean_path(p) for p in paths}
    rules = {"/Maps": "/maps", "/Maps.html": "/maps"}
    for file in sorted(root.rglob("*.html")):
        path = file.relative_to(root).as_posix()
        if path in paths:
            continue
        match = REDIRECT.search(file.read_text(encoding="utf8"))
        if not match:
            continue
        target = urlsplit(urljoin("https://site.invalid/" + path, unescape(match[1])))
        target_path = "/" + clean_path(target.path.lstrip("/"))
        if target_path not in canonicals:
            continue
        # A generic directory isn't a replacement for a removed fort or district.
        # A missing resource can use the site's real 404, preserving meaningful indexing.
        if path.startswith(("forts/", "districts/")) and target_path in {"/forts", "/districts"}:
            file.unlink()
            continue
        destination = urlunsplit(("", "", target_path, target.query, target.fragment))
        for alias in ("/"+path, "/"+clean_path(path)):
            if alias != target_path and alias not in canonicals:
                rules[alias] = destination
    (root / "_redirects").write_text("# Exact permanent aliases. Pages also normalizes HTML extensions and index files.\n"
                                     + "".join(f"{src} {dst} 301\n" for src,dst in sorted(rules.items())), encoding="utf8")


def publish(root, paths, forts, explicit=None):
    config = json.loads((root / "site-config.json").read_text(encoding="utf8"))
    base = (explicit or os.getenv("SITE_URL") or config["public_url"]).rstrip("/") + "/"
    parts = urlsplit(base)
    if parts.scheme != "https" or not parts.netloc or parts.username or parts.query or parts.fragment:
        raise ValueError("A public HTTPS base URL is required")
    paths = list(dict.fromkeys(p for p in paths if p not in {"404.html", "sitemap.html"}))
    # Preserve provider verification files byte-for-byte, including future hand-copied files.
    paths = [p for p in paths if not VERIFICATION_FILE.fullmatch(p)]
    add_site_index(root, paths, forts)
    paths.append("sitemap.html")
    revisions = json.loads(Path(__file__).with_name("last-modified.json").read_text(encoding="utf8"))
    for path, revision in revisions.items():
        if path not in paths or date.fromisoformat(revision).isoformat() != revision:
            raise ValueError(f"Invalid page revision for {path}: {revision}")
    fort_by_path = {f["url"]: f for f in forts}
    galleries = json.loads((root / "data/gallery-attribution.json").read_text(encoding="utf8"))
    ET.register_namespace("", SITEMAP)
    ET.register_namespace("image", IMAGE)
    tree = ET.Element(f"{{{SITEMAP}}}urlset")
    rows = []
    for path in paths:
        file = root / path
        fort = fort_by_path.get(path)
        pics = galleries.get(fort["slug"], []) if fort else []
        last_modified = revisions.get(path, "")
        doc, row = metadata(file.read_text(encoding="utf8"), base, path, fort, pics,
                            last_modified, config.get("adsense_publisher"))
        # The vast majority of internal links point to directory indexes. Link directly
        # to those directories on both Cloudflare and ordinary static HTTP servers.
        doc = re.sub(r'(?<=href=")([^":?#]*?/)index\.html(?=["?#])', r'\1', doc)
        if 'href="sitemap.html"' not in doc and 'href="../sitemap.html"' not in doc and 'href="../../sitemap.html"' not in doc:
            pre = "../" * len(PurePosixPath(path).parent.parts)
            link = f'<a href="{pre}sitemap.html">Site directory</a>'
            doc = doc.replace('<div class="footer-bottom">', '<div class="footer-bottom">' + link, 1)
        file.write_text(doc, encoding="utf8")
        rows.append(row)
        node = ET.SubElement(tree, f"{{{SITEMAP}}}url")
        ET.SubElement(node, f"{{{SITEMAP}}}loc").text = row["canonical_url"]
        if last_modified:
            ET.SubElement(node, f"{{{SITEMAP}}}lastmod").text = last_modified
        for image_url in dict.fromkeys(p["file"] for p in pics):
            image = ET.SubElement(node, f"{{{IMAGE}}}image")
            ET.SubElement(image, f"{{{IMAGE}}}loc").text = urljoin(base, image_url)
    # Link users to the official PDF via its contextual and attributed brochure page.
    ET.indent(tree, space="  ")
    ET.ElementTree(tree).write(root / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    # Lightweight alternate sitemap excludes image extensions for crawler diagnosis.
    simple = ET.Element(f"{{{SITEMAP}}}urlset")
    for row in rows:
        if row["path"] not in fort_by_path: continue
        node = ET.SubElement(simple, f"{{{SITEMAP}}}url")
        ET.SubElement(node, f"{{{SITEMAP}}}loc").text = row["canonical_url"]
        if row["last_modified"]: ET.SubElement(node, f"{{{SITEMAP}}}lastmod").text = row["last_modified"]
    ET.indent(simple, space="  ")
    ET.ElementTree(simple).write(root / "sitemap-forts.xml", encoding="utf-8", xml_declaration=True)
    (root / "sitemap-test.txt").write_text("\n".join(row["canonical_url"] for row in rows)+"\n", encoding="utf-8")
    (root / "robots.txt").write_text("User-agent: *\nAllow: /\n\nSitemap: " + urljoin(base, "sitemap.xml") + "\n", encoding="utf8")
    fix_not_found(root)
    redirects(root, set(paths))
    reports = root / "reports"
    reports.mkdir(exist_ok=True)
    (reports / "seo-inventory.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf8")
    with (reports / "seo-inventory.csv").open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    status = {"pages": len(rows), "fort_pages": len(forts), "image_entries": sum(len(n.findall(f"{{{IMAGE}}}image")) for n in tree),
              "production_url": base, "canonical_and_sitemap_ready": True}
    (reports / "seo-status.json").write_text(json.dumps(status, indent=2), encoding="utf8")
