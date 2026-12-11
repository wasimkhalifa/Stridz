# Stridz Mobility

The requested Scissor layout has been adapted to Stridz Mobility's home elevators, stairlifts, modernisation and maintenance. Responsive layouts, animated headings, expanding panels, carousel, scrolling gallery, accordions, tabs and comparison sliders are preserved.

## Run

```
npm run dev
```

Open **http://localhost:5174**. Node 16+ is sufficient; there are no npm dependencies.

```
npm run check
npm run build
npm run preview
```

The complete static build is in `dist/`, including directory-index route copies. Use a web server for JavaScript modules.

## Coverage

Fourteen actual routes cover Home, About, Services, Solutions, Contact, Brochures, Projects, preview Privacy, website information, four solution pages and the designed 404 page. The solution pages cover circular glass, hydraulic, compact gearless and stairlift solutions. Old stylist routes forward to their corresponding solution pages.

The homepage includes featured projects and brochures in the existing visual theme. `/brochures` and `/projects` are standalone semantic HTML pages with responsive navigation. The brochure library provides eight original PDF downloads, cover previews, category filters and search. The project gallery provides 28 photos, category filters, search, progressive loading and a keyboard/touch lightbox.

Sixteen images were created using built-in image generation. They are labelled as design concepts, not completed Stridz installations or actual staff/client photographs. The image refresh adds exterior architecture at dusk, a black framed atrium lift, a walnut cabin, a call-button detail, a planning conversation and a curved stairlift. Matched comparisons still show the original connected atrium, refreshed cabin and easier staircase. Phone, email, brochure and directions links use the existing business details.

## Editable source

| Location | Purpose |
| --- | --- |
| `content/stridz-copy.json` | Primary product and page copy |
| `content/stridz-details.json` | Expanded states, FAQs, metadata and preview information |
| `content/stridz-media.json` | Base media replacement mapping |
| `content/stridz-media-overrides.json` | Curated image assignments by original media slot, applied across static HTML, runtime and CMS |
| `content/stridz-image-refresh-prompts.json` | Exact prompts, file mapping, disclosure and built-in mode for the six refreshed concepts |
| `content/stridz-brochures.json` | Eight PDFs: source URLs, titles, local files, covers, byte lengths and SHA-256 hashes |
| `content/stridz-projects.json` | Official site photos, neutral captions, categories, dimensions and source provenance |
| `assets/stridz/generated/` | Sixteen source PNGs and optimized website WebP images |
| `assets/stridz/generated/prompts.json` | Exact prompts, file mapping and generation mode for the original ten concepts |
| `assets/stridz/brochures/` | Original PDF files and optimized cover images |
| `assets/stridz/projects/` | 29 optimized source-photo assets; one exact duplicate is excluded from the visible gallery |
| `assets/stridz/` | Official logos from the existing business website |
| `styles/tokens.css` | Semantic tokens |
| `styles/stridz.css` | Brand sizing and responsive concept captions |
| `styles/resources.css` | Brochure/project layouts, responsive navigation, filters and lightbox |
| `scripts/local-site.js` | Accessibility and preview form behaviour |
| `scripts/resources.js` | Homepage additions, resource navigation, filters, downloads and lightbox behaviour |
| `tools/build_resources.py` | Resource page templates and generated browser data |
| `docs/STRIDZ-UI-GUIDE.md` | Component contracts and acceptance checks |
| `docs/VERIFICATION.md` | Recorded checks and limitations |

`tools/rebrand-stridz.py` applies the editable mappings and per-slot media overrides to the immutable local baseline, rebuilds CMS binary records and indexes, and replaces routes while preserving visual effects. It applies curated media to static markup, compiled runtime references and CMS records together. It requires Python, BeautifulSoup and Pillow. The baseline in `.reference/scissor-baseline` and its image inventory are included in version control so a fresh clone can regenerate the complete site. The delivered site also works without rebuilding it. Do not rerun the original reference capture over the adapted site.

After editing brochure/project manifests or their templates, regenerate the authored pages and browser data before packaging:

```
python tools/rebrand-stridz.py
npm run check
npm run build
```

The full workflow calls the resource builder and refreshes versioned asset URLs on every route. `tools/build_resources.py` can regenerate only the native pages while working locally. `npm run build` packages the already generated website into `dist/`.

Version control includes the complete runtime, original generated PNGs, optimized site images, brochures and required regeneration inputs. Disposable previews, Python caches and unused original reference photos are excluded; `npm run build` recreates `dist/`.

With the local server running, the browser checks can be reproduced using Python Playwright and the installed Chrome executable configured in the scripts:

```
python tools/verify-resources.py
python tools/verify-browser.py
python tools/verify-media.py
```

Reports and screenshots are saved in `.qa/`. The image audit writes `.qa/image-refresh-verification.json`. See `docs/VERIFICATION.md` for the confirmed route/resource/build results and the separately qualified image-audit runtime entry.

## Image curation

Each main page now has a distinct hero, and the homepage lookbook uses 14 different photographs from the existing Stridz source collection. Featured projects, supporting images and material details use curated assignments instead of repeating a small rotation. The four original product identity images and matched before/after pairs remain consistent in their related contexts. The footer wordmark uses the official white Stridz logo.

Curated assignments are recorded in `content/stridz-media-overrides.json`. Keep the source-photo provenance and concept disclosure with any replacement. The original 29 source-photo assets and 28-photo gallery remain intact. Refreshed route, resource, image-audit and build observations are recorded in `docs/VERIFICATION.md`, including the limits of each check.

## Enquiry preview

The form validates required fields and saves the latest entry in this tab's `sessionStorage`. It clearly states that the enquiry has **not been sent**. Call/email links are ready; production enquiry delivery is not connected. The privacy/information pages describe this preview and require replacement with the real operating arrangements before public launch.

Fonts, imagery, CMS and runtime are local. The map uses local Leaflet and live OpenStreetMap tiles. It shows the Thane area; the directions link supplies the full business address.

## Provenance

Layout and compiled visual runtime: [Scissor reference](https://scissor.framer.website/). Public business details and logos: [existing Stridz website](https://stridzmobility.com/). Original captured material is retained for reproducibility; this is not an editable Framer project. Unsupported ratings, customer stories, pricing and salon content were removed. Generated concepts do not establish product specifications or installation feasibility.

The brochure files come from the existing [Stridz brochure library](https://stridzmobility.com/brochures/). Their local copies retain the original PDF bytes; the manifest records source URLs and SHA-256 hashes. Titles follow the linked document where the old link label differs, as recorded in source notes.

Project imagery comes from the existing [Stridz gallery](https://stridzmobility.com/gallery/) and [Work page](https://stridzmobility.com/work/). The source Work cards have title/photo mismatches and no usable individual case studies. The new gallery therefore uses captions describing visible features. It makes no client, location, completion-date or installation claims. Source photos are distinct from the sixteen generated design concepts elsewhere on the site. Original source files are retained in `.reference/stridz/project-originals/`; source URLs and filenames are recorded in the project manifest.

The static page markup serves as an initial fallback. The adapted component tree mounts afresh to preserve animation behaviour without hydration mismatches from changed word spans. Versioned dependency URLs prevent stale reference code being reused from browser cache.
