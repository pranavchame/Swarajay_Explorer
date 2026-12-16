"""Build the complete static site. Python is needed only by maintainers."""
from pathlib import Path
from html import escape as esc
from collections import Counter
import json, re, os, argparse, hashlib
ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/'data/forts.json').read_text(encoding='utf-8'))
ATTR=json.loads((ROOT/'data/image-attribution.json').read_text(encoding='utf-8'))
IMAGES={i['slug']:i for i in ATTR}
from enrichment import stars, recommend, detail, event_html
import edition
import v4_design as design
import v7_design as modern
import v8_content as content
GALLERY=json.loads((ROOT/"data/gallery-attribution.json").read_text(encoding="utf-8"))
EVENTS=json.loads((ROOT/"data/heritage-events.json").read_text(encoding="utf-8"))
import heritage_content
heritage_content.enrich(DATA)
edition.prepare(DATA,EVENTS)
for fort in DATA:
 fort['photo_count']=len(GALLERY.get(fort['slug'],[]))
ILL='assets/images/illustrations/sahyadri.webp'
for f in DATA:
 for key in ['best_season','duration','difficulty']:
  if f.get(key) and str(f[key]).lower().strip() in ['n/a','na','-','not available']:f[key]=None
 p=IMAGES.get(f['source_photo_slug']) or next(iter(GALLERY.get(f['slug'],[])),None)
 f['image']=p['file'] if p else ILL
 f['thumbnail']=p['thumbnail'] if p else ILL.replace('.webp','-600.webp')
 f['image_kind']='photograph' if p else 'illustration'
 f['image_credit']=p or None
 f['url']='forts/'+f['slug']+'/index.html'
 f['directions_url']='https://www.google.com/maps/dir/?api=1&destination='+str(f['latitude'])+','+str(f['longitude']) if f['latitude'] is not None else None
