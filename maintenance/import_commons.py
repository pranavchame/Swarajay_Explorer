"""Import conservative, source-matched Commons photos and monument coordinates.
Run in a network-enabled checkout. Never count placeholders or unrelated images.
An imported photo is metadata-matched, not visually authenticated by a human.
"""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode, urlsplit, unquote
from urllib.error import HTTPError
from datetime import date
from html import unescape
from io import BytesIO
import hashlib, json, re, time, unicodedata
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
WIKI = 'https://en.wikipedia.org/w/api.php'
COMMONS = 'https://commons.wikimedia.org/w/api.php'
UA = 'SwarajyaExplorerHeritagePhotoImport/1.0 (https://github.com/pranavchame/Swarajay_Explorer)'
ASSETS = ROOT / 'assets/images/commons-import'
ASSETS.mkdir(parents=True, exist_ok=True)
D = ROOT/'data/forts.json'
G = ROOT/'data/gallery-attribution.json'
R = ROOT/'maintenance/last-modified.json'
forts = json.loads(D.read_text(encoding='utf-8'))
gallery = json.loads(G.read_text(encoding='utf-8'))
revisions = json.loads(R.read_text(encoding='utf-8'))
today = date.today().isoformat()
used_sources = set()
used_hashes = set()
used_positions = [(f['latitude'], f['longitude']) for f in forts if f['latitude'] is not None]
def norm(s):
    return re.sub(r'[^a-z0-9]+', '', unicodedata.normalize('NFKD', str(s)).lower())
def base_name(s):
    return re.sub(r'\s*\([^)]*\)', '', s).strip()
def name_key(s):
    return norm(re.sub(r'\b(fort|fortress)\b', '', base_name(s), flags=re.I))
def source_key(s):
    return unquote(urlsplit(s).path).replace('_',' ').casefold()
for photos in gallery.values():
    for p in photos:
        used_sources.add(source_key(p.get('source','')))
        if p.get('file_sha256'):
            used_hashes.add(p['file_sha256'])
def get(url, limit=30_000_000):
    for attempt in range(3):
        try:
            time.sleep(.35)
            with urlopen(Request(url,headers={'User-Agent':UA,'Accept':'*/*'}),timeout=22) as resp:
                final=urlsplit(resp.geturl())
                if final.scheme!='https' or not (final.hostname or '').endswith(('.wikipedia.org','.wikimedia.org','.wikidata.org')):
                    raise ValueError('Unexpected download origin')
                data=resp.read(limit+1)
                if len(data)>limit: raise ValueError('Response too large')
                return data
        except HTTPError as e:
            if e.code not in (429,500,502,503,504) or attempt==2: raise
            delay=e.headers.get('Retry-After','')
            time.sleep(min(60,int(delay)) if delay.isdigit() else 3*(attempt+1))
def api(endpoint, **params):
    return json.loads(get(endpoint+'?'+urlencode({'action':'query','format':'json','formatversion':2,**params})))
def plain(s):
    return ' '.join(unescape(re.sub(r'<[^>]*>',' ',str(s or ''))).split())
def wiki_candidates(f):
    explicit=[]
    for ref in f['references']:
        u=urlsplit(ref['url'])
        if u.hostname=='en.wikipedia.org' and u.path.startswith('/wiki/'):
            title=unquote(u.path[6:]).replace('_',' ')
            if not title.lower().startswith(('list of','category:','file:')):
                explicit.append(title)
    b=base_name(f['name'])
    other=[f['name'],b,b+' Fort']
    if 'fort' in b.lower(): other.append(re.sub(r'\bfort\b','',b,flags=re.I).strip())
    return list(dict.fromkeys(explicit)),list(dict.fromkeys(other))
