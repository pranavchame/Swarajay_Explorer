# Production SEO and redirect checks

The standalone check completed against the finished 284-fort catalogue. Run `python scripts/build_site.py` from the repository root to reproduce it. Its complete result is in `reports/production-check.json`.

| Checked in the delivered files | Result |
|---|---|
| 329 indexable pages | 329 distinct page titles, descriptions and canonical URLs. Every canonical matched its Open Graph URL, structured WebPage entity and XML location. All 329 dated entries matched the page’s `dateModified` value |
| 1,538 full-image sitemap entries | Every URL points to a shipped full-size file. This counts entries rather than asserting globally distinct photographic subjects |
| 284 fort records | All linked from the static HTML site index and supplied with a local, crawlable share image |
| 40 HTTP redirect rules | All were permanent exact rules, terminated at a canonical page, and resolved any destination fragment. No rule masked a canonical page and no chains or loops were found. Examples include the case variant for Maps, the old contact page, the Kolhapur district misspelling and the old Raigad profile link |
| Missing nested path | The error document declares noindex and uses path-independent asset and navigation references. A top-level 404.html is present for Pages |
| Security configuration | CSP, Referrer-Policy, Permissions-Policy, anti-framing and nosniff directives are present. The bundled SDK uses WebGL and a blob worker. Static inspection found no WebAssembly, .wasm, eval or new Function references in the vendored SDK. Its local JavaScript, blob workers and MapTiler origins have matching policy directives |
| Production ownership token | The existing Google Search Console verification HTML file was copied byte-for-byte from the previous repository version. The build skips verification files during page generation and indexing |

These are offline checks of the repository files. Live redirects, security headers, map-provider responses, Search Console ownership and social previews can be checked on the deployed origin.