(ROOT/'data/forts.json').write_text(json.dumps(DATA,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'data/forts.js').write_text('window.FORTS='+json.dumps([edition.compact(f) for f in DATA],ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+';',encoding='utf-8')
COUNTS=Counter(f['district'] for f in DATA); VERIFIED=sum(f['latitude'] is not None for f in DATA)
css_sources=['main','responsive','upgrade','v4','experience','v7','notebook','editorial','theme']
(ROOT/'css/site.css').write_text('\n'.join((ROOT/'css'/ (name+'.css')).read_text(encoding='utf8') for name in css_sources),encoding='utf8')
ASSET_VERSIONS={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()[:10] for p in ROOT.rglob('*') if p.is_file() and p.suffix in ['.css','.js']}
def e(s):return esc(str(s if s is not None else ''),quote=True)
def ds(s):return re.sub('[^a-z0-9]+','-',s.lower()).strip('-')
def write(path,content):
 p=ROOT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(content,encoding='utf-8')
card=design.card
def header(pre,active):
 return modern.header(pre,active)

def footer(pre):
 return f'''<footer class="site-footer"><div class="footer-top"><div><a class="footer-brand" href="{pre}index.html"><img width="64" height="64" src="{pre}assets/brand/medallion-128.webp" alt="">Swarajya <em>Explorer</em></a><p>Every fort has a story.<br>Come discover yours.</p></div><div><h2>Keep exploring</h2><a href="{pre}forts.html">All {len(DATA)} forts</a><a href="{pre}notebook.html">My fort notebook</a><a href="{pre}fort-guides.html">City &amp; trek guides</a><a href="{pre}unesco.html">UNESCO collection</a><a href="{pre}field-journal.html">Photographic field notes</a><a href="{pre}maps.html">Interactive map</a><a href="{pre}districts.html">Browse districts</a></div><div><h2>Explore thoughtfully</h2><a href="{pre}about.html#responsible">Responsible visits</a><a href="{pre}sources.html">Sources & image credits</a><a href="{pre}tourism-brochure.html">Tourism fort brochure</a><a href="{pre}about.html#method">Our research approach</a><a href="https://www.instagram.com/pranavdecoded/">Instagram ↗</a><a href="mailto:pranavchame1@gmail.com">Email Pranav ↗</a></div></div><div class="footer-bottom"><span>© 2026 Swarajya Explorers · Created by Pranav Vinod Chame · Inspired by Tanshiq and Karan</span><button type="button" data-theme-toggle aria-pressed="false">Dark theme</button><button type="button" data-companion-toggle>Explorer companion</button><button type="button" data-motion-toggle aria-label="Reduce decorative animations" aria-pressed="false">Motion: On</button><a href="#top">Back to top ↑</a></div></footer>'''
def page(title,desc,body,pre='',active='',mapjs=False,structured=None,ogimage=None,seo_fort=None):
 keywords=content.general_keywords(title)
 if seo_fort:title,desc,keywords=content.fort_meta(seo_fort)
 if ogimage is None:ogimage=next(f['image'] for f in DATA if f['slug']=='rajgad')
 body=design.decorate(body,active,DATA) if active!="About" else body
 body=re.sub(r'<h2>Decorative artwork</h2>.*?<h2>Documentary photographs</h2>','<h2>Documentary photographs</h2>',body,flags=re.S)
 maphead=f'<link rel="stylesheet" href="{pre}assets/vendor/maptiler-sdk.css">' if mapjs else ''
 scripts=f'<script defer src="{pre}js/config.js"></script><script defer src="{pre}js/map.js"></script>' if mapjs else ''
 html=f'''<!doctype html><html lang="en" id="top"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>{e(title)} | Swarajya Explorers</title><meta name="description" content="{e(desc)}"><meta name="keywords" content="{e(keywords)}"><meta name="author" content="Pranav Vinod Chame"><meta name="robots" content="index,follow,max-image-preview:large"><meta name="twitter:title" content="{e(title)} | Swarajya Explorer"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{pre}{e(ogimage)}"><meta name="theme-color" content="#f8f5ee"><script src="{pre}js/theme.js"></script><script src="{pre}js/motion-settings.js"></script><meta property="og:title" content="{e(title)} | Swarajya Explorers"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:locale" content="en_IN"><meta property="og:site_name" content="Swarajya Explorers"><meta property="og:image" content="{pre}{e(ogimage)}"><meta name="twitter:card" content="summary_large_image"><link rel="icon" href="{pre}assets/brand/medallion-32.png" sizes="32x32"><link rel="apple-touch-icon" href="{pre}assets/brand/medallion-180.png"><link rel="stylesheet" href="{pre}css/site.css">{maphead}{('<script type="application/ld+json">'+json.dumps(structured,ensure_ascii=False).replace('</','<\\/')+'</script>') if structured else ''}<script defer src="{pre}data/forts.js"></script><script defer src="{pre}js/main.js"></script><script defer src="{pre}js/search.js"></script><script defer src="{pre}js/motion.js"></script><script defer src="{pre}js/notebook.js"></script><script defer src="{pre}js/experience.js"></script><script defer src="{pre}js/navigation.js"></script><script defer src="{pre}js/mascot-loader.js" data-mascot-src="{pre}js/mascot.js"></script>{scripts}</head><body>{header(pre,active)}<main id="main">{body}</main>{footer(pre)}<dialog id="lightbox" aria-label="Photo viewer"><div class="lightbox-tools"><button type="button" class="photo-prev" aria-label="Previous photo">←</button><button type="button" class="photo-next" aria-label="Next photo">→</button><button type="button" class="photo-zoom">Zoom</button><button type="button" class="photo-fullscreen">Fullscreen</button></div><button class="lightbox-close" aria-label="Close photo viewer">Close ×</button><img alt=""><p></p><div class="lightbox-thumbnails" aria-label="Photo thumbnails"></div></dialog></body></html>'''

 def version_asset(match):
  url=match[2];key=url[len(pre):] if pre and url.startswith(pre) else url
  return match[1]+'="'+url+('?v='+ASSET_VERSIONS[key] if key in ASSET_VERSIONS else '')+'"'
 if not ('data-directory' in body or 'id="fort-map"' in body or 'id="notebook"' in body):
  html=html.replace(f'<script defer src="{pre}data/forts.js"></script>','')
 if 'data-directory' not in body:
  html=html.replace(f'<script defer src="{pre}js/search.js"></script>','')
 if active=='Home':html=html.replace('</head>','<script defer src="js/hero.js"></script></head>')
 html=html.replace('Swarajya Explorers','Swarajya Explorer')
 return re.sub(r'(href|src)="([^"?]+\.(?:css|js))"',version_asset,html)

def intro(kicker,title,copy):return f'<section class="page-intro wrap"><p class="eyebrow">{kicker}</p><h1>{title}</h1><p class="lead">{copy}</p></section>'
import home_editorial
home=home_editorial.render(DATA,GALLERY,EVENTS,design.home(DATA,GALLERY,EVENTS))
atlas_banner="<section class=\"wrap section\"><p class=\"eyebrow\">NEW · HERITAGE ATLAS</p><h2>Explore the forts beyond the familiar.</h2><p>Browse published fort guides, additional district-wise research leads, photo coverage and the history of Maratha resistance.</p><p><a class=\"button\" href=\"heritage-atlas.html\">Open Heritage Atlas</a></p></section>"
home+=atlas_banner
photo_ready=sum(f['photo_count']>=2 for f in DATA)
coverage=f'<section class="wrap section"><h2>Catalogue coverage</h2><p>{photo_ready} of {len(DATA)} records have at least two credited photographs; {VERIFIED} have source-referenced monument coordinates. Inventory-only records require independent review.</p><p><a href="forts.html?collection=photos2">Browse two-photo guides</a> · <a href="forts.html?collection=photos_pending">Browse photography gaps</a> · <a href="maps.html?collection=unmapped">Browse locations needing evidence</a></p></section>'
home+=coverage
write('index.html',page('Maharashtra forts, stories & adventures','Discover Maharashtra’s forts with sourced histories, genuine photographs, district guides and an interactive fort map.',home,active='Home'))
def controls(district=None):
 return edition.controls(f'''<form id="filters" class="filters" role="search"><div class="filter-search"><label for="search">Search forts</label><input id="search" name="q" type="search" placeholder="Name, alternate name, district or region" list="directory-suggestions"><datalist id="directory-suggestions">{''.join('<option value="'+e(f['name'])+'">' for f in DATA)}</datalist></div><div><label for="district">District</label><select id="district" name="district"><option value="">All districts</option>{''.join('<option'+(' selected' if d==district else '')+'>'+e(d)+'</option>' for d in sorted(COUNTS))}</select></div><div><label for="region">Region</label><select id="region" name="region"><option value="">All regions</option>{''.join('<option>'+e(r)+'</option>' for r in sorted(set(f['region'] for f in DATA)))}</select></div><div><label for="type">Fort type</label><select id="type" name="type"><option value="">All types</option>{''.join('<option>'+e(t)+'</option>' for t in sorted(set(f['type'] for f in DATA)))}</select></div><div><label for="difficulty">Trek grade</label><select id="difficulty" name="difficulty"><option value="">All grades</option><option>Easy</option><option>Moderate</option><option>Difficult</option><option>Very Difficult</option><option value="unknown">Not documented</option></select></div><div><label for="sort">Sort by</label><select id="sort" name="sort"><option value="name">Name A–Z</option><option value="district">District</option></select></div><label>Visit recommendation<select name="recommendation"><option value="">All recommendations</option><option>Visit</option><option>Recommended</option><option>Must Visit</option><option>Most Recommended</option></select></label><label class="check-label"><input type="checkbox" id="saved-only"> Saved forts</label><button type="reset" class="clear-button">Clear filters ↺</button></form>''')
def directory(district=None,pre=''):
 subset=sorted((f for f in DATA if not district or f['district']==district),key=edition.rank)
 return intro('FOLLOW YOUR CURIOSITY',e(district)+' forts' if district else 'Find your next <em>adventure.</em>',f'Explore {len(subset)} fort and fortification records'+(' in '+e(district) if district else ' across Maharashtra')+'. Start with familiar forts or filter by district, landscape and architecture. The default order is an editorial selection of major forts, followed by visit recommendation and name.')+f'''<section class="wrap directory" data-directory data-fixed-district="{e(district or '')}">{edition.toolsbar(pre)}{controls(district)}<div class="results-bar"><p id="results-count" role="status" aria-live="polite">{len(subset)} forts to explore</p><a href="{pre}maps.html{('?district='+urllib_quote(district)) if district else ''}" class="plain-link">Explore on map ⌖</a></div><div id="results" class="card-grid">{''.join(card(f,pre) for f in subset[:18])}</div><div id="no-results" class="empty-state" hidden><h2>No forts found</h2><p>Try another name or clear a filter to explore more places.</p><button id="empty-clear" class="outline-button">Clear all filters</button></div><button id="load-more" class="outline-button load-more" hidden>Show more forts</button><noscript><p>Browse the <a href="{pre}sitemap.html">complete fort index</a> or enable JavaScript for all filters.</p></noscript><p class="data-note">Trek grades are source descriptions, not current safety assessments. Missing details are shown as undocumented. <a href="{pre}about.html#method">Read our research approach</a>.</p></section>'''
from urllib.parse import quote as urllib_quote
write('forts.html',page('Explore all Maharashtra forts',f'Search {len(DATA)} Maharashtra forts by name, district, region, type and documented trek grade.',directory()+coverage+atlas_banner,active='Explore forts'))
for d in sorted(COUNTS):write('districts/'+ds(d)+'/index.html',page(d+' forts',f'Explore {COUNTS[d]} forts in {d}, Maharashtra, with history, photographs and map locations.',directory(d,'../../'),pre='../../',active='Districts'))
distpage=intro('A DIFFERENT STORY IN EVERY DIRECTION','Explore by <em>district.</em>',f'{len(COUNTS)} districts represented in this catalogue.')
for region in sorted(set(f['region'] for f in DATA)):
 districts=[d for d in sorted(COUNTS) if any(f['district']==d and f['region']==region for f in DATA)]
 distpage+='<section class="wrap section"><p class="eyebrow">'+e(region)+'</p><div class="district-grid">'+''.join('<article class="district-tile"><span>'+str(COUNTS[d])+' records</span><h2>'+e(d)+'</h2><p>'+e(', '.join(f['name'] for f in DATA if f['district']==d)[:110])+'</p><p><a href="districts/'+ds(d)+'/index.html">Browse forts ↗</a> · <a href="maps.html?district='+urllib_quote(d)+'">View on map ⌖</a></p></article>' for d in districts)+'</div></section>'
write('districts.html',page('Maharashtra forts by district','Browse district guides to forts in the Konkan, Sahyadris, Vidarbha, Marathwada and western Maharashtra.',distpage,active='Districts'))
city_control='<label>Nearby city<select name="city"><option value="">All documented cities</option>'+''.join('<option>'+e(city)+'</option>' for city in sorted({f['nearest_city'] for f in DATA if f.get('nearest_city')}))+'</select></label>'
mapbody=intro('ONE MAP. HUNDREDS OF STORIES.','Find your way into <em>history.</em>',f'Explore {VERIFIED} source-referenced fort locations. Select a result or a marker to begin.')+f'''<section class="wrap map-section">{controls().replace('<label class="check-label">',city_control+'<label class="check-label">')}<div class="map-layout"><aside class="map-sidebar" aria-label="Fort map search results"><p id="results-count" role="status" aria-live="polite"></p><div id="map-results"></div></aside><div class="map-column"><div id="fort-map" aria-label="Interactive Maharashtra fort map" role="region"></div><p id="map-status" class="map-status" role="status">Loading the fort map…</p><div class="map-legend"><span><i></i> Fort location</span><span><i class="selected"></i> Selected fort</span><span>Numbered circles group nearby forts. Zoom in to explore.</span></div></div></div><noscript><p>Enable JavaScript for the interactive map, or <a href="forts.html">browse every fort in the static directory</a>.</p></noscript><p class="data-note">Coordinates follow the linked geographical sources and are not a field survey. Pins identify monuments, not trailheads. Forts with missing or conflicting locations remain searchable but are not plotted. <a href="sources.html">Sources and credits</a>.</p></section>'''
write('maps.html',page('Interactive Maharashtra fort map','Explore Maharashtra forts on a searchable MapTiler outdoor and terrain map with fort details and directions.',mapbody,active='Fort map',mapjs=True))
def fact(label,value):return f'<div><dt>{e(label)}</dt><dd>{e(value or "Not documented")}</dd></div>'
for f in DATA:
 pre='../../'
 body=edition.fort_details(f,design.fort(f,DATA,GALLERY,EVENTS))
 body=body.replace('<section id="references"',content.section(f)+'<section id="references"')
 if f.get('catalogue_tier'):
  status='Source overview' if f.get('history') else 'Inventory-listed; identity and chronology pending review'
  if f['photo_count']<2:status+='; photographic coverage incomplete'
  body=body.replace('<section id="fort-history"', '<p class="wrap data-note">'+e(status)+'</p><section id="fort-history"',1)
  body=body.replace('<div class="photography-pending">','<div class="photography-pending"><p><a href="'+e(f['photo_research_url'])+'">Research photographs in Wikimedia Commons ↗</a></p>',1)
 schema={'@context':'https://schema.org','@type':'LandmarksOrHistoricalBuildings','name':f['name'],'description':f['history'] or f['significance'],'address':{'@type':'PostalAddress','addressRegion':'Maharashtra','addressLocality':f['district'],'addressCountry':'IN'},'sameAs':[r['url'] for r in f['references']]}
 if f['latitude'] is not None:schema['geo']={'@type':'GeoCoordinates','latitude':f['latitude'],'longitude':f['longitude']}
 write(f['url'],page(f['name']+' — history & visitor guide',f['significance']+' Explore history, source notes, photographs and location.',body,pre,active='Explore forts',structured=schema,ogimage=f['image'],seo_fort=f))
about=modern.about(DATA,VERIFIED)
write('about.html',page('About & connect','Meet Swarajya Explorer, creator Pranav Vinod Chame, our purpose, research approach and contact details.',about,active='About',ogimage=next(f['image'] for f in DATA if f['slug']=='pratapgad')))
used={f['source_photo_slug'] for f in DATA if f['image_kind']=='photograph'}
sources=intro('GIVE THE STORY ITS SOURCES','Research & <em>image credits.</em>','Explore the sources behind the catalogue, and meet the photographers whose work brings these landscapes closer.')+f'''<article class="wrap prose section"><h2>Historical and geographical sources</h2><p>Each fort page links its own source account. The catalogue uses structured geographical facts from the English Wikipedia fort articles, with source URLs preserved in <a href="data/forts.json">the fort database</a>. Historical entries combine original editorial summaries, short encyclopaedic notes and attributed Trekshitiz guide extracts used under the permission stated by the project owner. Exact tenures remain unverified where the sources do not establish them.</p><ul><li><a href="https://en.wikipedia.org/wiki/List_of_forts_in_Maharashtra">Wikipedia — List of forts in Maharashtra</a></li><li><a href="https://whc.unesco.org/en/list/1739/">UNESCO — Maratha Military Landscapes of India</a></li><li><a href="https://trekshitiz.com/fort_information.php">Trekshitiz — additional field and trekking research</a></li></ul><p>Review date: 14 November 2026. Individual records distinguish unknown details. Original ZIP photographs with unclear reuse rights or mismatched fort identities were not republished.</p><h2>Decorative artwork</h2><p>“Imagined Sahyadri fortress at dawn” — original AI-generated artwork made for this project using OpenAI’s built-in image generation tool. It depicts no named fort. Resized WebP versions are included locally. The generation prompt is recorded in LICENSES.md.</p><h2>Documentary photographs</h2><p>Wikimedia photographs retain their individual licences. Trekshitiz photographs are included under full permission confirmed by the project owner on 15 November 2026; no Creative Commons licence is asserted for those images. Where the source does not name an individual photographer, the archive is credited without inventing a name. Photographs are resized and converted to WebP. The applicable original license continues to apply. Image identity evidence is recorded in the gallery manifest. Article-linked categories and explicit fort-name associations are used; photographs have not been authenticated by a field survey. <a href="data/gallery-attribution.json">All gallery credits</a>. <a href="data/image-attribution.json">Download structured credits</a>.</p></article><section class="wrap credits-grid">'''+''.join(f'<article class="credit-item"><img src="{e(i["thumbnail"])}" width="600" height="400" loading="lazy" alt="{e(i["title"])}"><div><h2>{e(i["slug"].replace("-"," ").title())}</h2><p>{e(i["artist"])}</p><p><a href="{e(i["source"])}">Original source</a> · <a href="{e(i["license_url"] or i["source"])}">{e(i["license"])}</a></p></div></article>' for i in ATTR if i['slug'] in used)+'</section>'
sources+='<section class="wrap section"><h2>Maharashtra Tourism fort leaflet</h2><p><a href="tourism-brochure.html">Read the brochure guide and explore all 20 featured forts</a> · <a href="assets/documents/MH-Leaflet-Forts-Slides.pdf">Download the original PDF</a>.</p></section>'
write('tourism-brochure.html',page('Maharashtra Tourism Fort Brochure — 20 Heritage Destinations','Explore 20 Maharashtra forts featured in the Guardians of History tourism leaflet, with 14 attributed guides and the original downloadable PDF.',content.brochure_page(DATA)))
sources=sources.replace('<h2>Historical and geographical sources</h2>', '<h2>How to read a source label</h2><p>Official sources identify government publications and UNESCO records. Archaeological and primary historical sources document material remains or contemporary evidence. Academic works interpret that evidence. Encyclopaedic entries give orientation, and trekking field guides describe the approach as documented by their authors. Local tradition is identified separately when the evidence permits.</p><h2>Historical and geographical sources</h2>')
write('sources.html',page('Historical sources & photograph credits','Historical references, Wikimedia Commons photo credits and artwork attribution for Swarajya Explorers.',sources))

#historybody=intro('स्वराज्य · HISTORY','The story of <em>Swarajya.</em>','Explore the forts, decisions and people that shaped the Maratha state. With respect for Chhatrapati Shivaji Maharaj and Chhatrapati Sambhaji Maharaj.')+'<section class="wrap history-timeline">'+''.join(event_html(ev) for ev in EVENTS)+'</section>'
historybody=design.history(DATA,EVENTS)
historybody=historybody.replace('<section class="wrap history-explorer">','<section class="wrap history-explorer"><p><a class="collection-link" href="unesco.html">Read how the 12 UNESCO forts worked as a network</a></p>')
write('history.html',page('Maratha history & fort timeline','Sourced stories of the Maratha state, Chhatrapati Shivaji Maharaj and Chhatrapati Sambhaji Maharaj.',historybody,active='Maratha History'))
write('notebook.html',page('My fort notebook and comparison','Save Maharashtra forts, compare documented approaches and organise trip collections on your device.',edition.notebook()))
import photo_field,heritage_content
photo_field.build(ROOT,page,DATA)
heritage_content.build(ROOT,page,DATA)
write('gallery.html',page('Fort photography journal','Authentic fort galleries with source credits.',design.gallery_page(DATA,GALLERY).replace('<section class="wrap photo-journal">','<nav class="wrap discovery-tools" aria-label="Photography collections"><a href="field-journal.html">Field notes · gates, shrines and reservoirs</a><a href="unesco.html">UNESCO forts</a></nav><section class="wrap photo-journal">'),active='Gallery'))

write('404.html',page('Page not found','Return to the Swarajya Explorers fort directory.',intro('A DIFFERENT PATH','This path ends <em>here.</em>','Find your way back through the navigation above, or explore the fort directory.')+'<p class="wrap"><a class="button" href="forts.html">Explore forts ↗</a></p>'))
aliases_legacy={'contact.html':'about.html#connect','Homepage.html':'index.html','Maps.html':'maps.html','fortE.html':'forts.html','ahmdnagar.html':'districts/ahilyanagar/index.html','kholapur.html':'districts/kolhapur/index.html','kolhapur.html':'districts/kolhapur/index.html','nashik.html':'districts/nashik/index.html','palghar.html':'districts/palghar/index.html','pune.html':'districts/pune/index.html','raigad.html':'districts/raigad/index.html','raigad1.html':'forts/raigad/index.html','ratnagiri.html':'districts/ratnagiri/index.html','satara.html':'districts/satara/index.html','satar.html':'districts/satara/index.html','sindudurg.html':'districts/sindhudurg/index.html','sindudurga.html':'districts/sindhudurg/index.html','solapur.html':'districts/solapur/index.html','thane.html':'districts/thane/index.html'}
aliases_legacy.update(json.loads((ROOT/'data/legacy-redirects.json').read_text(encoding='utf8')))
for old,dest in aliases_legacy.items():
 if old in {f['url'] for f in DATA} or old in {'districts/'+ds(d)+'/index.html' for d in COUNTS}:continue
 if old.lower()==dest.lower():continue # Case-only aliases overwrite the real file on Windows.
 write(old,f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta http-equiv="refresh" content="0;url={dest}"><meta name="robots" content="noindex"><title>Moved | Swarajya Explorers</title></head><body><p>This page has moved. <a href="{dest}">Continue to Swarajya Explorers</a>.</p></body></html>')
write('.nojekyll','')
# Production URL can be supplied explicitly, by deployment environment, or site configuration.
import seo_publish
parser=argparse.ArgumentParser();parser.add_argument('--base-url');args=parser.parse_args()
paths=['history.html','gallery.html','index.html','forts.html','maps.html','districts.html','about.html','sources.html','tourism-brochure.html']+[f['url'] for f in DATA]+['districts/'+ds(d)+'/index.html' for d in COUNTS]
paths+=['field-journal.html','unesco.html','fort-guides.html','forts-near-pune.html','forts-near-mumbai.html','forts-near-nashik.html','forts-near-chhatrapati-sambhajinagar.html','notebook.html']
seo_publish.publish(ROOT,paths,DATA,args.base_url)
print('Generated',len(DATA),'fort pages,',len(COUNTS),'district guides; photos used',sum(f['image_kind']=='photograph' for f in DATA),'map locations',VERIFIED)
