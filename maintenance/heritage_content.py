"""Source-backed reading collections for the static site. All paths are root-level."""
from hashlib import sha256
from html import escape as e
from pathlib import Path

UNESCO = 'https://whc.unesco.org/en/list/1739/'
ICOMOS = 'https://whc.unesco.org/document/222061'
DOSSIER = 'https://whc.unesco.org/en/list/1739/documents/'
MINISTRY = 'https://www.pib.gov.in/PressReleasePage.aspx?PRID=2152148'
TOURISM = 'https://maharashtratourism.gov.in/fort/'
LEAFLET = 'https://maharashtratourism.gov.in/wp-content/uploads/2024/08/MH-Leaflet-Forts-Slides.pdf'
GINGEE = 'https://viluppuram.nic.in/tourism/place-of-interest/'
CAVES = 'https://www.maharashtratourism.gov.in/wp-content/uploads/2024/08/MH-Cave-Map_compressed.pdf'
PALGHAR = 'https://palghar.gov.in/en/culture-heritage/'
NASHIK = 'https://maharashtratourism.gov.in/districts/nashik/'
ANTUR = 'https://gazetteers.maharashtra.gov.in/cultural.maharashtra.gov.in/english/gazetteer/Aurangabad%20District/ch11_kanhar.html'
DAULATABAD = 'https://chhatrapatisambhajinagar.maharashtra.gov.in/en/tourist-place/daultabad/'
BANDRA = 'https://indiacinehub.gov.in/index.php/location/bandra-fort'
VASAI = 'https://www.nma.gov.in/showfile.php?lang=2&level=2&lid=2073&ls_id=1670&nma_type=0'
ARCH = 'Archaeological source'
OFFICIAL = 'Official source'
STATE = 'Directorate of Archaeology and Museums, Maharashtra'
ASI = 'Archaeological Survey of India'

# Order and district names follow the inscribed site and the 2025 Lok Sabha reply.
# Each observation has its own source, independent from component status.
_COMPONENTS = [
    ('salher','Salher','Nashik','Hill fort',STATE,'Salher’s stone gateways overlooked the trading route towards Burhanpur in the north.',ICOMOS),
    ('shivneri','Shivneri','Pune','Hill fort',ASI,'The birthplace of Chhatrapati Shivaji Maharaj preserves rock-cut cisterns and Buddhist caves near Junnar.',ICOMOS),
    ('lohagad','Lohagad','Pune','Hill fort',ASI,'Overlooking the Bor Pass, Lohagad stored provisions and treasure. Visapur rises on the opposite hill.',ICOMOS),
    ('khanderi','Khanderi','Raigad','Island fort',STATE,'From this island the Marathas could observe shipping between the harbours of Bombay and Chaul.',ICOMOS),
    ('raigad','Raigad','Raigad','Hill fort',ASI,'The Maha Darwaja leads into a royal capital. In the audience court, the throne faces the Nagarkhana gateway.',LEAFLET),
    ('rajgad','Rajgad','Pune','Hill fort',STATE,'Shivaji Maharaj governed from Rajgad before moving the capital to Raigad. Fortified spurs spread out below its citadel.',ICOMOS),
    ('pratapgad','Pratapgad','Satara','Hill-forest fort',STATE,'The wooded ridge is the setting of the 1659 encounter between Shivaji Maharaj and Afzal Khan.',ICOMOS),
    ('suvarnadurg','Suvarnadurg','Ratnagiri','Island fort',ASI,'Off Harnai, massive stone ramparts enclose an island naval base. Its mainland neighbour is Kanakadurga.',LEAFLET),
    ('panhala-fort','Panhala','Kolhapur','Hill-plateau fort',ASI,'The Ambarkhana granaries and Andhar Bavadi well reveal how a plateau settlement stored food and water.',TOURISM+'panhala/'),
    ('vijaydurg-fort','Vijaydurg','Sindhudurg','Coastal fort',ASI,'Vijaydurg occupies a headland at the Vaghotan estuary. The harbour and surrounding walls sheltered naval activity.',ICOMOS),
    ('sindhudurg-fort','Sindhudurg','Sindhudurg','Island fort',ASI,'Off Malvan, the island walls enclose a shrine dedicated to Shivaji Maharaj. Boat access links the fort to the mainland.',TOURISM+'sindhudurg/'),
    ('gingee','Gingee','Viluppuram','Hill fort',ASI,'Walls connect three hilltop strongholds. Below the citadels, the Kalyana Mahal tower rises from a courtyard.',GINGEE),
]

