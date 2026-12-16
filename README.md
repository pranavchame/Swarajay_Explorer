# Swarajya Explorer

Swarajya Explorer is a digital guide to Maharashtra’s forts and Maratha history, created by Pranav Vinod Chame. Explore 400 fort and fortification records across 34 districts through source-referenced guides, credited photography, historical timelines and an interactive map.

[Visit the website](https://swarajayexplorer.pages.dev/) · [Explore the forts](https://swarajayexplorer.pages.dev/forts) · [Open the map](https://swarajayexplorer.pages.dev/maps) · [Browse the site directory](https://swarajayexplorer.pages.dev/sitemap)

The December 14 expansion adds 116 source-listed records to the main database, of which 16 have site-specific source notes. The other 100 require independent identity and historical review. New records have no authenticated local photographs. Existing images remain unchanged. Full build and live deployment have not yet been confirmed.

## Development

The site uses HTML, CSS and JavaScript. The prebuilt site can run from a static server. Python 3.12 or newer is used to regenerate and validate it.

```sh
python scripts/build_site.py
python -m http.server 8000
```

Open `http://localhost:8000/`. Search and the map’s fort list work locally. Live map tiles depend on the MapTiler key’s allowed origins.

| Path | Purpose |
| --- | --- |
| `data/` | Fort records, historical sources and photo attribution |
| `forts/`, `districts/`, `collections/` | Generated fort guides, district directories and collections |
| `css/`, `js/`, `assets/` | Styles, interactions, photography and brand assets |
| `maintenance/` | Templates, SEO generation, editorial revision dates and validation |
| `reports/` | Catalogue coverage, validation results and release documentation |

Edit the source data, styles or templates, then rebuild. For substantial changes to a page, record the date in `maintenance/last-modified.json` so its structured metadata and sitemap agree. Update `site-config.json` only when the preferred public origin changes.

## Publishing

The repository root is the static output for the existing Cloudflare Pages project. A Git-integrated build can use framework preset **None**, build command `python scripts/build_site.py` and output directory `.`. See the [Cloudflare publishing guide](reports/SEO-and-Cloudflare.md#deploy-the-repository-on-the-existing-cloudflare-pages-project) for Direct Upload and production checks.

## Research and credits

Fort pages link to their sources and indicate research gaps. Per-photo credits live in `data/gallery-attribution.json` and `data/image-attribution.json`. See the [asset credits](reports/Original-asset-credits.md) for third-party licences and the [coverage inventory](reports/Catalogue-coverage.csv) for individual records.

## Photo and map evidence import

The Fort Evidence workflow searches Wikipedia's monument articles and their linked Wikimedia Commons collections for reusable photos. It adds only metadata-matched files with an explicit supported Creative Commons license, credits, source links and locally resized assets; unclear matches remain unfilled. Coordinates require a district match, monument article and non-duplicate coordinates. This is not a substitute for visual and historical review. The build must pass before the workflow can publish its results. See `reports/commons-import.json` after an import and `reports/photo-and-map-coverage.json` for the initial audit.

Search Console: submit `https://swarajayexplorer.pages.dev/sitemap.xml`. The lighter fort-only sitemap is `sitemap-forts.xml`; use it if the main XML is rejected. Google does not guarantee indexing or ranking. Preserve the Google ownership verification file.