def match_article(f):
    explicit,other=wiki_candidates(f)
    names=list(dict.fromkeys([f['name'],*f.get('aliases',[]),*explicit]))
    keys={name_key(n) for n in names if n}
    district_aliases={'Ahilyanagar':['Ahmednagar','Ahmadnagar','Ahilyanagar'],
        'Chhatrapati Sambhajinagar':['Aurangabad','Chhatrapati Sambhajinagar'],
        'Dharashiv':['Osmanabad','Dharashiv'],'Mumbai City':['Mumbai','Bombay'],
        'Mumbai Suburban':['Mumbai','Bombay']}
    districts=district_aliases.get(f['district'],[f['district']])
    # For a new, non-explicit article, require the actual district in the lead.
    for title in list(dict.fromkeys(explicit+other)):
        if not title: continue
        q=api(WIKI,titles=title,redirects=1,prop='extracts|coordinates|pageprops|images',
              exintro=1,explaintext=1,imlimit=50)
        for p in q.get('query',{}).get('pages',[]):
            if p.get('missing') or 'disambiguation' in p.get('pageprops',{}): continue
            lead=p.get('extract','')
            k=name_key(p.get('title',''))
            if not k or k not in keys: continue
            if not re.search(r'\b(fort|fortification|fortress|citadel|fortified)\b',lead,re.I): continue
            if not re.search(r'\b(Maharashtra|Bombay|Mumbai)\b',lead,re.I): continue
            district_ok=any(re.search(r'\b'+re.escape(d)+r'\b',lead,re.I) for d in districts)
            # Explicit, previously recorded article references also establish a link,
            # but ambiguous same-name forts still require a district match.
            ambiguous=any(x['slug']!=f['slug'] and name_key(x['name'])==name_key(f['name']) for x in forts)
            if not district_ok and (title not in explicit or ambiguous or f.get('catalogue_tier')): continue
            return p,district_ok
    return None,False
def commons_info(titles):
    if not titles: return []
    q=api(COMMONS,titles='|'.join(titles[:40]),redirects=1,prop='imageinfo',
          iiprop='url|size|mime|sha1|extmetadata',iiurlwidth=1280,
          iiextmetadatafilter='Artist|LicenseShortName|LicenseUrl|ImageDescription')
    return q.get('query',{}).get('pages',[])
def article_url(p):
    from urllib.parse import quote
    return 'https://en.wikipedia.org/wiki/'+quote(p['title'].replace(' ','_'),safe='()')
def image_candidates(f,p):
    keys={name_key(f['name']),name_key(p['title']),*[name_key(a) for a in f.get('aliases',[])]}
    keys={k for k in keys if len(k)>=4}
    bad=re.compile(r'\b(map|flag|logo|seal|portrait|coat of arms|locator|diagram|drawing|painting|icon|stamp|coin|banner)\b',re.I)
    def appropriate(t):
        return (re.search(r'\.(jpe?g|png|webp)$',t,re.I) and not bad.search(t.replace('_',' '))
                and any(k in norm(t) for k in keys))
    titles=[x['title'] for x in p.get('images',[]) if appropriate(x['title'])]
    # Supplement with the exact article's Wikidata Commons category, not a broad web search.
    qid=p.get('pageprops',{}).get('wikibase_item')
    if qid and re.fullmatch(r'Q\d+',qid):
        wd=json.loads(get('https://www.wikidata.org/wiki/Special:EntityData/'+qid+'.json'))
        claims=wd['entities'][qid].get('claims',{})
        for claim in claims.get('P18',[]):
            v=claim.get('mainsnak',{}).get('datavalue',{}).get('value')
            if isinstance(v,str) and appropriate(v): titles.insert(0,'File:'+v)
        for claim in claims.get('P373',[])[:1]:
            cat=claim.get('mainsnak',{}).get('datavalue',{}).get('value')
            if not isinstance(cat,str) or not any(k in norm(cat) for k in keys): continue
            q=api(COMMONS,list='categorymembers',cmtitle='Category:'+cat,cmnamespace=6,cmlimit=50,cmtype='file')
            titles.extend(x['title'] for x in q.get('query',{}).get('categorymembers',[]) if appropriate(x['title']))
    return list(dict.fromkeys(titles))
