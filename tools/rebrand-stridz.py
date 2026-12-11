"""Rebuild the Stridz adaptation from the untouched, local reference export.

Keeps the reference layout and motion; content, routes, media and CMS are replaced.
Requires Python 3, beautifulsoup4 and Pillow. No network calls or publishing.
"""
from pathlib import Path
from collections import OrderedDict
from copy import deepcopy
import html, json, re, struct, hashlib
from bs4 import BeautifulSoup, NavigableString
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / '.reference/scissor-baseline'
COPY = json.loads((ROOT / 'content/stridz-copy.json').read_text(encoding='utf-8'))
COPY.update(json.loads((ROOT / 'content/stridz-details.json').read_text(encoding='utf-8')))
VERSION=hashlib.sha256((json.dumps(COPY,sort_keys=True)+Path(__file__).read_text(encoding='utf-8')+''.join((ROOT/p).read_text(encoding='utf-8') for p in ['scripts/local-site.js','scripts/resources.js','styles/resources.css','styles/tokens.css','content/stridz-brochures.json','content/stridz-projects.json','content/stridz-media-overrides.json','styles/stridz.css','styles/accessibility.css'])).encode('utf-8')).hexdigest()[:10]

def cache_version(source):
 # A fresh dependency graph prevents the earlier salon preview being cached.
 return re.sub(r'''(?<=["'`])((?:/vendor/|/styles/|/scripts/|\./)[^"'`\s<>]+\.(?:mjs|js|css))(?=["'`])''',lambda m:m.group(1)+'?v='+VERSION,source)
SLUGS = {'priya-shah': 'circular-glass', 'jonah-kim': 'hydraulic',
         'ava-laurent': 'gearless', 'marcus-reid': 'stairlifts'}
