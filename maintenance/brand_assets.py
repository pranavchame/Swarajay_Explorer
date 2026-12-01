"""Optional artwork refresh. Run from the project with Pillow installed."""
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont
import json, textwrap

ROOT = Path(__file__).resolve().parents[1]
brand = ROOT / 'assets/brand'
logo = Image.open(brand / 'official-medallion.png').convert('RGBA')
for size in [32, 64, 128, 180, 256]:
    copy = ImageOps.contain(logo, (size, size), Image.Resampling.LANCZOS)
    canvas = Image.new('RGBA', (size, size))
    canvas.alpha_composite(copy, ((size-copy.width)//2, (size-copy.height)//2))
    if size in [32, 64, 180]:
        canvas.save(brand / f'medallion-{size}.png', optimize=True)
    else:
        canvas.save(brand / f'medallion-{size}.webp', quality=94, method=6)
stamp = Image.open(brand / 'medallion-128.webp')
fontroot = Path('/usr/share/fonts/truetype/liberation')
def font(name,size):
    try: return ImageFont.truetype(str(fontroot / name),size)
    except OSError: return ImageFont.load_default(size=size)
head=font('LiberationSerif-Regular.ttf',72)
small=font('LiberationSans-Regular.ttf',24)
def share(path,name,subject,photo=None,credit=None):
    card=Image.new('RGB',(1200,630),'#102d29')
    if photo:
        shot=ImageOps.fit(Image.open(ROOT / photo).convert('RGB'),(550,630),method=Image.Resampling.LANCZOS)
        card.paste(shot,(650,0))
    d=ImageDraw.Draw(card)
    d.line((48,171,600,171),fill='#aa8e61',width=2)
    card.paste(stamp,(48,28),stamp)
    d.text((200,75),'SWARAJYA EXPLORER',fill='#efdab3',font=small)
    d.multiline_text((48,225),'\n'.join(textwrap.wrap(name,17)),fill='#fcf3da',font=head,spacing=2)
    d.text((48,553),subject,fill='#f2cf91',font=small)
    if credit:
        text=(credit['artist']+' · '+credit['license']).strip(' ·')
        lines=textwrap.wrap(text,48)
        face=font('LiberationSans-Regular.ttf',18)
        d.rectangle((650,630-26*len(lines)-10,1200,630),fill='#102d29')
        d.multiline_text((660,630-26*len(lines)-5),'\n'.join(lines),font=face,fill='#fff4d5')
    path.parent.mkdir(exist_ok=True)
    card.save(path, quality=83,optimize=True,progressive=True)
forts=json.loads((ROOT/'data/forts.json').read_text())
for f in forts:
    share(ROOT/f"assets/share/{f['slug']}.jpg",f['name'],f['district']+' · Maharashtra',
          f['image'] if f['image_kind']=='photograph' else None, f.get('image_credit'))
rajgad=next(f for f in forts if f['slug']=='rajgad')
share(brand/'share.jpg','Forts of Maharashtra','An independent heritage atlas',rajgad['image'],rajgad['image_credit'])
