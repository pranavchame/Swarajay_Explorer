"""Render the photo journal from credited local gallery assets."""
import hashlib
import json
from html import escape
from pathlib import Path


FEATURE = "assets/images/galleries/6503fef0f7a68b.webp"
PLATES = (
    ("sinhagad", "7db3ef8128098a.webp", "Kalyan Darwaza",
     "A pointed stone arch sits between two rounded walls. From below, the doorway almost disappears in their shadow.",
     "The Kalyan gateway framed by high rounded walls at Sinhagad.", 1600, 1200, 600),
    ("vijaydurg-fort", "b9ca9753b87598.webp", "A gateway beside the sea",
     "Look down between the walls at Vijaydurg. The passage turns in on itself while the shoreline runs just beyond the outer wall.",
     "High view of Vijaydurg’s winding gateway and the water beyond.", 1600, 1200, 600),
    ("nagardhan", "f1cd9dd1058585.webp", "The entrance to a shrine",
     "A carved stone frame interrupts a red wall at Nagardhan. The photographer identifies it as the entrance to the underground temple.",
     "Ornamented stone doorway in a red wall at Nagardhan Fort.", 1600, 1200, 600),
    ("murud-janjira", "trek-de3a366406cde1bb.webp", "Water inside Janjira",
     "The water in this view is inside the island fort. Trace the masonry edge of the reservoir beneath the trees.",
     "Water reservoir set below the surrounding masonry at Murud-Janjira.", 700, 500, 600),
    ("visapur-fort", "a8b409649529c9.webp", "A wall along the ridge",
     "A rounded parapet fills the foreground at Visapur. Follow its upper edge into the distance to see how the rampart follows the hillside.",
     "Visapur’s stone rampart descends along a green ridge.", 900, 1200, 337),
    ("alang-fort", "327baed6b96363.webp", "The last light at Alang",
     "The sun settles above overlapping ridges in this view from Alang. The hills nearest the camera have already fallen into silhouette.",
     "The setting sun above the Sahyadri ridgelines seen from Alang.", 1600, 1200, 600),
)


def credit(photo):
    source = escape(photo["source"], quote=True)
    license_url = escape(photo["license_url"].replace("http://creativecommons.org", "https://creativecommons.org"), quote=True)
    if "trekshitiz" in photo["source"].lower():
        return (f'<a href="{source}">Trekshitiz photo archive</a>. Photographer unnamed. '
                'Reproduced by permission recorded in the project archive. Resized as WebP.')
    return (f'<a href="{source}">{escape(photo["artist"])}, Wikimedia Commons</a> · '
            f'<a href="{license_url}">{escape(photo["license"])}</a>. Resized as WebP.')


def build(root, page, data):
    root = Path(root)
    attributions = json.loads((root / "data/gallery-attribution.json").read_text(encoding="utf-8"))
    forts = {fort["slug"]: fort for fort in data}
    hero = next(photo for photo in attributions["lohagad"] if photo["file"] == FEATURE)
    caption = "The approach at Lohagad seen from above, by Swayamjeet201, 21 August 2016."
    plates = []
    for slug, filename, title, caption_text, alt, width, height, thumb_width in PLATES:
        photo = next(item for item in attributions[slug] if Path(item["file"]).name == filename)
        fort = forts[slug]
        title_alt = escape(alt, quote=True)
        expanded = escape(alt + " Photograph by " + photo["artist"] + ".", quote=True)
        plates.append(f'''<article class="field-plate">
          <button type="button" class="gallery-open field-image" data-image="{photo['file']}" data-caption="{expanded}" aria-label="Enlarge photograph of {escape(title, quote=True)}">
            <img src="{photo['thumbnail']}" srcset="{photo['thumbnail']} {thumb_width}w, {photo['file']} {width}w" sizes="(max-width: 620px) 94vw, (max-width: 1020px) 46vw, 365px" width="{width}" height="{height}" alt="{title_alt}" loading="lazy" decoding="async">
          </button>
          <div class="field-plate-text"><p class="field-place">{escape(fort['district'])} district</p>
            <h3>{escape(title)}</h3><p>{escape(caption_text)}</p>
            <a class="field-record" href="forts/{slug}/">Explore {escape(fort['name'])}</a>
            <p class="field-credit">{credit(photo)}</p></div></article>''')
    body = f'''<article class="field-journal wrap">
      <nav aria-label="Breadcrumb" class="field-crumb"><a href="./">Home</a> / <a href="gallery.html">Gallery</a> / Field journal</nav>
      <header class="field-intro"><p class="field-place">Architectural field journal</p>
        <h1>A fort, seen <em>from above.</em></h1>
        <p>Stand above the approach to Lohagad and the stonework takes on a different shape. A passage, a flight of steps and a curved wall fit together in a single frame.</p></header>
      <section aria-labelledby="lohagad-title" class="field-study">
        <figure><div class="field-frame"><img src="{hero['file']}" srcset="{hero['thumbnail']} 600w, {hero['file']} 1600w" sizes="(max-width: 850px) 96vw, 65vw" width="1600" height="1200" alt="View down onto a straight stone passage, steps on the left and a curved fortified wall at Lohagad." fetchpriority="high">
          <span class="field-pin field-pin-a" aria-hidden="true">A</span><span class="field-pin field-pin-b" aria-hidden="true">B</span><span class="field-pin field-pin-c" aria-hidden="true">C</span></div>
          <figcaption><span>{caption}</span><span class="field-credit">{credit(hero)} Annotation overlay by Swarajya Explorer under the same licence.</span>
          <a class="field-record" href="{hero['file']}">Open the unmarked photograph</a></figcaption></figure>
        <div class="field-notes"><p class="field-place">Lohagad · Pune district</p><h2 id="lohagad-title">Reading the approach</h2>
          <dl><dt><b>A</b> Stone passage</dt><dd>In the centre, parallel walls enclose a paved approach. Follow it towards the opening at the far end.</dd>
            <dt><b>B</b> Flight of steps</dt><dd>Immediately to the left, individual treads appear between the two walls.</dd>
            <dt><b>C</b> Curved wall</dt><dd>Across the top, the outer parapet bends around the enclosure. Narrow openings punctuate its face.</dd></dl>
          <p>Lohagad has four named gateways. The photographer identifies the viewpoint as Lohagad but gives no individual gate name.</p>
          <a class="field-source" href="https://maharashtratourism.gov.in/fort/lohagad/">Official fort guide · Maharashtra Tourism</a>
          <a class="field-record" href="forts/lohagad/">Read the Lohagad fort record</a></div>
      </section>
      <section class="field-collection" aria-labelledby="plates-title"><div class="field-collection-head"><h2 id="plates-title">Through the fort walls</h2><p>Look closer at the gates, sacred spaces and landscapes of six forts. Select a photograph to enlarge it.</p></div>
        <div class="field-grid">{''.join(plates)}</div></section>
      <p class="field-return"><a class="outline-button" href="gallery.html">Browse the full photo gallery</a></p>
    </article>'''
    html = page("Lohagad from above and Maharashtra fort architecture in photographs",
                "Read an annotated high-angle photograph of Lohagad, then explore the gates, reservoir, temple entrance and ramparts of six Maharashtra forts.",
                body, active="Gallery", ogimage=FEATURE)
    css = "css/photo-field.css"
    digest = hashlib.sha256((root / css).read_bytes()).hexdigest()[:10]
    html = html.replace("</head>", f'<link rel="stylesheet" href="{css}?v={digest}"></head>')
    (root / "field-journal.html").write_text(html, encoding="utf-8")