PRODUCTS = ['circular', 'hydraulic', 'gearless', 'stairlift']
SERVICE_COPY={
 'Skin fade':'Hydraulic home lift',
 'Clipper fade blended by hand, with a sharp line up.':'Explore a hydraulic lift suited to your home and daily life.',
 'Long cut and blow dry':'Compact gearless lift',
 'For hair past the shoulders, shaped and finished with a round brush.':'A compact approach to connecting the floors of your home.',
 'Kids cut':'Lift installation',
 'Under twelve, any style, patience included.':'Coordinate a new installation around the agreed project requirements.',
 'Long layers':'Compact',
 'Balayage':'Staircase assessment',
}
DESCRIPTIONS = {
 'hero': 'Circular glass home elevator in a warm stone atrium — AI-generated design concept',
 'circular': 'Circular glass residential elevator — AI-generated design concept',
 'hydraulic': 'Glass home lift with a warm oak cabin — AI-generated design concept',
 'gearless': 'Compact residential lift entrance — AI-generated design concept',
 'stairlift': 'Seated stairlift on a residential staircase — AI-generated design concept',
 'service': 'Illustrative home elevator service visit — AI-generated concept',
 'home-before': 'Atrium before the imagined lift design — AI-generated concept',
 'stairs-before': 'Staircase before the imagined stairlift — AI-generated concept',
 'cabin-before': 'Plain lift cabin before the imagined finish update — AI-generated concept',
 'cabin-after': 'Oak and bronze lift cabin interior — AI-generated design concept',
}
EXPLICIT = {
 '6qFMrA7vReWmLSggr88d46kY9U':'hero', 'wylMQVOmaT6gfD7gGw6c2NuZ7CM':'hero',
 'Xyk1fvbk0SGM0pIRxA5shCNaEEE':'circular','UGnEaJFDrCNOnovrBQPNskuXZBA':'hydraulic',
 'bKYU8vb4On2bE0nYEW8bVK3O0':'gearless','SRIsJWzzakIwUj5mOcwkP11RffI':'stairlift',
 'AeEFEDJCGboGbOqtm0GfjK9k0':'cabin-after','TEftg5TOIaCQUq5AKNrwxyHfpO0':'hydraulic',
 '33WoD3f26gBX3vN4OCYmTjNY1zI':'service','7Rylf5NFgpPsrOiesP0TGSVbpuc':'stairlift',
 'L0dUyqQpHcw26sfX1GBq0wNUU0':'cabin-after','3C1obMWMtQuuSTCtxoU9XzZUWA':'hero',
 'J1a65UDVyNd0DcDwCEKcNA3Bw8Y':'circular','0jTlQ3cZIyrt7N8Jj8cofJUU':'hydraulic',
 'D1z1kmNYONWPNcDZHXMsEkSwerw':'gearless','nFNWLkWHydVICXsPR31XAtfaRDc':'stairlift',
 'zXU8nAQirlk3q7XPBgdd7HIYk':'service','RKbg1G5SCRaQH8YmD1E3OuXA14':'home-before',
 'ErkWKyy3dKwgeev8cISrk70LLU8':'hydraulic','zPY6MwXuorDAlj5r4KwFPfix3ms':'service',
 'eQgf4JXyZh8qSDioleZGbKBawTU':'circular','9fkUKrBJl6ab3H08ntGRcldEuc':'hydraulic',
 'Awwd5BcHJHBFAHiMZXwixJXXA':'gearless','68glrMu5SF8KivitALGY0RDnQ':'stairlift',
 'NqUWToyHts0BsHYNGUhlR6aEYZ4':'hero','7l4VARrSeo2GvadbJrYJEaZpwI':'hero',
 '0nAz6vDYi06OOte34a4To6HjeGM':'service','OAKnaCUpPQEN1CiBIgrJB0YLTeg':'circular',
 'cW79BDa4qsSNk8g3loH9zJOjsKY':'hydraulic','cUZEVlDkpMBRI9WgB1sAarP1gyk':'gearless',
 'aN8A7Z6dV7f4KlQGoIZOMLUHg':'cabin-after','d5wwyuEfCBDSYF22yj81MN79qsc':'hero',
 'azOkrWuibKB7DiRkNnCqPvpYvc':'hero','gxo3K7j0zroNKWnfR7xDEcM':'service',
 'CWF4CqZIeUKg0HoRgIpr3LrQ4gE':'hero','LhnggSRDmXwuz9wL09487hJgU':'home-before',
 'aCDuKb1cw2hLdVD3FC7wr2WdPMc':'cabin-after','noAH72TLMucVuPfYRqahLNrMY':'cabin-before',
 'aai83K5Hhb8s4barfyOwtk9TL6w':'stairlift','fMTiJi2sJdzEkS6zGnH3yLGLg':'stairs-before',
 '1inQQomU11PucTno16DDSVZfifA':'stairlift','85MLEfM8g7C836osRShgeztJ5eM':'service',
}
INVENTORY = json.loads((ROOT / '.reference/stridz/image-inventory.json').read_text(encoding='utf-8'))
MEDIA, ALTS = {}, {}
for i, (path, alt) in enumerate(INVENTORY.items()):
 key = EXPLICIT.get(Path(path).stem, PRODUCTS[i % 4])
 if 'Lbs1fOGylFeUjTCOXJbuj237LU' in path:
  MEDIA[path] = '/assets/stridz/stridzlogoWhite.png'; ALTS[alt] = 'Stridz Mobility'
 else:
  MEDIA[path] = f'/assets/stridz/generated/{key}.webp'; ALTS[alt] = DESCRIPTIONS[key]
for p in (ROOT / 'assets/framer/images').glob('*'):
 path = '/assets/framer/images/' + p.name
 if path not in MEDIA:
  MEDIA[path] = '/assets/stridz/generated/' + EXPLICIT.get(p.stem, 'circular') + '.webp'
REFRESH = json.loads((ROOT / 'content/stridz-image-refresh-prompts.json').read_text(encoding='utf-8'))
DESCRIPTIONS.update({item['key']:item['alt'] for item in REFRESH['images']})
OVERRIDES = json.loads((ROOT / 'content/stridz-media-overrides.json').read_text(encoding='utf-8'))['images']
for path, item in OVERRIDES.items():
 MEDIA[path] = item['src']
 if item.get('alt') and INVENTORY.get(path): ALTS[INVENTORY[path]] = item['alt']
MEDIA_ALTS = {item['src']:item['alt'] for item in OVERRIDES.values() if item.get('alt')}
for alt in ["Barber trimming a man's beard line in a reclined chair",'Colourist painting balayage onto long hair','Open salon floor with a barber trimming a beard and a colourist applying foils',"Stylist blow drying a client's long wavy hair in front of a backlit arched mirror","Stylist massaging a nourishing treatment into a client's scalp at a backwash basin"]:
 ALTS[alt]='Home elevator inspiration — AI-generated architectural concept'

