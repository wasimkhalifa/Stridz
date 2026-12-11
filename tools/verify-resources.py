"""End-to-end checks for the Stridz brochure library and project gallery."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import json, hashlib, urllib.request

ROOT=Path(__file__).resolve().parents[1]
BASE='http://127.0.0.1:5174'
OUT=ROOT/'.qa';OUT.mkdir(exist_ok=True)
brochures=json.loads((ROOT/'content/stridz-brochures.json').read_text(encoding='utf-8'))
photos=json.loads((ROOT/'content/stridz-projects.json').read_text(encoding='utf-8'))['gallery']
report={'brochures':len(brochures),'photos':len(photos),'viewports':[],'checks':[],'errors':[]}
for brochure in brochures:
 source=(ROOT/brochure['pdfpath'].lstrip('/')).read_bytes()
 assert source.startswith(b'%PDF-')
 assert len(source)==brochure['bytes']
 assert hashlib.sha256(source).hexdigest()==brochure['sha256']
 with urllib.request.urlopen(urllib.request.Request(BASE+brochure['pdfpath'],method='HEAD')) as response:
  assert response.headers.get_content_type()=='application/pdf'
report['checks'].append('All 8 original PDFs: signature, byte length, SHA-256 and PDF content type')

with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
 page=browser.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce')
 page.set_default_timeout(12000)
 page.on('pageerror',lambda error:report['errors'].append(str(error)))
 for name,w,h in [('desktop',1440,1000),('tablet',900,1100),('mobile',390,844),('small-mobile',320,740)]:
  page.set_viewport_size({'width':w,'height':h})
  for route in ['/brochures','/projects']:
   response=page.goto(BASE+route,wait_until='networkidle')
   assert response.status==200
   assert page.locator('h1').count()==1
   assert not page.evaluate('document.documentElement.scrollWidth>innerWidth'),(name,route)
   page.screenshot(path=str(OUT/f'{route[1:]}-{name}.png'))
  report['viewports'].append({'name':name,'width':w,'height':h,'overflow':False})
 page.set_viewport_size({'width':1440,'height':1000})
 page.goto(BASE+'/brochures',wait_until='networkidle')
 expect(page.locator('[data-resource-card]:visible')).to_have_count(8)
 page.get_by_role('button',name='Accessibility',exact=True).click()
 expect(page.locator('[data-resource-card]:visible')).to_have_count(1)
 expect(page.locator('[data-result-count]')).to_have_text('1 brochure')
 page.get_by_role('button',name='All',exact=True).click()
 page.get_by_role('searchbox',name='Search brochures').fill('domoflex')
 expect(page.locator('[data-resource-card]:visible')).to_have_count(1)
 expect(page.get_by_role('heading',name='DomoFlex',exact=True)).to_be_visible()
 page.get_by_role('searchbox',name='Search brochures').fill('no-matching-brochure')
 expect(page.get_by_role('heading',name='No brochures found.')).to_be_visible()
 page.get_by_role('button',name='Clear filters',exact=True).click()
 expect(page.locator('[data-resource-card]:visible')).to_have_count(8)
 expect(page.get_by_role('searchbox')).to_be_focused()
 with page.expect_download() as download_event:
  page.get_by_role('link',name='Download Stridz EP Elevators PDF, 5.5 MB',exact=True).click()
 downloaded=download_event.value
 assert downloaded.suggested_filename.endswith('.pdf')
 assert Path(downloaded.path()).stat().st_size==brochures[0]['bytes']
 assert page.get_by_role('link',name='View Stridz EP Elevators PDF (opens in a new tab)').first.get_attribute('target')=='_blank'
 for cover in page.locator('.r-brochure-card img').all():
  cover.scroll_into_view_if_needed()
  expect(cover).to_have_js_property('complete',True)
  assert cover.evaluate('image=>image.naturalWidth>0')
 page.locator('#library').scroll_into_view_if_needed()
 page.screenshot(path=str(OUT/'brochures-library-desktop.png'))
 report['checks'].extend(['Brochure category filter and search','Empty results, reset and focus return','Real PDF download and separate preview link'])

 page.goto(BASE+'/projects',wait_until='networkidle')
 expect(page.locator('[data-resource-card]:visible')).to_have_count(12)
 link=page.locator('[data-resource-card]:visible [data-project-id]').first
 page.evaluate('''window.addEventListener('click',event=>{
  window.modifiedClickWasCancelled=event.defaultPrevented;
  event.preventDefault();
 },{once:true})''')
 link.click(modifiers=['Control'])
 assert page.evaluate('window.modifiedClickWasCancelled') is False
 expect(page.get_by_role('dialog')).not_to_be_visible()
 page.get_by_role('button',name='Show 12 more photos').click()
 expect(page.locator('[data-resource-card]:visible')).to_have_count(24)
 page.get_by_role('button',name='Show 4 more photos').click()
 expect(page.locator('[data-resource-card]:visible')).to_have_count(len(photos))
 expect(page.locator('.r-more')).to_be_hidden()
 page.get_by_role('button',name='Stairlifts',exact=True).click()
 expected=sum(photo['category']=='Stairlifts' for photo in photos)
 expect(page.locator('[data-resource-card]:visible')).to_have_count(expected)
 link=page.locator('[data-resource-card]:visible [data-project-id]').first
 link.press('Enter')
 expect(page.get_by_role('dialog')).to_be_visible()
 caption=page.locator('#lightbox-title').inner_text()
 page.keyboard.press('ArrowRight')
 assert page.locator('#lightbox-title').inner_text()!=caption
 page.keyboard.press('Escape')
 expect(page.get_by_role('dialog')).not_to_be_visible()
 expect(link).to_be_focused()
 page.get_by_role('searchbox',name='Search photos').fill('no-photo-matches')
 expect(page.get_by_role('heading',name='No photos found.')).to_be_visible()
 page.get_by_role('button',name='Clear filters').click()
 page.locator('#gallery').scroll_into_view_if_needed()
 page.screenshot(path=str(OUT/'projects-gallery-desktop.png'))
 link=page.locator('[data-resource-card]:visible [data-project-id]').first
 link.click();page.screenshot(path=str(OUT/'project-lightbox-desktop.png'));page.keyboard.press('Escape')
 report['checks'].extend(['Load more: 12, 24, 28 photos','Project categories, empty results and reset','Lightbox Enter, arrows, Escape and focus return','Modified image clicks remain unhandled by the lightbox'])

 page.goto(BASE,wait_until='networkidle');page.wait_for_selector('#brochures')
 assert page.locator('#projects .r-project-card').count()==4
 assert page.locator('#brochures .r-brochure-card').count()==3
 page.locator('nav[name=Nav]').get_by_role('link',name='Brochures',exact=True).click()
 page.wait_for_url('**/brochures')
 assert page.locator('[data-library=brochures]').count()==1
 page.goto(BASE,wait_until='networkidle');page.wait_for_selector('#projects')
 page.locator('nav[name=Nav]').get_by_role('link',name='Projects',exact=True).click();page.wait_for_url('**/projects')
 report['checks'].append('Homepage sections and real navigation to both authored pages')

 mobile=browser.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,reduced_motion='reduce')
 mobile.on('pageerror',lambda error:report['errors'].append(str(error)))
 mobile.goto(BASE+'/projects',wait_until='networkidle')
 mobile.get_by_role('button',name='Open menu',exact=True).tap()
 expect(mobile.get_by_role('button',name='Close menu')).to_have_attribute('aria-expanded','true')
 mobile.keyboard.press('Escape');expect(mobile.get_by_role('button',name='Open menu',exact=True)).to_be_focused()
 mobile.locator('[data-resource-card]:visible [data-project-id]').first.tap()
 expect(mobile.get_by_role('dialog')).to_be_visible()
 mobile.get_by_role('button',name='Next photo',exact=True).tap()
 mobile.get_by_role('button',name='Close photo',exact=True).tap()
 expect(mobile.get_by_role('dialog')).not_to_be_visible()
 report['checks'].append('Touch menu and lightbox controls')
 mobile.set_viewport_size({'width':740,'height':390})
 mobile.get_by_role('button',name='Open menu',exact=True).tap()
 nav=mobile.locator('.r-primary-nav')
 contact=nav.get_by_role('link',name='Contact',exact=True)
 contact.focus()
 bounds=contact.bounding_box()
 assert bounds['y']>=80 and bounds['y']+bounds['height']<=390,bounds
 assert nav.evaluate('element=>element.scrollHeight>element.clientHeight && getComputedStyle(element).overflowY==="auto"')
 mobile.keyboard.press('Escape')
 report['checks'].append('Landscape mobile menu scrolls all links into view')
 assert not report['errors'],report['errors']
 browser.close()

(OUT/'resources-verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(f'PASS: {len(brochures)} PDFs, {len(photos)} photos, 4 viewports, {len(report["checks"])} interaction/integrity checks; no page errors.')