UNESCO_FACTS = {
    slug: dict(name=name, district=district, landscape=landscape, authority=authority,
               fact=fact, source=source, classification=ARCH if source == ICOMOS else OFFICIAL)
    for slug,name,district,landscape,authority,fact,source in _COMPONENTS
}
UNESCO_SLUGS = frozenset(UNESCO_FACTS) - {'gingee'}

CITY_GUIDES = {
    'pune': {
        'city':'Pune','hero':'sinhagad',
        'lead':'Choose between Sinhagad’s battlefield, Rajgad’s former capital and the gates of the Bor Pass.',
        'note':'For a first visit, choose the part of a fort you want to see. Reaching a village, arriving below a gate and walking the whole summit are three different journeys.',
        'stops':[
            ('sinhagad','The battlefield above Pune','Also known as Kondhana, this hill fort is associated with Tanaji Malusare and the 1670 campaign. Start with the historical chapter, then locate the fort southwest of Pune on the map.',TOURISM+'sinhagad/'),
            ('rajgad','The ridges of a capital','Rajgad’s fortified lower terraces are called machis. Seen together with the citadel, they explain why a complete circuit takes more planning than a visit to a single gate.',ICOMOS),
            ('lohagad','A pass and a pair of forts','Lohagad and Visapur stand opposite one another near Lonavala. Maharashtra Tourism identifies the Malavli and Bhaja side for approaches. Choose a named approach when comparing travel options.',TOURISM+'lohagad/')],
        'chapter':('sinhagad-1670','Read the 1670 Sinhagad chapter')},
    'mumbai': {
        'city':'Mumbai','hero':'vasai-fort','lead':'Follow a shoreline shaped by the Portuguese port at Vasai, a watchtower at Bandra and the island strongholds north of Mumbai.',
        'note':'Choose a mainland walk or a crossing before making a shortlist. The nearest point on the shore may not be a passenger landing. Confirm boat operation locally for any island visit.',
        'stops':[
            ('bandra-fort','Bandra’s lookout over Mahim Bay','At Bandstand, Castella de Aguada marks a Portuguese watch position established in 1640. Its view across the bay helps explain the choice of site.',BANDRA),
            ('vasai-fort','A fortified town on the creek','Vasai held churches, convents, colleges and streets behind its walls. Chimaji Appa’s campaign brought this Portuguese centre into Maratha hands in 1739.',VASAI),
            ('arnala-fort','An island of walls and shrines','The Palghar district guide records several shrines within Arnala, including those of Bhavani Mata and Tryambakeshwar. The northern entrance is flanked by bastions.',PALGHAR)],
        'chapter':('chapter-1739-the-capture-of-vasai','Read the capture of Vasai')},
    'nashik': {
        'city':'Nashik','hero':'ankai-fort','lead':'Explore the Jain cave landscape at Ankai–Tankai, the devotional associations of Ramshej and the hill forts around Nashik.',
        'note':'Ankai and Tankai are neighbours, while the district’s other forts lie on separate ranges. Select one area on the map before choosing a starting village.',
        'stops':[
            ('ankai-fort','Two hills, one cave landscape','Maharashtra Tourism places Ankai–Tankai on its Jain cave map. Look at both fort records to understand the paired hills before examining the caves in their own cultural context.',CAVES),
            ('ramshej','A temple and a local tradition','The district tourism guide describes a shrine to Shri Ram and a tradition associating the hill with his exile. The shrine and its devotional tradition belong to a different type of evidence from the fort’s documented siege.',NASHIK),
            ('tringalwadi','A less familiar cave setting','The state’s cave inventory also identifies Tringalwadi as a Jain cave location. It offers another way to explore the area alongside its better-known forts.',CAVES)],
        'chapter':('chapter-1682-the-defence-of-ramshej','Read the defence of Ramshej')},
    'chhatrapati-sambhajinagar': {
        'city':'Chhatrapati Sambhajinagar','hero':'devagiri-daulatabad',
        'lead':'Start with Devagiri, also called Daulatabad, then trace the inscriptions of Antur in the wider district.',
        'note':'Daulatabad is the closer first outing. Antur is a separate rural destination. A catalogue pin locates the monument, so check access to the approach village before setting out.',
        'stops':[
            ('devagiri-daulatabad','The fort city of Devagiri','The district administration places Daulatabad about 16 km northwest of Chhatrapati Sambhajinagar. Its image record includes Chand Minar and an aerial view of the fort city.',DAULATABAD),
            ('antur-fort','Antur through its inscriptions','The district gazetteer records Persian inscriptions at the fort and a direction pillar south of it. It describes a bastioned enclosure and an arch inscribed with the name of Malik Ambar.',ANTUR)],
        'chapter':('chapter-1490-ahmadnagar-sultanate','Read the Ahmadnagar Sultanate chapter')}
}