def text(value):
 if not value: return value
 if value.strip() in COPY:
  return value[:len(value)-len(value.lstrip())]+COPY[value.strip()]+value[len(value.rstrip()):]
 if value in COPY: return COPY[value]
 if value in ALTS: return ALTS[value]
 if value in SLUGS: return SLUGS[value]
 if re.fullmatch(r'from \$\d+',value): return 'Discuss with us'
 if re.fullmatch(r'\d+ (?:min|hrs?)(?: \d+ min)?',value): return 'By assessment'
 result = value
 for a,b in MEDIA.items(): result = result.replace(a,b)
 for a,b in SLUGS.items(): result = result.replace('/stylists/'+a,'/solutions/'+b)
 result = result.replace('/stylists', '/solutions')
 for a,b in {
  'tel:+17185550147':'tel:+919820999715', 'hi@scissorhair.com':'enquiry@stridzmobility.com',
  'https://www.instagram.com/':'https://stridzmobility.com/brochures/',
  'https://instagram.com/scissorhair':'https://stridzmobility.com/brochures/',
  '214+Wythe+Ave+Brooklyn+NY+11249':'Laaman+Industrial+Park+Wagle+Estate+Thane+West',
  '40.7177, -73.9625':'19.2183, 72.9781',
  'Scissor Hair Studio':'Stridz Mobility','Scissor':'Stridz Mobility',
  '(718) 555 0147':'+91 98209 99715',
 }.items(): result = result.replace(a,b)
 return result

def strings_js(source):
 # Change authored string values without renaming minified symbols or CSS classes.
 def sub(m):
  quote, value = m.group(1), m.group(2)
  decoded = value.replace('\\`','`').replace('\\"','"').replace("\\'", "'")
  replacement = text(decoded)
  if replacement == decoded: return m.group(0)
  return quote + replacement.replace('\\','\\\\').replace(quote,'\\'+quote).replace('\n','\\n') + quote
 return re.sub(r'(["\'`])((?:\\.|(?!\1).)*?)\1', sub, source, flags=re.S)

def transform_json(value):
 if isinstance(value,str): return text(value)
 if isinstance(value,list): return [transform_json(x) for x in value]
 if isinstance(value,dict): return {k:transform_json(v) for k,v in value.items()}
 return value

