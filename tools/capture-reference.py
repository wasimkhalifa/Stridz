"""Reproducible, local capture of the public Scissor reference.

Keeps the published markup, responsive CSS and motion runtime intact. This is
deliberately a fidelity-first static export, rather than a new approximation.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urlparse, urljoin
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import html
import json
import re
import runpy

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".reference"
ORIGIN = "https://scissor.framer.website"
CDN = "https://framerusercontent.com"
RUNTIME = CDN + "/sites/1pXLUedIlFH35Q9IYFIDbH/"
ROUTES = ["/", "/about", "/services", "/stylists", "/contact", "/privacy", "/terms",
          "/stylists/priya-shah", "/stylists/jonah-kim", "/stylists/ava-laurent",
          "/stylists/marcus-reid", "/404"]
URL_RE = re.compile(r'https://framerusercontent\.com/[^\s\"\'`<>\)\\]+')
MODULE_RE = re.compile(r'[\"\'`](\./[^\"\'`]+\.mjs)[\"\'`]')


def fetch(url):
    req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for attempt in range(3):
        try:
            with urlopen(req, timeout=45) as response:
                return response.read()
        except HTTPError as error:
            if error.code == 404 and url == ORIGIN + '/404':
                return error.read()
            if attempt == 2:
                raise
        except Exception:
            if attempt == 2:
                raise


def local_path(url):
    path = urlparse(html.unescape(url)).path
    if path.startswith("/sites/1pXLUedIlFH35Q9IYFIDbH/"):
        return "/vendor/framer/" + path.rsplit("/", 1)[-1]
    return "/assets/framer" + path


def clean_url(url):
    return html.unescape(url).split("?", 1)[0]


def replace_urls(source):
    return URL_RE.sub(lambda match: local_path(match[0]), source)


def main():
    CACHE.mkdir(exist_ok=True)
    pages = {}
    def page(route):
        name = "index" if route == "/" else route.strip("/").replace("/", "__")
        cache = CACHE / (name + ".html")
        if not cache.exists():
            cache.write_bytes(fetch(ORIGIN + route))
        return route, cache.read_text(encoding="utf-8")
    with ThreadPoolExecutor(max_workers=8) as pool:
        for job in as_completed([pool.submit(page, route) for route in ROUTES]):
            route, source = job.result()
            pages[route] = source
            print("Page:", route, flush=True)

    pending = set()
    assets = set()
    for source in pages.values():
        for url in URL_RE.findall(source):
            url = clean_url(url)
            (pending if url.endswith(".mjs") else assets).add(url)
    modules = {}
    cms_urls = {}
    # Walk the runtime's finite static and lazy import graph.
    with ThreadPoolExecutor(max_workers=12) as pool:
        while pending:
            batch = pending - modules.keys()
            pending = set()
            if not batch:
                break
            jobs = {pool.submit(fetch, url): url for url in batch}
            for job in as_completed(jobs):
                url = jobs[job]
                source = job.result().decode("utf-8")
                modules[url] = source
                for relative, base in re.findall(r'new URL\(`([^`]+)`,`(https://framerusercontent\.com/[^`]+)`\)\.href\.replace\(`/modules/`,`/cms/`\)', source):
                    cms = urljoin(base, relative).replace('/modules/', '/cms/')
                    cms_urls[(relative, base)] = cms
                    assets.add(cms)
                pending.update(urljoin(url, match) for match in MODULE_RE.findall(source))
                for match in URL_RE.findall(source):
                    match = clean_url(match)
                    (pending if match.endswith(".mjs") else assets).add(match)
            print("Runtime modules:", len(modules), flush=True)

        assets -= modules.keys()
        # Source maps are developer artefacts, not required at runtime.
        assets = {url for url in assets if not url.endswith(".map")}
        def asset(url):
            target = ROOT / local_path(url).lstrip("/")
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists():
                target.write_bytes(fetch(url))
            return url
        jobs = {pool.submit(asset, url): url for url in assets}
        errors = []
        for job in as_completed(jobs):
            try:
                job.result()
            except Exception as error:
                errors.append({"url": jobs[job], "error": str(error)})
        if errors:
            raise RuntimeError(json.dumps(errors, indent=2))
        # CMS files are a byte-indexed binary format. Keep all offsets intact by
        # replacing image URLs with equal-length local URLs (query padding is
        # ignored by static servers). This also keeps profile navigation offline.
        for cms in cms_urls.values():
            target = ROOT / local_path(cms).lstrip('/')
            data = fetch(cms)
            for match in set(re.findall(rb'https://framerusercontent\.com/[^"\s,]+', data)):
                url = match.decode('utf-8')
                local = local_path(url)
                asset(clean_url(url))
                padding = len(match) - len(local.encode('utf-8'))
                assert padding > 1
                replacement = local + ('&' if '?' in local else '?') + '_' * (padding - 1)
                data = data.replace(match, replacement.encode('utf-8'))
            target.write_bytes(data)
        print("Local assets:", len(assets), flush=True)

    for url, source in modules.items():
        target = ROOT / local_path(url).lstrip("/")
        target.parent.mkdir(parents=True, exist_ok=True)
        source = replace_urls(source)
        # The original hero autoplay ignores reduced motion. Honor the shared
        # preference so both the native preference and pause control stop it.
        source = source.replace('if(_||!d.autoplay||h.length<2)return;', 'if(_||y||!d.autoplay||h.length<2)return;')
        source = source.replace('[_,d.autoplay,d.interval,h.length,x]', '[_,y,d.autoplay,d.interval,h.length,x]')
        # Native click semantics allow the tablist's arrow-key activation to use
        # the same action as pointer/touch activation.
        source = source.replace('layoutId:`MKKNUqFyu`,onTap:I,', 'layoutId:`MKKNUqFyu`,onClick:I,')
        # The published FAQ icon has no activation handler; only its wrapping
        # row does. Give the native button the same action for keyboard/touch.
        source = source.replace('l(g.button,{"aria-label":`Show or hide answer`,',
            'l(g.button,{onTap:ae,...Gn({a5ozNO3fn:{onTap:L}},C,O),"aria-expanded":R(),"aria-label":`Show or hide answer`,')
        for (relative, base), cms in cms_urls.items():
            expression = f'new URL(`{relative}`,`{local_path(base)}`).href.replace(`/modules/`,`/cms/`)'
            source = source.replace(expression, '`' + local_path(cms) + '`')
        if "script_main." in target.name:
            source = source.replace('siteCanonicalURL:`https://scissor.framer.website`',
                                    'siteCanonicalURL:location.origin')
            source = re.sub(r'EditorBar:D===void 0\?void 0:.*?adaptLayoutToTextDirection:',
                            'EditorBar:void 0,adaptLayoutToTextDirection:', source)
            source = source.replace('async function br(e,t){',
                'function LocalReady({children}){p(()=>{requestAnimationFrame(()=>window.dispatchEvent(new Event("scissor:ready")))},[]);return children}async function br(e,t){')
            source = source.replace('let f=await d;', 'let f=h(LocalReady,{},await d);')
            source = source.replace('"aria-label":`Main navigation`,className:',
                '"aria-label":`Main navigation`,onKeyDown:e=>{if(e.key===`Escape`){let close={cgDJ8QtmU:ce,IBJCexhUa:k,U1CzTwNNA:oe,zR7A1_49o:M}[p];if(close){e.preventDefault();close();requestAnimationFrame(()=>document.querySelector(`[data-framer-name="Menu Toggle"]`)?.focus())}}},className:')
        # The replica must never deliver requests to the source site's forms.
        source = source.replace("https://api.framer.com/forms/", "/api/disabled-framer-forms/")
        source = source.replace("https://api.framer.com/forms", "/api/disabled-framer-forms")
        source = re.sub(r'\n?//# sourceMappingURL=.*', '', source)
        target.write_text(source, encoding="utf-8")

    for route, source in pages.items():
        source = re.sub(r'<script[^>]+src="https://events\.framer\.com/[^>]*></script>', '', source)
        source = re.sub(r'<script>try\{if\(localStorage\.getItem\("__framer_force_showing_editorbar_since"\).*?</script>', '', source)
        source = replace_urls(source)
        # Root-relative links also work on hosts that add trailing slashes.
        source = source.replace('href="./', 'href="/')
        # The source's date field serializes quotes as entities inside <style>
        # raw text. Browsers do not decode those, causing a React text mismatch.
        source = re.sub(r'(<style\b[^>]*>)(.*?)(</style>)',
                        lambda match: match[1] + html.unescape(match[2]) + match[3],
                        source, flags=re.S)
        source = re.sub(r'<link rel="canonical"[^>]+>', '', source)
        source = source.replace('<head>', '<head>\n<link rel="stylesheet" href="/styles/tokens.css">\n<link rel="stylesheet" href="/styles/accessibility.css">\n<script src="/scripts/local-site.js"></script>')
        source = source.replace('<body>', '<body>\n<a class="skip-link" href="#main">Skip to content</a>')
        target = ROOT / ("index.html" if route == "/" else "pages/" + route.strip("/") + ".html")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(source, encoding="utf-8")
    manifest = {"source": ORIGIN, "routes": ROUTES, "modules": len(modules),
                "assets": len(assets), "assetMap": {url: local_path(url) for url in sorted(assets)}}
    (CACHE / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    runpy.run_path(str(ROOT / 'tools/localize-map.py'), run_name='__main__')
    print("Capture complete.", flush=True)


if __name__ == "__main__":
    main()