def src(url, label=None):
    label = label or ('ICOMOS evaluation' if url == ICOMOS else 'Historical source')
    return f'<a class="hc-source" href="{e(url)}">{e(label)}</a>'

def link(path, text):
    return f'<a href="{e(path)}">{e(text)}</a>'

def crumb(parent=None):
    trail = link('index.html','Home') if not parent else link('index.html','Home')+' / '+link('fort-guides.html','Fort guides')
    return f'<nav class="wrap hc-breadcrumb" aria-label="Breadcrumb">{trail}</nav>'

def photo(f, hero=False):
    credit=f.get('image_credit') or {}
    if f.get('image_kind') != 'photograph' or not credit:
        return ''
    artist=(credit.get('artist') or 'Photographer unlisted').replace('Unknown authorUnknown author','Unknown author')
    licence=credit.get('license','')
    by=link(credit['source'],artist) if credit.get('source') else e(artist)
    rights=link(credit['license_url'],licence) if credit.get('license_url') else e(licence)
    srcset=e(f['thumbnail'])+' 600w, '+e(f['image'])+' 1200w'
    sizes='(min-width: 780px) 50vw, 100vw' if hero else '(min-width: 860px) 30vw, (min-width: 560px) 45vw, 100vw'
    loading='fetchpriority="high"' if hero else 'loading="lazy" decoding="async"'
    return (f'<figure class="hc-photo"><img src="{e(f["thumbnail"])}" srcset="{srcset}" sizes="{sizes}" '
            f'width="1200" height="800" alt="{e(f["name"])}" {loading}>'
            f'<figcaption>{by} · {rights}</figcaption></figure>')

def lead(kicker, title, desc, hero, parent=None):
    return (crumb(parent)+f'<section class="wrap hc-lead"><div><p class="eyebrow">{e(kicker)}</p>'
            f'<h1>{title}</h1><p class="lead">{e(desc)}</p></div>{photo(hero,True)}</section>')

def itemlist(items):
    return {'@context':'https://schema.org','@type':'ItemList','itemListElement':[{'@type':'ListItem','position':pos,'name':name,'url':url}
            for pos,(name,url) in enumerate(items,1)]}

def canonical_ref(f):
    return 'https://swarajayexplorer.pages.dev/'+f['url'].removesuffix('index.html')