def transform_html(source, route):
 soup=BeautifulSoup(source,'html.parser')
 # Replace contiguous word-reveal runs, including separately coloured fragments.
 def wordspan(node):
  return getattr(node,'name',None)=='span' and len(node.get_text().split())<=1
 def reveal(parent):
  for child in list(parent.children):
   if getattr(child,'name',None) and not wordspan(child):reveal(child)
  runs=[];run=[]
  for child in list(parent.children)+[None]:
   if wordspan(child) or isinstance(child,NavigableString) and not str(child).strip():run.append(child)
   else:
    if run:runs.append(run)
    run=[]
  for run in runs:
   old=''.join(n.get_text() if getattr(n,'name',None) else str(n) for n in run)
   new=text(old)
   template=next((n for n in run if wordspan(n) and n.get_text().strip()),None)
   if new==old or template is None:continue
   anchor=run[0]
   # Match the source renderer's word spans and literal whitespace nodes.
   leading=new[:len(new)-len(new.lstrip())]
   if leading:anchor.insert_before(NavigableString(leading))
   for i,word in enumerate(new.strip().split(' ')):
    if i:anchor.insert_before(NavigableString(' '))
    span=deepcopy(template)
    leaf=span.find_all('span')[-1] if span.find_all('span') else span
    leaf.clear();leaf.append(word);anchor.insert_before(span)
   trailing=new[len(new.rstrip()):]
   if trailing:anchor.insert_before(NavigableString(trailing))
   for n in run:n.extract()
 for el in soup.select('h1,h2,h3,p'):reveal(el)
 # All simple strings (including literal fragments in multi-line headings).
 for node in list(soup.find_all(string=True)):
  if node.parent.name in ['style','script']:continue
  changed=SERVICE_COPY[str(node)] if str(node) in SERVICE_COPY and node.find_parent(id='services') else text(str(node))
  if changed!=str(node):node.replace_with(changed)
 for tag in soup.find_all(True):
  for key,val in list(tag.attrs.items()):
   if isinstance(val,str):tag[key]=text(val)
  if tag.name=='img' and tag.get('src') in MEDIA_ALTS:tag['alt']=MEDIA_ALTS[tag['src']]
  if tag.name=='a' and tag.get_text(' ',strip=True)=='Discuss this solution':tag['href']='/contact'
 for script in soup.find_all('script'):
  source=script.string or script.get_text()
  if not source:continue
  if script.get('id')=='__framer__handoverData' or script.get('type')=='application/ld+json':
   try:source=json.dumps(transform_json(json.loads(source)),ensure_ascii=False,separators=(',',':'))
   except json.JSONDecodeError:source=strings_js(source)
  else:source=strings_js(source)
  script.string=source
 for meta in soup.select('meta[property="og:image"],meta[name="twitter:image"]'):
  meta['content']='/assets/stridz/generated/hero.webp'
 for meta in soup.select('meta[name="description"],meta[property="og:description"],meta[name="twitter:description"]'):
  meta['content']='Home elevators, circular glass lifts, hydraulic and compact gearless solutions, stairlifts, modernisation and maintenance from Stridz Mobility.'
 titles={'/':'Stridz Mobility — A new level of living','/about':'Our approach — Stridz Mobility',
  '/services':'Services — Stridz Mobility','/solutions':'Home elevator solutions — Stridz Mobility',
  '/contact':'Contact — Stridz Mobility','/privacy':'Preview privacy — Stridz Mobility','/terms':'Website information — Stridz Mobility','/404':'Page not found — Stridz Mobility'}
 title=titles.get(route,route.rsplit('/',1)[-1].replace('-',' ').title()+' — Stridz Mobility')
 if soup.title:soup.title.string=title
 for meta in soup.select('meta[property="og:title"],meta[name="twitter:title"]'):meta['content']=title
 for canonical in soup.select('link[rel="canonical"]'):canonical.decompose()
 for icon in soup.select('link[rel*="icon"]'):icon['href']='/assets/stridz/stridzlogo.png'
 if not soup.select_one('link[href="/styles/stridz.css"]'):
  style=soup.new_tag('link',rel='stylesheet',href='/styles/stridz.css');soup.head.append(style)
 resource_style=soup.new_tag('link',rel='stylesheet',href='/styles/resources.css');soup.head.append(resource_style)
 for resource in ['resources-data.js','resources.js']:
  script=soup.new_tag('script',src='/scripts/'+resource,defer='');soup.head.append(script)
 # Keep style text raw: HTML-escaping quotes in CSS breaks React hydration.
 return cache_version(str(soup))

# Framer CMS binary format: preserve tagged value types and rebuild all offsets.
class Reader:
 def __init__(self,data):self.data=data;self.pos=0
 def take(self,n):v=self.data[self.pos:self.pos+n];self.pos+=n;return v
 def num(self,fmt):return struct.unpack('>'+fmt,self.take(struct.calcsize('>'+fmt)))[0]
 def string(self):return self.take(self.num('I')).decode('utf-8')
 def obj(self):
  result=OrderedDict()
  for _ in range(self.num('H')):key=self.string();result[key]=self.value()
  return result
 def value(self):
  t=self.num('B')
  if t==0:v=None
  elif t==1:v=[self.value() for _ in range(self.num('H'))]
  elif t==2:v=self.num('B')
  elif t==4:v=self.num('q')
  elif t==8:v=self.num('d')
  elif t==9:v=self.obj()
  elif t==11:
   sub=self.num('b');v=(sub,self.num('I') if sub==0 else self.string())
  elif t==13:v=self.num('I')
  else:v=self.string()
  return (t,v)
def num(fmt,n):return struct.pack('>'+fmt,n)
def string(v):
 b=v.encode('utf-8');return num('I',len(b))+b
