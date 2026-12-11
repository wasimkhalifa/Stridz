"""Optional end-to-end integration checks. Requires Python Playwright and Chrome.

Start `npm run dev`, then run `python tools/verify-browser.py`.
Screenshots and a machine-readable report are written to .qa/.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import json
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '.qa'
OUT.mkdir(exist_ok=True)
BASE = 'http://127.0.0.1:5174'
ROUTES = ['/', '/about', '/services', '/solutions', '/contact', '/privacy', '/terms',
          '/solutions/circular-glass', '/solutions/hydraulic', '/solutions/gearless',
          '/solutions/stairlifts', '/404']
report = {'routes': [], 'viewports': [], 'interactions': []}

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
    page = browser.new_page(viewport={'width': 1440, 'height': 1000}, reduced_motion='reduce')
    page.set_default_timeout(12000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    for route in ROUTES:
        print('Checking', route, flush=True)
        response = page.goto(BASE + route, wait_until='networkidle')
        try:
            page.wait_for_function("document.getElementById('main')?.getAttribute('role')==='main'")
        except Exception:
            print('Runtime errors:', errors, flush=True)
            raise
        assert response.status == (404 if route == '/404' else 200), route
        assert page.locator('h1').count() == 1, route
        assert not re.search(r'Scissor|Brooklyn|Stylist|Hair', page.title(), re.I), page.title()
        assert not re.search(r'Scissor|Brooklyn|salon|barber|stylist|hair|beard|fade|\$[0-9]', page.locator('body').inner_text(), re.I), route
        assert page.locator('img').evaluate_all('els=>els.every(e=>!e.currentSrc || !e.currentSrc.includes("/assets/framer/images/"))'), route
        assert not page.evaluate('document.documentElement.scrollWidth > innerWidth'), route
        report['routes'].append({'route': route, 'status': response.status, 'title': page.title()})

    for name, width, height in [('desktop', 1440, 1000), ('tablet', 900, 1100),
                                ('mobile', 390, 844), ('small-mobile', 320, 740)]:
        page.set_viewport_size({'width': width, 'height': height})
        page.goto(BASE, wait_until='networkidle')
        page.wait_for_function("document.getElementById('main')?.getAttribute('role')==='main'")
        assert not page.evaluate('document.documentElement.scrollWidth > innerWidth'), name
        assert page.locator('h1 span').evaluate_all('els=>els.every(e=>getComputedStyle(e).transform==="none" && Number(getComputedStyle(e).opacity)===1)'), name
        page.evaluate('scrollTo(0,0)')
        page.wait_for_timeout(150)
        page.screenshot(path=str(OUT / ('stridz-home-' + name + '.png')))
        report['viewports'].append({'name': name, 'width': width, 'height': height, 'overflow': False})
        if name == 'mobile':
            page.get_by_role('button', name='Open menu', exact=True).click()
            expect(page.get_by_role('button', name='Close menu')).to_have_attribute('aria-expanded', 'true')
            page.keyboard.press('Escape')
            expect(page.get_by_role('button', name='Open menu', exact=True)).to_be_focused()
            report['interactions'].append('Mobile menu: open, Escape close, focus return')

    page.set_viewport_size({'width': 1440, 'height': 1000})
    page.goto(BASE, wait_until='networkidle')
    page.wait_for_function("document.querySelector('form')?.dataset.localReady==='true'")
    colour = page.get_by_role('button', name='Stairlifts', exact=True)
    colour.click()
    expect(colour).to_have_attribute('aria-expanded', 'true')
    faq = page.get_by_role('button', name='How much space will I need?', exact=True)
    faq.press('Enter')
    expect(faq).to_have_attribute('aria-expanded', 'true')
    slider = page.get_by_role('slider')
    slider.press('End')
    expect(slider).to_have_attribute('aria-valuenow', '100')
    slider.press('Home')
    expect(slider).to_have_attribute('aria-valuenow', '0')
    tab = page.get_by_role('tab', name=re.compile('A refreshed cabin'))
    tab.click()
    expect(tab).to_have_attribute('aria-selected', 'true')
    expect(page.get_by_text('Cabin modernisation', exact=True)).to_be_visible()
    tab.press('ArrowRight')
    expect(page.get_by_role('tab', name=re.compile('An easier staircase'))).to_have_attribute('aria-selected', 'true')
    expect(page.get_by_text('Stairlift concept', exact=True)).to_be_visible()
    report['interactions'].extend(['Services accordion', 'FAQ keyboard toggle',
                                    'Comparison slider Home/End', 'Transformation tabs and content'])

    form = page.locator('form:visible')
    form.locator('[type="submit"]').click()
    expect(form.locator('.local-form-status')).to_have_attribute('data-state', 'error')
    form.locator('[name="name"]').fill('Preview Client')
    form.locator('[name="phone"]').fill('5550100')
    form.locator('[name="email"]').fill('preview@example.com')
    form.locator('button[aria-haspopup="listbox"]').nth(0).click()
    page.get_by_role('option', name='Hydraulic home lift', exact=True).click()
    form.locator('[type="submit"]').click()
    expect(form.locator('.local-form-status')).to_have_attribute('data-state', 'success')
    assert page.evaluate("JSON.parse(sessionStorage.getItem('stridz-preview-enquiry')).service") == 'hydraulic'
    report['interactions'].append('Enquiry validation, custom select, local save, truthful confirmation')

    page.goto(BASE + '/contact', wait_until='networkidle')
    page.get_by_role('region', name='Map with multiple locations').scroll_into_view_if_needed()
    page.wait_for_selector('.leaflet-tile-loaded')
    report['interactions'].append('Contact map and live tiles')
    animated = browser.new_page(viewport={'width': 1440, 'height': 1000})
    animated.on('pageerror', lambda error: errors.append(str(error)))
    animated.goto(BASE, wait_until='networkidle')
    animated.get_by_role('button', name='Pause animations', exact=True).click()
    expect(animated.get_by_role('button', name='Resume animations', exact=True)).to_have_attribute('aria-pressed', 'true')
    report['interactions'].append('Default motion and manual pause control')
    assert not errors, errors
    report['pageErrors'] = errors
    browser.close()

(OUT / 'stridz-verification.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print('PASS:', len(report['routes']), 'routes,', len(report['viewports']), 'viewports,',
      len(report['interactions']), 'interaction checks, no uncaught browser errors.')