def unesco_page(by):
    body=lead('World Heritage · inscribed 2025','Maratha military <em>landscapes.</em>',
              'Twelve forts form one World Heritage property. Eleven stand in Maharashtra. The twelfth, Gingee, extends the story to Tamil Nadu.',by['raigad'])
    body+=f'''<section class="wrap hc-essay"><h2>Why these forts belong together</h2>
<p>The Western Ghats separate the Konkan coast from the Deccan plateau. Controlling the passes meant controlling the movement of goods and people. The Marathas built, acquired and adapted forts across that terrain. A royal capital, an island base and a storehouse each did a different job within the network. {src(UNESCO,'UNESCO · official property record')}</p>
<p>UNESCO inscribed the series under criteria (iv) and (vi), recognising its architecture and its association with Swarajya, including ideas of self-rule and governance. {src(UNESCO,'Statement of Outstanding Universal Value')}</p></section>
<section class="wrap hc-section" id="components"><div class="hc-section-title"><h2>The twelve components</h2><p>Districts follow the Ministry of Culture’s parliamentary record. Each entry identifies the landscape and its conservation authority. {src(MINISTRY,'Ministry of Culture · component list')} · {src(UNESCO,'UNESCO · protection and management')}</p></div><div class="hc-grid">'''
    for slug,v in UNESCO_FACTS.items():
        f=by.get(slug)
        if f: media=photo(f)
        else: media='<div class="hc-gingee"><span>Tamil Nadu</span><strong lang="ta">செஞ்சி</strong></div>'
        route = f['url'] if f else GINGEE
        official = 'ASI' if v['authority']==ASI else 'Maharashtra archaeology directorate'
        body+=f'''<article id="{slug}" class="hc-card">{media}<div class="hc-card-content">
<p class="hc-loc">{e(v['district'])} · {e(v['landscape'])}</p><h3>{link(route,v['name'])}</h3>
<p>{e(v['fact'])} {src(v['source'],v['classification'])}</p>
<p class="hc-footnote">Protection · {e(official)}</p></div></article>'''
    return body+f'''</div></section><section class="wrap hc-essay"><h2>Protecting stone, earth and water</h2>
<p>On hill forts, rainwater must drain without undermining the masonry. At the shore, salt spray and waves wear down exposed stone. Conservation teams face different problems at a plateau settlement and on an island. The public dossier contains maps of the inscribed boundaries, the management plan and the advisory assessments. {src(ICOMOS,'ICOMOS · state of conservation')} · {src(DOSSIER,'UNESCO · documents and maps')}</p>
<p>Eight components come under the Archaeological Survey of India. Maharashtra’s archaeology directorate protects Salher, Rajgad, Pratapgad and Khanderi. {src(UNESCO,'UNESCO · legal protection')}</p>
<p class="hc-footnote">Research reviewed 30 November 2026. An independent guide to the inscription.</p>
<p>{link('history.html#raigad-coronation-1674','Read about the coronation at Raigad')} · {link('fort-guides.html','Choose a fort guide')}</p></section>'''

def city_page(by, slug, spec):
    body=lead('Weekend field guide','Forts near <em>'+e(spec['city'])+'.</em>',spec['lead'],by[spec['hero']],True)
    body+='<section class="wrap hc-section"><div class="hc-section-title"><h2>Choose a place to explore</h2><p>'+e(spec['note'])+'</p></div><div class="hc-grid">'
    for key,title,description,url in spec['stops']:
        f=by[key]
        body+=f'''<article class="hc-card">{photo(f)}<div class="hc-card-content"><p class="hc-loc">{e(f['district'])} district</p>
<h3>{link(f['url'],title)}</h3><p>{e(description)} {src(url,'Source')}</p>
<a class="hc-more" href="{e(f['url'])}">{e(f['name'])} fort record</a></div></article>'''
    nearest=sorted([f for f in by.values() if f.get('nearest_city')==spec['city'] and isinstance(f.get('city_distance_km'),(int,float)) and f['city_distance_km']<=80],
                   key=lambda f:(f['city_distance_km'],f['name']))[:8]
    chapter,label=spec['chapter']
    body+=f'</div></section><section class="wrap hc-essay"><h2>Compare the locations</h2><p>Approximate straight-line distances use the catalogue’s city reference point and monument coordinates. They help compare locations. A road journey or a ferry crossing can be much longer.</p><ul class="hc-distance">'
    for f in nearest:
        body+=f'<li>{link(f["url"],f["name"])} <span>{f["city_distance_km"]} km</span></li>'
    return body+f'</ul><p>{link("history.html#"+chapter,label)} · {link("maps.html","Open the Maharashtra fort map")}</p></section>'