def obj(v):return num('H',len(v))+b''.join(string(k)+value(x) for k,x in v.items())
def value(item):
 t,v=item;b=num('B',t)
 if t==0:return b
 if t==1:return b+num('H',len(v))+b''.join(value(x) for x in v)
 if t==2:return b+num('B',v)
 if t==4:return b+num('q',v)
 if t==8:return b+num('d',v)
 if t==9:return b+obj(v)
 if t==11:return b+num('b',v[0])+(num('I',v[1]) if v[0]==0 else string(v[1]))
 if t==13:return b+num('I',v)
 return b+string(v)
def image_data(key):
 src=key if key.startswith('/') else f'/assets/stridz/generated/{key}.webp'
 w,h=Image.open(ROOT/src.lstrip('/')).size
 alt=MEDIA_ALTS.get(src,DESCRIPTIONS.get(key,'Home elevator design detail'))
 return json.dumps({'src':src,'srcSet':f'{src} {w}w','pixelWidth':w,'pixelHeight':h,'alt':alt},ensure_ascii=False,separators=(',',':'))
def cms():
 directory=Path('assets/framer/cms/NXzT3l76TQ6MD03GD26q/sdBQBY9MYXsO20nYSXh1')
 chunk='FkOdZrZHe-chunk-default-0.framercms';index='FkOdZrZHe-indexes-default-0.framercms'
 r=Reader((BASE/directory/chunk).read_bytes());records=[r.obj() for _ in range(r.num('I'))]
 for rec in records:
  oldslug=rec['Wpasi1KHq'][1];key=PRODUCTS[list(SLUGS).index(oldslug)]
  for field,(kind,v) in list(rec.items()):
   if kind in [3,5,6,7,10,12]:
    try:v=json.dumps(transform_json(json.loads(v)),ensure_ascii=False,separators=(',',':'))
    except (ValueError,TypeError):v=text(v)
    rec[field]=(kind,v)
  rec['TU6mLGbAU']=(10,image_data(key))
  rec['iP8fvbVWp']=(7,json.dumps('/contact'))
  gallery_ids={'circular':[5,21,23],'hydraulic':[2,16,28],'gearless':[7,17,18],'stairlift':[1,3,11]}[key]
  for j,(_,gallery) in enumerate(rec['o1Scrfk_e'][1]):
   gallery['mhxmeOPW5']=(10,image_data(f'/assets/stridz/projects/project-{gallery_ids[j%len(gallery_ids)]:02d}.webp'))
 offsets=[];data=num('I',len(records))
 for rec in records:
  b=obj(rec);offsets.append((len(data),len(b)));data+=b
 (ROOT/directory/chunk).write_bytes(data)
 r=Reader((BASE/directory/index).read_bytes());models=[]
 while r.pos<len(r.data):
  collation=json.loads(r.string());fields=[r.string() for _ in range(r.num('B'))]
  for _ in range(r.num('I')):
   for _ in fields:r.value()
   r.take(10)
  models.append((collation,fields))
 ranges=[];data=b''
 for collation,fields in models:
  start=len(data);data+=string(json.dumps(collation,separators=(',',':')))+num('B',len(fields))+b''.join(string(f) for f in fields)+num('I',len(records))
  def sortkey(i):
   values=[str(records[i].get(f,(0,None))[1] or '') for f in fields]
   return tuple(x.casefold() if collation.get('type')==0 else x for x in values)
  for i in sorted(range(len(records)),key=sortkey):
   data+=b''.join(value(records[i].get(f,(0,None))) for f in fields)+num('H',0)+num('I',offsets[i][0])+num('I',offsets[i][1])
  ranges.append((start,len(data)))
 (ROOT/directory/index).write_bytes(data)
 return ranges

