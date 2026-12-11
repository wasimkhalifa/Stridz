"""Read-only browser verification of the Stridz image refresh.

Run against the local dev server; reports and screenshots go to .qa/.
"""
from pathlib import Path
from collections import Counter
import json
import re
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '.qa'
OUT.mkdir(exist_ok=True)
BASE = 'http://127.0.0.1:5174'
ROUTES = ['/', '/about', '/services', '/solutions', '/contact',
          '/solutions/circular-glass', '/solutions/hydraulic',
          '/solutions/gearless', '/solutions/stairlifts']
OVERRIDES = json.loads((ROOT / 'content/stridz-media-overrides.json').read_text(encoding='utf-8'))['images']
REPORT = {'routes': {}, 'mobile': {}, 'checks': [], 'errors': [], 'issues': []}
IMAGES = r'''() => [...document.images].filter(im => {
  const rect = im.getBoundingClientRect();
  return rect.width > 0 && rect.height > 0 &&
    new URL(im.currentSrc || im.src).pathname.startsWith('/assets/stridz/') &&
    !(im.currentSrc || im.src).includes('stridzlogo') && !im.closest('.r-home-extra');
}).map(im => {
  let a = im.parentElement, chain = [], ids = [];
  while (a && a !== document.body) {
    if (a.id && a.id !== 'main') ids.push(a.id);
    if (a.getAttribute('data-framer-name')) chain.push(a.getAttribute('data-framer-name'));
    a = a.parentElement;
  }
  const rect = im.getBoundingClientRect();
  return {src: new URL(im.currentSrc || im.src).pathname, alt: im.alt,
    width: Math.round(rect.width), height: Math.round(rect.height),
    naturalWidth: im.naturalWidth, naturalHeight: im.naturalHeight,
    inViewport: rect.bottom > 0 && rect.top < innerHeight && rect.right > 0 && rect.left < innerWidth,
    fit: getComputedStyle(im).objectFit, position: getComputedStyle(im).objectPosition,
    ids, chain: chain.reverse()};
})'''


def collect(page):
    images = page.evaluate(IMAGES)
    counts = dict(Counter(row['src'] for row in images))
    return {'photoElements': len(images), 'uniquePhotos': len(counts),
            'counts': counts, 'images': images,
            'overflow': page.evaluate('document.documentElement.scrollWidth > innerWidth')}


def check_alts(route, images):
    for row in images:
        if '/generated/' in row['src'] and not re.search(r'concept|AI.generated', row['alt'], re.I):
            REPORT['issues'].append({'route': route, 'issue': 'Generated image lacks concept alt', **row})
        if '/projects/' in row['src'] and re.search(r'\bAI\b|generated|concept', row['alt'], re.I):
            REPORT['issues'].append({'route': route, 'issue': 'Source photo incorrectly marked as generated', **row})
        if row['inViewport'] and not row['naturalWidth']:
            REPORT['issues'].append({'route': route, 'issue': 'Image not loaded', **row})