def guide_page(by):
    body=lead('Editorial collections','A field guide to <em>Maharashtra’s forts.</em>',
              'Plan a weekend around one landscape, follow a ruler through two capitals or learn to recognise the working parts of a hill fort.',by['rajgad'])
    body+='<section class="wrap hc-section"><h2>Start from your city</h2><div class="hc-cities">'
    for slug,spec in CITY_GUIDES.items():
        body+=f'<article><h3>{link("forts-near-"+slug+".html",spec["city"])}</h3><p>{e(spec["lead"])}</p></article>'
    body+='</div></section><section class="wrap hc-essay"><h2>Follow Shivaji Maharaj through two capitals</h2><p>'
    body+=f'{link(by["rajgad"]["url"],"Rajgad’s fortified ridges")} held an early seat of government. At {link(by["raigad"]["url"],"Raigad")}, the throne court and marketplace show the scale of the later capital. Read the {link("history.html#raigad-coronation-1674","1674 coronation chapter")} alongside both records. {src(ICOMOS,"ICOMOS · royal centres")}</p>'
    body+=f'''<h2>Look beyond the walls</h2><dl class="hc-gloss">
<dt>Food and water</dt><dd>At {link(by['panhala-fort']['url'],'Panhala')}, the Ambarkhana granaries stored grain. The multi-level Andhar Bavadi well protected access to water. Together they show what a garrison needed for daily life. {src(TOURISM+'panhala/','Maharashtra Tourism · Panhala')}</dd>
<dt>Temple and court</dt><dd>At {link(by['raigad']['url'],'Raigad')}, look for Jagadishwar Temple as well as the royal court and Gangasagar Lake. On {link(by['sindhudurg-fort']['url'],'Sindhudurg')}, the shrine to Shivaji Maharaj carries a different tradition of commemoration. {src(LEAFLET,'Maharashtra Tourism · illustrated guide')}</dd>
<dt>Trade and terrain</dt><dd>Compare {link(by['salher']['url'],'Salher')} on a northbound trading axis with {link(by['vijaydurg-fort']['url'],'Vijaydurg')} beside a river estuary. The views from their walls explain two different kinds of territorial control. {src(ICOMOS,'ICOMOS · component descriptions')}</dd></dl>
<h2>A first fort visit</h2><p>Begin with a fort whose approach is documented. Maharashtra Tourism describes the villages used for {link(by['lohagad']['url'],'Lohagad')}. For a city visit, {link(by['bandra-fort']['url'],'Bandra Fort')} offers a mainland alternative to an island crossing. Read each route before comparing difficulty grades. {src(TOURISM+'lohagad/','Lohagad approaches')} · {src(BANDRA,'Bandra location')}</p>
<h2>Monsoon and weekend planning</h2><p>Choose a starting village, check the district’s access notices and the weather bulletin, and confirm the return journey before setting out. A fort’s historical importance and its trek grade answer different questions. Consult the {link('about.html#responsible','responsible-visit notes')} and the {link('https://mausam.imd.gov.in/','India Meteorological Department')}.</p>
<h2>Read by event</h2><p>{link('history.html#pratapgad-1659','Pratapgad, 1659')} · {link('history.html#sinhagad-1670','Sinhagad, 1670')} · {link('history.html#raigad-coronation-1674','Raigad, 1674')} · {link('history.html#chapter-1739-the-capture-of-vasai','Vasai, 1739')}</p>
<p>{link('unesco.html','Explore the twelve UNESCO forts')} · {link('districts.html','Browse forts by district')}</p></section>'''
    return body