def download_photo(f,p,source_article):
    info=(p.get('imageinfo') or [{}])[0]
    m=info.get('extmetadata',{})
    val=lambda k: plain(m.get(k,{}).get('value',''))
    license_name=val('LicenseShortName'); license_url=val('LicenseUrl').replace('http://','https://',1)
    artist=val('Artist')
    if not artist or not re.fullmatch(r'CC (?:BY(?:-SA)? [1-4]\.[05]|0(?: 1\.0)?)',license_name,re.I): return None
    if urlsplit(license_url).hostname not in ('creativecommons.org','www.creativecommons.org'): return None
    if info.get('mime') not in ('image/jpeg','image/png','image/webp'): return None
    if min(info.get('width',0),info.get('height',0))<480: return None
    source=info.get('descriptionurl','')
    if urlsplit(source).hostname!='commons.wikimedia.org' or source_key(source) in used_sources: return None
    image_url=info.get('thumburl') or info.get('url','')
    if urlsplit(image_url).hostname!='upload.wikimedia.org': return None
    raw=get(image_url,20_000_000)
    with Image.open(BytesIO(raw)) as im:
        im=ImageOps.exif_transpose(im).convert('RGB')
        im.thumbnail((1280,1280))
        if min(im.size)<400: return None
        buf=BytesIO();im.save(buf,'WEBP',quality=82,method=4)
        content=buf.getvalue();digest=hashlib.sha256(content).hexdigest()
        if digest in used_hashes: return None
        target=ASSETS/(f['slug']+'-'+digest[:12]+'.webp')
        thumb=target.with_name(target.stem+'-600.webp')
        target.write_bytes(content);im.thumbnail((600,600));im.save(thumb,'WEBP',quality=80)
    used_sources.add(source_key(source));used_hashes.add(digest)
    return {'slug':f['slug'],'file':target.relative_to(ROOT).as_posix(),'thumbnail':thumb.relative_to(ROOT).as_posix(),
        'title':p['title'],'source':source,'original':info.get('url',image_url),'artist':artist,
        'license':license_name,'license_url':license_url,'description':val('ImageDescription') or p['title'],
        'kind':'photograph','modified':'Resized and converted to WebP','file_sha256':digest,
        'identity_evidence':source_article+' (article or its Wikidata-linked Commons category; filename name-match)',
        'review_status':'Metadata matched; visual review pending'}
def write_json(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
report=[]
for f in forts:
    photos=gallery.get(f['slug'],[])
    before=len(photos); pin_added=False; error=None; candidate_count=0
    if before>=2 and f['latitude'] is not None: continue
    try:
        article,district_ok=match_article(f)
        if article:
            article_ref=article_url(article)
            if f['latitude'] is None and district_ok:
                coords=article.get('coordinates',[])
                if len(coords)==1:
                    c=coords[0];lat=c.get('lat');lng=c.get('lon')
                    if isinstance(lat,(int,float)) and isinstance(lng,(int,float)) and 15.6<lat<22.1 and 72.5<lng<80.9 and all(abs(lat-x)>.0003 or abs(lng-y)>.0003 for x,y in used_positions):
                        f.update(latitude=lat,longitude=lng,coordinate_source=article_ref,coordinate_status='Source-referenced',directions_url=f'https://www.google.com/maps/dir/?api=1&destination={lat},{lng}')
                        used_positions.append((lat,lng));pin_added=True
            if before<2:
                titles=image_candidates(f,article);candidate_count=len(titles)
                for p in commons_info(titles):
                    if len(photos)>=2: break
                    try:
                        photo=download_photo(f,p,article_ref)
                        if photo:
                            photos.append(photo);gallery[f['slug']]=photos
                    except Exception as exc:
                        print(f"Photo skipped {p.get('title')}: {exc}",flush=True)
            if pin_added or len(photos)>before:
                if not any(r['url']==article_ref for r in f['references']):
                    f['references'].append({'title':article['title']+' — site identity and photographic sources','url':article_ref,'classification':'Encyclopaedic source'})
                f['reviewed']=today;revisions[f['url']]=today
                for path in ('index.html','forts.html','maps.html','gallery.html','sources.html','sitemap.html','districts.html'):
                    revisions[path]=today
                district_slug=re.sub(r'[^a-z0-9]+','-',f['district'].lower()).strip('-')
                revisions['districts/'+district_slug+'/index.html']=today
        else: error='No sufficiently matched monument article'
    except Exception as exc:
        error=str(exc)
    report.append({'slug':f['slug'],'name':f['name'],'before':before,'after':len(photos),'candidate_count':candidate_count,'pin_added':pin_added,'note':error})
    print(f"{f['slug']}: {before} -> {len(photos)} photos; pin={pin_added}; {error or 'processed'}",flush=True)
    # Persist after each record so a controlled interruption never discards downloaded attribution.
    write_json(D,forts);write_json(G,gallery);write_json(R,revisions)
summary={'date':today,'records':len(forts),'photos_added':sum(x['after']-x['before'] for x in report),'map_pins_added':sum(x['pin_added'] for x in report),
    'with_two_photos':sum(len(gallery.get(f['slug'],[]))>=2 for f in forts),
    'remaining_photo_deficit':sum(max(0,2-len(gallery.get(f['slug'],[]))) for f in forts),
    'records':report,'scope':'Conservative metadata match and license check; not a visual or historical authentication.'}
summary['total_records']=len(forts)
write_json(ROOT/'reports/commons-import.json',summary)
print(json.dumps({k:v for k,v in summary.items() if k!='records'},indent=2),flush=True)