def screenshot(page, selector, name):
    item = page.locator(selector).first
    if item.count():
        top = item.evaluate('element => element.getBoundingClientRect().top + scrollY')
        page.evaluate('top => window.scrollTo(0, Math.max(0, top - 16))', top)
        page.wait_for_timeout(200)
        # Oversized element screenshots can distort scroll-linked Framer layouts.
        # A bounded viewport screenshot keeps the actual production geometry.
        page.screenshot(path=str(OUT / ('image-refresh-' + name + '.png')))


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
    page = browser.new_page(viewport={'width': 1440, 'height': 1000}, reduced_motion='reduce')
    page.on('pageerror', lambda error: REPORT['errors'].append(
        {'route': page.url, 'message': str(error), 'stack': error.stack}))
    for route in ROUTES:
        page.goto(BASE + route, wait_until='networkidle')
        page.wait_for_function('window.__stridzHydrated === true')
        page.wait_for_timeout(250)
        result = collect(page)
        REPORT['routes'][route] = result
        check_alts(route, result['images'])
        if result['overflow']:
            REPORT['issues'].append({'route': route, 'issue': 'Desktop horizontal overflow'})
        # Footer wordmarks sit inside the original runtime's Color wrapper.
        footer = page.locator('[data-framer-name="Color"] img').filter(visible=True)
        if footer.count():
            footer_data = footer.first.evaluate('(im) => ({src:new URL(im.currentSrc||im.src).pathname,alt:im.alt,fit:getComputedStyle(im).objectFit})')
            result['footerWordmark'] = footer_data
            if footer_data['src'] != '/assets/stridz/stridzlogoWhite.png' or footer_data['alt'] not in ['', 'Stridz Mobility'] or footer_data['fit'] != 'contain':
                REPORT['issues'].append({'route': route, 'issue': 'Unexpected footer wordmark', **footer_data})
        else:
            REPORT['issues'].append({'route': route, 'issue': 'Footer wordmark not found'})
        if route == '/':
            lookbook = [row for row in result['images'] if 'lookbook' in row['ids']]
            result['lookbook'] = {'slots': len(lookbook), 'unique': len({row['src'] for row in lookbook}),
                                  'sources': [row['src'] for row in lookbook]}
            if result['lookbook']['slots'] != 14 or result['lookbook']['unique'] != 14:
                REPORT['issues'].append({'route': route, 'issue': 'Lookbook must have 14 unique slots', **result['lookbook']})
            for slide in [1, 2, 3]:
                page.get_by_role('button', name=f'Show photo {slide}', exact=True).click()
                page.wait_for_timeout(350)
                page.screenshot(path=str(OUT / f'image-refresh-home-hero-slide{slide}-desktop.png'))
            page.get_by_role('button', name='Show photo 1', exact=True).click()
            screenshot(page, '#studio', 'home-intro-desktop')
            screenshot(page, '#why-scissor', 'home-reasons-desktop')
            screenshot(page, '#lookbook', 'home-lookbook-desktop')
            screenshot(page, '[data-framer-name="Color"]', 'footer-wordmark-desktop')
        if route == '/about':
            screenshot(page, '#hero', 'about-hero-desktop')
            screenshot(page, '#studio-space', 'about-mosaic-desktop')
        if route in ['/solutions', '/contact']:
            screenshot(page, '#hero', route.strip('/') + '-hero-desktop')
        if '/solutions/' in route:
            gallery = [row for row in result['images'] if 'recent-work' in row['ids']]
            expected = [entry['src'] for entry in OVERRIDES.values()
                        if route + ': Recent Work' in entry.get('role', '')]
            result['productGallery'] = {'slots': len(gallery), 'unique': len({row['src'] for row in gallery}),
                                        'sources': [row['src'] for row in gallery], 'expectedSources': expected}
            if len(gallery) != 3 or len({row['src'] for row in gallery}) != 3 or set(expected) != {row['src'] for row in gallery}:
                REPORT['issues'].append({'route': route, 'issue': 'Product gallery mismatch', **result['productGallery']})
            if route == '/solutions/stairlifts':
                screenshot(page, '#recent-work', 'stairlift-gallery-desktop')
        print(route, result['photoElements'], 'image elements,', result['uniquePhotos'], 'unique', flush=True)

    page.goto(BASE + '/projects', wait_until='networkidle')
    native = {name: page.locator(selector).get_attribute('src') for name, selector in
              [('main', '.r-hero-project'), ('detail', '.r-hero-detail')]}
    REPORT['nativeProjectHero'] = native
    if native != {'main': '/assets/stridz/projects/project-21.webp', 'detail': '/assets/stridz/projects/project-13.webp'}:
        REPORT['issues'].append({'route': '/projects', 'issue': 'Native project hero mismatch', **native})
    project_alts = page.locator('img[src*="/assets/stridz/projects/"]').evaluate_all('(images)=>images.map(im=>({src:im.getAttribute("src"),alt:im.alt}))')
    for row in project_alts:
        if re.search(r'\bAI\b|generated|concept', row['alt'], re.I):
            REPORT['issues'].append({'route': '/projects', 'issue': 'Source photo marked AI', **row})
    screenshot(page, '.r-project-hero', 'projects-hero-desktop')

    page.set_viewport_size({'width': 320, 'height': 740})
    for route in ['/', '/about', '/solutions/stairlifts', '/projects']:
        page.goto(BASE + route, wait_until='networkidle')
        if route != '/projects':
            page.wait_for_function('window.__stridzHydrated === true')
        page.wait_for_timeout(250)
        result = collect(page)
        REPORT['mobile'][route] = result
        check_alts(route, result['images'])
        if result['overflow']:
            REPORT['issues'].append({'route': route, 'issue': '320px horizontal overflow'})
        name = route.strip('/').replace('/', '-') or 'home'
        page.screenshot(path=str(OUT / ('image-refresh-' + name + '-mobile320.png')))
        if route == '/':
            screenshot(page, '#why-scissor', 'home-reasons-mobile320')
            screenshot(page, '#lookbook', 'home-lookbook-mobile320')
    browser.close()

# Decode every referenced file, including lazy images still outside the viewport.
asset_paths = {row['src'] for group in [REPORT['routes'], REPORT['mobile']]
               for result in group.values() for row in result['images']}
asset_paths.update(entry['src'] for entry in OVERRIDES.values())
for asset in sorted(asset_paths):
    try:
        with Image.open(ROOT / asset.lstrip('/')) as im:
            im.verify()
    except Exception as error:
        REPORT['issues'].append({'route': 'assets', 'issue': 'Image decode failed', 'src': asset, 'error': str(error)})
new_concepts = ['exterior-dusk', 'black-frame-atrium', 'cabin-walnut',
                'control-detail', 'planning', 'curved-stairlift']
loaded = {row['src'] for result in REPORT['routes'].values()
          for row in result['images'] if row['naturalWidth'] > 0}
REPORT['newConceptsLoaded'] = {name: '/assets/stridz/generated/' + name + '.webp' in loaded for name in new_concepts}
for name, success in REPORT['newConceptsLoaded'].items():
    if not success:
        REPORT['issues'].append({'route': 'assets', 'issue': 'New concept not observed loaded', 'src': name})

REPORT['checks'] = ['Desktop image counts and load state on nine original-runtime routes',
                    'Fourteen distinct homepage lookbook slots', 'Official contained footer wordmark',
                    'Three semantically assigned photos per product gallery',
                    'Native project hero uses photos 21 and 13',
                    'Source/generated alt provenance', 'Representative 320px overflow checks',
                    'All referenced images decode; six new concepts observed loaded']
(OUT / 'image-refresh-verification.json').write_text(json.dumps(REPORT, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('Media checks:', len(REPORT['errors']), 'page errors;', len(REPORT['issues']), 'issues.')
for issue in REPORT['issues']:
    print(issue['route'], issue['issue'], issue.get('src', ''))
raise SystemExit(1 if REPORT['errors'] or REPORT['issues'] else 0)