def build(root, page, data):
    root=Path(root)
    by={f['slug']:f for f in data}
    styles=root/'css'/'heritage-collections.css'
    version=sha256(styles.read_bytes()).hexdigest()[:10]
    def write(filename,title,desc,body,hero,structured):
        html=page(title,desc,body,ogimage=by[hero]['image'],structured=structured)
        css=f'<link rel="stylesheet" href="css/heritage-collections.css?v={version}">'
        (root/filename).write_text(html.replace('</head>',css+'</head>'),encoding='utf-8')
    components=[(v['name'],canonical_ref(by[s]) if s in by else GINGEE) for s,v in UNESCO_FACTS.items()]
    write('unesco.html','The 12 UNESCO Maratha Forts of India','Explore the eleven listed forts in Maharashtra and Gingee in Tamil Nadu, with the history, terrain and conservation authority of each component.',
          unesco_page(by),'raigad',itemlist(components))
    pages=[('Forts near '+s['city'],'https://swarajayexplorer.pages.dev/forts-near-'+slug) for slug,s in CITY_GUIDES.items()]
    write('fort-guides.html','Maharashtra Fort Guides for Weekend Visits and Historical Reading','Compare forts near four cities, follow Shivaji Maharaj through two capitals and discover how wells, shrines and granaries shaped fort life.',
          guide_page(by),'rajgad',itemlist(pages))
    for slug,spec in CITY_GUIDES.items():
        items=[(by[key]['name'],canonical_ref(by[key])) for key,*_ in spec['stops']]
        write('forts-near-'+slug+'.html','Forts near '+spec['city']+' — History and Weekend Guide',spec['lead'],city_page(by,slug,spec),spec['hero'],itemlist(items))

