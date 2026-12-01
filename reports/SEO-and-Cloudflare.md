# Search visibility, sharing and Cloudflare Pages

## What changed in this release

The repository uses `https://swarajayexplorer.pages.dev/` as the canonical production origin. The XML sitemap lists 329 public pages and 1,538 image entries. Editorial modification dates come from the revision inventory and agree with structured page data.

| Change in the website | Visitor or search benefit | Limit or trade-off |
|---|---|---|
| Canonical, Open Graph URL, breadcrumbs and XML locations agree on Cloudflare's actual clean route for each page | The homepage points to the origin, a top-level file such as `/about.html` to `/about`, and a guide such as `/forts/rajgad/index.html` to `/forts/rajgad/` | Google ultimately chooses its own canonical. Old file URLs continue working on Pages |
| Distinct fort titles and field-aware descriptions | Search snippets describe the district and actually available photographs, architectural notes, grade or location | Search engines may rewrite titles and snippets. Unknown facts stay out of snippets |
| Human-readable directory with district headings and every fort, plus XML sitemap and robots declaration | Every record has a static HTML path even when a directory initially renders a small set of cards | Search and filter permutations share the underlying page's canonical and are omitted from the sitemap |
| Full-size documentary image paths in an image sitemap, fort-specific sheet of credited images, ImageObject on photographed fort guides | Images have a discoverable page, source context and rights information where recorded | Rights attribution and the source archive remain authoritative. Identity and crop quality depend on the original photograph |
| Public branded JPEG previews, absolute social tags and large-image preview permission | WhatsApp, Facebook and other compatible apps can fetch a card without running JavaScript | A share app chooses its own crop and cache. Instagram does not guarantee link previews in captions. Google Discover appearance remains discretionary |
| BreadcrumbList, WebPage, WebSite and evidence-based historical landmark markup | Crawlers can associate the project, guide and actual place. Coordinates appear only where the record has them | Structured data describes content. It does not establish eligibility for a special result or third-party endorsement |
| Exact permanent redirects for spelling variants, old district pages and equivalent renamed guides | Existing links reach the corresponding content in one configured hop. Retired, unrepresented places receive a real 404 | The preview server may handle extension aliases differently from the production edge |
| Retained review dates and removed obsolete keyword metadata | Readers can inspect the provenance of a claim. Search copy describes identifiable places and sources | No fabricated review scores, popularity, search volumes or fresh dates |

### Search intent and competitor observations

These comparisons used publicly accessible editorial material. Search Console query data, Keyword Planner, paid volume estimates and commercial keyword-difficulty measurements were unavailable. The examples below describe subject relevance and gaps. Volume, competition and traffic gains remain unmeasured.

| Benchmark | Strong intent coverage | Application to Swarajya Explorer |
|---|---|---|
| Trekshitiz alphabetical fort catalogue | Named forts, alternate spellings, field routes, maps and local details | Index records by district and names. Retain the field-guide reference with the trek facts. Clearly show the gap when a route is undocumented |
| Maharashtra Tourism’s Rajgad guide | History, specific structures, seasonal context and approaches from Pune | Keep city, district, physical features and historical stories linked in the same guide. Source captions for named features invite more precise searches than a generic “fort photo” label |
| UNESCO’s serial-property entry | Official component set, geography across two states, shared significance | Use a dedicated collection for the listed forts and link components to the point of authority. Keep Maharashtra-only catalogue counts separate from the property's full scope |

Examples of relevant long-tail queries include **Rajgad Fort Pune history**, **Raigad Nagarkhana gate**, **Maratha Military Landscapes component forts**, and **Maharashtra forts by district**. Related guides and ordinary HTML links can answer these queries without producing a separate page for every spelling, weather condition or filter combination. Search snippets and historical anniversaries should reflect dated evidence. An annual event or current access condition requires its own source.

