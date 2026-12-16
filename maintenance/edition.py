"""Shared discovery, branding and notebook components."""
from pathlib import Path
from html import escape
from urllib.parse import urlsplit
import json, re

ICONS = 'raigad rajgad sinhagad shivneri pratapgad sindhudurg-fort murud-janjira torna-fort lohagad panhala-fort harishchandragad devagiri-daulatabad purandar-fort vijaydurg-fort salher harihar vasai-fort tikona tung-fort ratangad'.split()
RECOMMENDATIONS = ['Most Recommended', 'Must Visit', 'Recommended', 'Visit']
UNESCO = set('salher shivneri lohagad khanderi raigad rajgad pratapgad suvarnadurg panhala-fort vijaydurg-fort sindhudurg-fort'.split())
def rank(f):
    return (ICONS.index(f['slug']) if f['slug'] in ICONS else len(ICONS),
            RECOMMENDATIONS.index(f['recommendation']) if f['recommendation'] in RECOMMENDATIONS else 4,
            f['name'].casefold())
def prepare(forts,events):
    for index,f in enumerate(sorted(forts,key=rank)):
        f['editorial_order']=index
        f['unesco']=f['slug'] in UNESCO
        f['chapter_count']=sum(f['slug'] in ev.get('fort_slugs',[]) for ev in events)
        if f['difficulty'] and f['difficulty'].casefold()=='very difficult': f['difficulty']='Very Difficult'
        if f['difficulty']=='Easy': f['difficulty_rating']=2
        if f['district']=='Bhandara': f['region']='Vidarbha'
def compact(f):
    columns='slug name aliases marathi_name district region type latitude longitude difficulty difficulty_rating duration recommendation nearest_city thumbnail image image_kind url directions_url editorial_order unesco chapter_count architecture significance photo_count'.split()
    return {key:f.get(key) for key in columns}
def classify(ref):
    host=urlsplit(ref['url']).hostname or ''
    if ref.get('classification'):return ref['classification']
    if host.endswith('unesco.org') or host.endswith('.gov.in') or host.endswith('.nic.in'):return 'Official source'
    if 'trekshitiz' in host:return 'Trekking field guide'
    if 'wikipedia' in host:return 'Encyclopaedic source'
    if 'wikimedia' in host:return 'Photographic archive'
    return 'Further reading'
def controls(html):
    html=html.replace('<option value="name">Name A–Z</option>', '<option value="featured">Famous forts first · editorial</option><option value="name">Name A–Z</option><option value="grade">Trek difficulty</option><option value="recommendation">Visit recommendation</option><option value="history">Historical timeline coverage</option>')
    html=html.replace('<option>Easy</option>', '<option>Very easy</option><option>Easy</option>')
    extra='<label>Discovery filter<select name="collection"><option value="">All records</option><option value="unesco">UNESCO components</option><option value="mapped">Sourced monument coordinates</option><option value="unmapped">Location research pending</option><option value="photos2">At least two photographs</option><option value="photos9">At least nine photographs</option><option value="photos_pending">Fewer than two photographs</option><option value="travel">Documented grade and duration</option><option value="history">Linked history chapters</option></select></label><label>Architecture<select name="feature"><option value="">All features</option><option value="gate">Gates</option><option value="bastion">Bastions</option><option value="temple">Temples</option><option value="water">Water systems</option></select></label>'
    return html.replace('<label class="check-label">',extra+'<label class="check-label">')
def toolsbar(pre):
    return f'<nav class="discovery-tools" aria-label="Discovery tools"><a href="{pre}unesco.html">UNESCO collection</a><a href="{pre}fort-guides.html">City &amp; trekking guides</a><a href="{pre}notebook.html">My notebook</a><button type="button" data-surprise>Surprise me</button></nav>'