# Source readings for previously empty histories. Never infer grades or coordinates
# from a prose description. Keep linked earlier research in the bibliography.
_RESEARCH = {
    'antur-fort':(
        'The old district gazetteer documents Nizam Shahi inscriptions at Antur. One names Malik Ambar in connection with the wall, and another records an arch at the second gateway. A direction pillar south of the fort named routes to towns including Burhanpur and Daulatabad.',
        'Aurangabad District Gazetteer · Antur inscriptions', ANTUR, 'Official source',
        ['Gateways','Bastions','Mosque']),
    'akola-fort':(
        'At Akola, inscriptions separate several stages of building. A record on the Dahibhanda gate dates the completion of Asadgad to 1702–03. An inscription on the five-part bastion records later work on the river bank. These records give different dates for distinct parts of the fort.',
        'Descriptive Lists of Inscriptions in the Central Provinces and Berar · entry 180',
        'https://upload.wikimedia.org/wikipedia/commons/3/3e/Descriptive_lists_of_inscriptions_in_the_Central_provinces_and_Berar_%28IA_descriptivelists00hirarich%29.pdf',
        'Primary historical source',['Bastions','Gateways']),
    'balapur-fort':(
        'Balapur stands between the Man and Mhais rivers. Ismail Khan, the Nawab of Ellichpur, completed the fort in 1757. Three successive gateways lead through its brick fortifications. A five-sided inner enclosure rises above a ten-sided outer one, with wells and a mosque within.',
        'Akola district administration · Balapur Fort','https://akola.gov.in/en/tourist-place/balapur-fort/',OFFICIAL,
        ['Gateways','Bastions','Wells','Mosque']),
    'kandhar-fort':(
        'The Nanded district administration connects Kandhar’s early fortifications with the Rashtrakutas on the evidence of inscriptions. The surviving moat and two lines of walls protected a complex with a durbar hall, granaries and residential buildings. Inscriptions in several languages document the fort’s long occupation.',
        'Nanded district administration · Kandhar Bhuikot Fort','https://nanded.gov.in/en/tourist-place/kandhar-bhuikot-fort/',OFFICIAL,
        ['Moat','Bastions','Gateways','Granaries']),
    'kharda':(
        'Sardar Nimbalkar built the fort at Kharda in 1745. On 11 March 1795 the Marathas defeated the Nizam in the battle associated with this place. A stepwell and a mosque survive inside the fortified enclosure.',
        'Ahilyanagar district administration · Kharda Fort','https://ahilyanagar.maharashtra.gov.in/en/tourist-place/kharda-fort/',OFFICIAL,
        ['Stepwell','Mosque','Gateways']),
    'narnala':(
        'Narnala, also known as Shahnur, stood within the Berar administration. Three adjoining forts formed the stronghold. Zafarabad guarded the eastern end, Narnala occupied the centre and Teliagarh stood to the west. The complex lies in the Satpura hills in the Melghat landscape.',
        'Akola district administration · Narnala hill complex','https://akola.gov.in/en/tourist-place/narnalafort/',OFFICIAL,[]),
    'paranda-fort':(
        'Nizam Shahi officers made Paranda a seat of government after the loss of Ahmadnagar. The fort later passed to Bijapur and then to the Mughals in 1657. The district history also records its eventual control by the Nizams of Hyderabad.',
        'Dharashiv district administration · Paranda Fort','https://dharashiv.maharashtra.gov.in/tourist-place/paranda-fort/',OFFICIAL,[]),
    'laling-fort':(
        'Laling belonged to the Faruqi strongholds of Khandesh. The district account records a siege of Nasir Khan and Miran Adil Khan there in 1437. A force from Gujarat brought relief. The old stone temples and well in the area provide another line of enquiry alongside the military remains.',
        'Dhule district administration · Laling Fort','https://dhule.gov.in/en/tourist-place/laling-fort/',OFFICIAL,[]),
    'songir':(
        'Songir, also called Suvarngiri, stood north of Dhule in Faruqi territory. The district administration records successive Mughal and Maratha control before the British took the fort in 1818. Rounded bastions in dark stone survive at the site.',
        'Dhule district administration · Songir Fort','https://dhule.gov.in/en/tourist-place/songir-fort/',OFFICIAL,['Bastions']),
    'naldurg-fort':(
        'Naldurg was a Bahmani and later an Adil Shahi stronghold beside the Bori River. Its Pani Mahal occupies the interior of a dam, bringing water engineering and palace architecture into the same structure. The state tourism account dates this work to the reign of Ibrahim Adil Shah II.',
        'Maharashtra Tourism · Naldurg and Pani Mahal',TOURISM+'naldurg/',OFFICIAL,['Dam','Water palace','Bastions']),
}

def enrich(data):
    for f in data:
        slug=f['slug']
        if slug not in _RESEARCH:
            continue
        history,title,url,kind,features=_RESEARCH[slug]
        f['history']=history
        f['significance']=history.split('. ',1)[0].rstrip('.')+'.'
        f['reviewed']='2026-11-30'
        f['editorial_status']='Sourced overview'
        f['references']=[{'title':title,'url':url,'classification':kind}]+[r for r in f['references'] if r['url']!=url]
        for field in ['architecture','attractions']:
            f[field]=list(dict.fromkeys((f.get(field) or [])+features))
        if slug=='paranda-fort':
            # The district's monument direction pin agrees with the state monuments inventory.
            f.update(latitude=18.2707837,longitude=75.4542923,coordinate_status='Source-referenced',coordinate_source=url)
        if slug=='songir':
            f['elevation']='304 m (Dhule district administration)'
            if 'Suvarngiri' not in f['aliases']: f['aliases'].append('Suvarngiri')
        if slug in ('naldurg-fort','paranda-fort') and str(f.get('elevation','')).lower().startswith('0 '):
            f['elevation']=None
