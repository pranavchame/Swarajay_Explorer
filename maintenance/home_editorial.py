"""Compose the photographic masthead around the original homepage sections."""
from html import escape
import re

SCENES = (
    ("rajgad", "Rajgad", "Suvela Machi", "A narrow green ridge disappears into cloud at Rajgad."),
    ("raigad", "Raigad", "Nagarkhana", "The stone gateway of the Nagarkhana at Raigad."),
    ("pratapgad", "Pratapgad", "The hilltop defences", "A saffron flag above the bastions and slopes at Pratapgad."),
)

def render(data, gallery, events, original_home_html):
    forts = {fort["slug"]: fort for fort in data}
    first = forts[SCENES[0][0]]
    credit = first["image_credit"]
    choices = []
    suggestions = "".join(f'<option value="{escape(f["name"], quote=True)}">' for f in data)
    for i, (slug, name, subject, alt) in enumerate(SCENES):
        fort = forts[slug]
        source = fort["image_credit"]
        fields = {
            "image": fort["image"], "thumbnail": fort["thumbnail"], "alt": alt,
            "name": name, "subject": subject, "district": fort["district"],
            "url": fort["url"], "artist": source["artist"], "source": source["source"],
            "license": source["license"], "license-url": source["license_url"],
        }
        attrs = " ".join(f'data-{key}="{escape(str(value), quote=True)}"' for key, value in fields.items())
        choices.append(f'<button type="button" {attrs} aria-label="Show {escape(subject)} at {name}" aria-pressed="{str(i == 0).lower()}"><img src="{fort["thumbnail"]}" width="60" height="42" loading="lazy" alt=""></button>')

    hero = f'''<section class="cinema-hero atlas-hero" aria-label="Maharashtra fort atlas">
    <div class="cinema-photo"><img id="scene-photo" src="{first["image"]}" srcset="{first["thumbnail"]} 600w, {first["image"]} 1280w" sizes="100vw" alt="{SCENES[0][3]}" width="1280" height="854" fetchpriority="high"></div>
    <div class="cinema-scrim"></div><div class="wrap atlas-hero-grid">
    <div class="cinema-content"><p class="atlas-kicker"><span></span>MAHARASHTRA FORT ATLAS</p>
    <h1>Some stories<br>are written<br><em>in stone.</em></h1>
    <p>Walk the ridges. Follow the sea walls.<br>Discover the forts that shaped Swarajya.</p>
    <div class="hero-actions"><a class="button" href="forts.html">Explore forts</a><a class="text-button" href="maps.html">Open the map</a></div>
    <form class="cinema-search" action="forts.html" role="search"><label class="atlas-sr" for="home-search">Search forts by name, district or city</label><div><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/></svg><input id="home-search" name="q" type="search" placeholder="Fort, district or city" list="fort-suggestions"><datalist id="fort-suggestions">{suggestions}</datalist><button type="submit">Search</button></div></form></div>
    <div class="scene-note"><span class="scene-label">IN THE FRAME</span><div aria-live="polite" aria-atomic="true" class="scene-info"><a class="scene-link" href="{first["url"]}"><strong data-scene-name>Rajgad</strong><span class="atlas-open" aria-hidden="true">↗</span></a>
    <p><span data-scene-subject>Suvela Machi</span> · <span data-scene-district>{escape(first["district"])}</span></p>
    <small><a data-scene-credit href="{escape(credit["source"],quote=True)}">{escape(credit["artist"])}</a> · <a data-scene-license href="{escape(credit["license_url"],quote=True)}">{escape(credit["license"])}</a></small></div>
    <div class="scene-choices" role="group" aria-label="Featured fort photographs" hidden>{''.join(choices)}</div></div>
    </div></section>'''
    result = re.sub(r'<section class="cinema-hero".*?</section>', lambda _: hero, original_home_html, count=1, flags=re.S)
    # Keep measurable catalogue totals visible and useful as navigation.
    result = result.replace("fort stories</p>", "fort &amp; fortification records</p>")
    result = result.replace("Six places. <em>Endless discovery.</em>", "The essential <em>forts.</em>")
    result = result.replace("Details that <em>hold history.</em>", "Read the <em>stonework.</em>")
    result = result.replace('href="gallery.html">Photo journal', 'href="field-journal.html">Lohagad photo study')
    result = result.replace("01 / RAIGAD · THE ROYAL CAPITAL", "RAIGAD · THE ROYAL CAPITAL").replace("02 / SINDHUDURG ↗", "SINDHUDURG")
    shelf = '''<nav class="atlas-paths wrap" aria-label="Fort collections"><a href="unesco.html"><small>WORLD HERITAGE</small><span>The UNESCO forts</span></a><a href="fort-guides.html"><small>FIELD GUIDES</small><span>Forts near your city</span></a><a href="field-journal.html"><small>PHOTO JOURNAL</small><span>Lohagad from above</span></a><a href="history.html"><small>HISTORY</small><span>Maratha timeline</span></a></nav>'''
    return result.replace('<section class="wrap section editorial-intro">', shelf+'<section class="wrap section editorial-intro">', 1)