def fort_details(f,body):
    slug=escape(f['slug']); name=escape(f['name'],quote=True)
    body=body.replace('<div class="fort-actions">',f'<div class="fort-actions" data-record="{slug}" data-name="{name}">')
    actions=f'<button class="outline-button" data-visited="{slug}" aria-pressed="false">Mark visited</button><a href="../../notebook.html?add={slug}#compare">Compare fort</a>'
    if (Path(__file__).resolve().parents[1] / 'assets' / 'share' / (f['slug'] + '.jpg')).is_file():
        actions += f'<a href="../../assets/share/{slug}.jpg" download>Download share card</a>'
    body=body.replace('<p id="share-status"',actions+'<p id="share-status"')
    if f['latitude'] is None:body=body.replace(f'<a class="button" href="../../maps.html?fort={slug}">View on map ⌖</a>','')
    status='Basic record · research in progress' if not f.get('history') or f['image_kind']!='photograph' else 'Historical overview'
    ref=f['references'][0]
    body=body.replace('<div class="assessment">','<p class="record-status">'+status+'</p><div class="assessment">',1)
    citation='<p class="source-near">'+escape(classify(ref))+' · <a href="'+escape(ref['url'],quote=True)+'">'+escape(ref['title'])+'</a></p>'
    body=body.replace('<details class="ruler-history">',citation+'<details class="ruler-history">')
    for r in f['references']:
        link='<li><a href="'+escape(r['url'],quote=True)+'">'
        body=body.replace(link,'<li><small class="source-class">'+escape(classify(r))+'</small> <a href="'+escape(r['url'],quote=True)+'">')
    if not f.get('history') and not f.get('history_excerpt'):
        body=body.replace('<blockquote></blockquote>','<p>A full historical account is being researched.</p>')
    if f.get('external_photo') and f['image_kind']!='photograph':
        p=f['external_photo']
        image_url=p.get('url') if isinstance(p,dict) else p
        if image_url and image_url.startswith('https://'):
            body=body.replace('Its source history and visitor information remain available below.', '<a href="'+escape(image_url,quote=True)+'">View the original archive photograph</a>.')
    if f['unesco']:
        body=body.replace('<div class="assessment">','<p><a class="collection-link" href="../../unesco.html#'+slug+'">Maratha Military Landscapes · UNESCO collection</a></p><div class="assessment">',1)
    if f.get('marathi_name_source'):
        u=f['marathi_name_source']
        if isinstance(u,str) and u.startswith('https://'):
            body=body.replace('Research sources & image credits <span>', 'Research sources & image credits <span>').replace('</ol><p class="small">Source review:', '<li><a href="'+escape(u,quote=True)+'" lang="mr">मराठी नाव · स्रोत</a></li></ol><p class="small">Source review:')
    if slug in ('lohagad','vijaydurg-fort'):
        body=body.replace('<div id="fort-layout"', '<p><a class="collection-link" href="../../field-journal.html">See the photographed gates and bastions</a></p><div id="fort-layout"')
    return body
def notebook():
    return '''<section class="page-intro wrap"><p class="eyebrow">YOUR FIELD NOTES</p><h1>My fort <em>notebook.</em></h1><p class="lead">Keep a list for the next trip, compare approaches, and return to the chapters you bookmarked. Your notes stay in this browser.</p></section><section id="notebook" class="wrap notebook"><noscript>Enable JavaScript to keep a personal notebook on this device.</noscript><section id="compare"><h2>Compare forts</h2><form id="pick-compare"><label>Choose up to three forts<select name="fort"></select></label><button class="button">Add to comparison</button></form><div id="comparison"></div></section><section><h2>Trip collections</h2><form id="trip-form"><label>Trip name<input name="trip" list="trip-names" required maxlength="72" placeholder="e.g. Pune weekend"></label><datalist id="trip-names"></datalist><label>Fort<select name="fort"></select></label><button class="button">Add to trip</button></form><div id="trip-list"></div></section><section><h2>Saved forts</h2><div id="saved-list"></div></section><section><h2>Visited forts</h2><div id="visited-list"></div></section><section><h2>Recently viewed</h2><div id="recent-list"></div></section><section><h2>Bookmarked history</h2><div id="chapter-list"></div></section><p id="note-status" role="status"></p></section>'''