def main():
 ranges=cms()
 for path in (BASE/'vendor/framer').glob('*.mjs'):
  source=path.read_text(encoding='utf-8')
  if path.name.startswith(('_5ml','Dogh_')):
   for prop,old in [('P8B4GLtnc','Skin fade'),('Nerndx4QQ','Clipper fade blended by hand, with a sharp line up.'),('EyfLMlwiK','Long cut and blow dry'),('nKGe6SzbV','For hair past the shoulders, shaped and finished with a round brush.'),('i3n8GB29v','Kids cut'),('AB_myTKj9','Under twelve, any style, patience included.'),('x2HFNsuYC','Long layers'),('P8B4GLtnc','Balayage'),('zGGfrIYOg','Balayage')]:
    source=source.replace(f'{prop}:`{old}`',f'{prop}:`{SERVICE_COPY[old]}`')
  if path.name.startswith('AvLZ7h0qP.'):
   for label,old,newlabel,newvalue in [
    ('No preference','no-preference','Not sure yet','not-sure'),
    ('Marcus Reid','marcus-reid','Existing home','existing-home'),
    ('Ava Laurent','ava-laurent','Modernisation or service','existing-lift'),
    ('Jonah Kim','jonah-kim','Architect or designer','architect'),
    ('Priya Shah','priya-shah','New build','new-build')]:
    source=source.replace(f'label:`{label}`,value:`{old}`',f'label:`{newlabel}`,value:`{newvalue}`')
   # Options use author-defined values; replace before general display-copy mapping.
   labels=[('Cut and style','cut-and-style','Circular glass elevator','circular-glass'),('Skin fade','skin-fade','Hydraulic home lift','hydraulic'),('Colour','colour','Compact gearless lift','gearless'),('Balayage','balayage','Stairlift','stairlifts'),('Beard and shave','beard-and-shave','Modernisation','modernisation'),('Treatment','treatment','Service & maintenance','maintenance')]
   for label,old,newlabel,newvalue in labels:
    source=source.replace(f'label:`{label}`,value:`{old}`',f'label:`{newlabel}`,value:`{newvalue}`')
  source=strings_js(source)
  if path.name.startswith('script_main.'):
   # Copy edits change animated word spans. Mount the published component tree
   # against the static fallback instead of hydrating incompatible salon spans.
   source=source.replace('T(t,f,{onRecoverableError:n})','C(t,{onRecoverableError:n}).render(f)')
   source=source.replace('requestAnimationFrame(()=>window.dispatchEvent(new Event("scissor:ready")))','requestAnimationFrame(()=>{window.__stridzHydrated=true;window.dispatchEvent(new Event("scissor:ready"))})')
  source=source.replace(' | Stylist at Stridz Mobility',' — Stridz Mobility').replace(' at Stridz Mobility, a hair studio in Brooklyn.',' from Stridz Mobility. Discuss suitability for your home.').replace(' Book an appointment with ',' Explore ')
  if path.name.startswith('FkOdZrZHe.'):
   it=iter(ranges);source=re.sub(r'range:\{from:\d+,to:\d+\}',lambda m:'range:{from:%s,to:%s}'%next(it),source)
   source=source.replace('let a=new URL(e),o=r.join','let a=new URL(e,location.origin),o=r.join')
   source=source.replace('if(l.length!==i)throw Error(`Request failed: Unexpected response length`);','if(l.length!==i)return t.map(e=>l.subarray(e.from,e.to));')
  if path.name.startswith('HgM22diqY'):
   source=source.replace('name:`Stridz Mobility`}],','name:`Thane — area map`}],')
  if path.name.startswith('hunY0-'):
   source=re.sub(r'kMUmvv9Ny:e\[[012]\]', 'kMUmvv9Ny:`/contact`',source)
  (ROOT/'vendor/framer'/path.name).write_text(cache_version(source),encoding='utf-8')
 paths=[BASE/'index.html',*(BASE/'pages').rglob('*.html')]
 for path in paths:
  relative=path.relative_to(BASE).as_posix();newrelative=relative
  for old,new in SLUGS.items():newrelative=newrelative.replace('stylists/'+old,'solutions/'+new)
  newrelative=newrelative.replace('pages/stylists.html','pages/solutions.html')
  route='/' if newrelative=='index.html' else '/'+newrelative.removeprefix('pages/').removesuffix('.html')
  target=ROOT/newrelative;target.parent.mkdir(parents=True,exist_ok=True)
  target.write_text(transform_html(path.read_text(encoding='utf-8'),route),encoding='utf-8')
  if relative!=newrelative:
   (ROOT/relative).write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url='+route+'"><title>Moved — Stridz Mobility</title><a href="'+route+'">Explore our solutions</a></html>',encoding='utf-8')
 (ROOT/'content/stridz-media.json').write_text(json.dumps(MEDIA,indent=2),encoding='utf-8')
 from build_resources import build
 build()
 print('Updated 12 routes, runtime modules, media and four product CMS records.')

if __name__=='__main__':main()