References: [Trekshitiz catalogue](https://trekshitiz.com/fort_information.php), [Maharashtra Tourism on Rajgad](https://maharashtratourism.gov.in/fort/rajgad/), [UNESCO property record](https://whc.unesco.org/en/list/1739/).

### Evaluation of experimental growth techniques

| Technique | Decision and reason | Reversibility and reputation risk |
|---|---|---|
| Generate pages from identifiable named monuments and source references | Applied to real catalogue records. Each has a district, an identity, a source and explicit gaps | Rebuild an individual entry after a correction. Reputation risk rises if basic records imply a more complete history than their sources establish |
| Curate a small set of geographic and thematic landing pages | Use distinct discovery questions and direct links to the relevant forts | Pages can be corrected or consolidated. Near-duplicate “best forts near…” permutations would create doorway risk |
| Optimize image previews and share text | Applied to genuine photographs and the owner's actual brand, with descriptive document titles | Rebuild a card after correcting identity or attribution. Social networks cache old previews independently |
| Buy traffic, generate backlinks, cloak pages, create numbered lists of search permutations, or simulate reviews | Excluded. These tactics provide no verified visitor information and conflict with the brief | Links and low-quality indexed pages can outlive a release, making reputation harm difficult to reverse |

Google guidance: [Canonical URLs](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls), [Sitemaps](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap), [Image discovery](https://developers.google.com/search/docs/appearance/google-images), [Discover](https://developers.google.com/search/docs/appearance/google-discover), [Spam policies](https://developers.google.com/search/docs/essentials/spam-policies).

## Deploy the repository on the existing Cloudflare Pages project

Use the existing `swarajayexplorer` project. Keep its configured production branch and prior deployment available for rollback.

| Setting | Value for a Git-integrated project |
| --- | --- |
| Framework preset | None |
| Root directory | Repository root |
| Build command | `python scripts/build_site.py` |
| Build output directory | `.` |
| Production origin | `https://swarajayexplorer.pages.dev/` |

For an existing Direct Upload project, run the build from the repository root and use Wrangler. Run the command from a clean release checkout. Replace `PRODUCTION_BRANCH` with the production branch shown in Cloudflare. The HTML verification file must remain in the site root with its exact name and contents.

```sh
python scripts/build_site.py
npx wrangler@4 pages deploy . --project-name=swarajayexplorer --branch=PRODUCTION_BRANCH
```

After a deployment, verify the live answers for `/robots.txt`, `/sitemap.xml`, `/sitemap` and a representative fort such as `/forts/rajgad/`. Check `/raigad1.html` redirects to the fort guide and an unknown route returns HTTP 404. In the existing Search Console property for the canonical HTTPS origin, use the Sitemaps report to check `sitemap.xml`.

[Cloudflare Direct Upload](https://developers.cloudflare.com/pages/get-started/direct-upload/) · [Cloudflare Git integration](https://developers.cloudflare.com/pages/configuration/git-integration/) · [Google Search Console verification](https://support.google.com/webmasters/answer/9008080) · [Google sitemap guidance](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap)

### MapTiler configuration

The JavaScript map uses a browser-visible MapTiler API key. In MapTiler Cloud, open **API keys**, edit the key in use or create a dedicated browser key, and set **Allowed HTTP origins** to `swarajayexplorer.pages.dev`. MapTiler expects domain names there. Add the exact preview domain only for an authorized preview. A separate local testing key can allow `localhost` or `127.0.0.1` as needed. Save changes in the MapTiler account. If replacing the key, update `js/config.js` in the source and rebuild. The key's account-side allowlist, quota and live tile responses cannot be established from the ZIP. After configuration, open the map from the allowed host and check clustering, a fort popup, roads and terrain. [MapTiler browser key guidance](https://docs.maptiler.com/guides/developer/credentials/api-key/).

### Privacy, caching and response policy

The homepage keeps the existing AdSense publisher association through a verification meta tag. The release does not run an advertising script. The shared policy restricts JavaScript to the release's origin, allows the local map worker to use a blob URL, and permits MapTiler network origins for maps. The policy accommodates CSS inline styles used by the map renderer and controls, plus Google Fonts for templates that load those fonts. The application denies framing and object embeds. Camera, microphone and location permissions are disabled. The map can be explored manually without requesting a visitor's position. The PDF remains a normal downloadable document. Assets have finite cache lifetimes so future editorial corrections can propagate. Third-party map and font services can receive network information when contacted.
