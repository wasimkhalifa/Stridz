# Verification

Recorded locally on December 11, 2026 using headless Chrome on Windows. The results below describe the refreshed implementation and the executions saved in the named reports. Rerun the suites after later changes; automated checks do not establish full accessibility conformance.

## Delivered coverage

There are 14 actual routes: Home, About, Services, Solutions, Contact, Brochures, Projects, Privacy, website information, four solution pages and the designed 404. Legacy stylist paths are forwarding aliases.

The homepage includes four featured project cards and three brochure cards. `/brochures` and `/projects` use standalone semantic HTML with the shared visual tokens, responsive navigation and motion controls. Eight original PDFs have local downloads and previews. The project manifest contains 29 optimized photo assets, with one exact duplicate excluded from the 28-photo gallery.

## Image refresh: implementation and recorded validation

The current asset set contains 16 generated concepts: the original ten plus `exterior-dusk`, `black-frame-atrium`, `cabin-walnut`, `control-detail`, `planning` and `curved-stairlift`. All six new source PNGs and optimized WebP files are under `assets/stridz/generated/`. Exact prompts, local paths, disclosure and the built-in generation mode are recorded in `content/stridz-image-refresh-prompts.json`.

`content/stridz-media-overrides.json` now curates assignments by media slot. The compiler consumes it across static HTML, compiled runtime references and CMS media. Main-page heroes have distinct assignments, the lookbook uses 14 distinct existing-site photographs, and homepage feature selections include varied architecture, interiors, accessibility and details. The four original product identity images and matched before/after compositions remain in their related contexts. The footer wordmark now uses the official white Stridz logo. The 29 source-photo assets, 28-photo gallery and original brochure PDFs are unchanged.

The refreshed route suite, resource suite, image audit and build checks have completed successfully. The final image audit records zero browser page errors and zero media issues.

| Refresh check | Recorded result |
| --- | --- |
| Curated paths and image provenance | The image audit reports zero media issues; referenced images decode and all six new concepts were observed loaded. Source photos use source descriptions and generated concepts retain concept alternatives. |
| Main-page and lookbook variety | Main-page hero assignments are distinct. All 14 homepage lookbook positions use different source photographs. |
| Product identity and comparison continuity | Each product route has seven photo elements with seven distinct photos, including three distinct gallery photos. Original product identities and matched pairs remain assigned; comparison tabs and slider Home/End pass in the refreshed interaction suite. |
| Footer brand | The image audit checks the official white footer wordmark with contained proportions. |
| Home navigation contrast | A token-driven top scrim covers the header region on all three slideshow states. Targeted text-background samples pass at 13.52:1, 13.03:1 and 13.30:1; these samples do not establish complete page conformance. |
| Responsive layout | The route and resource suites pass at 1440x1000, 900x1100, 390x844 and 320x740 without page-level horizontal overflow. Image-audit samples also check 320px layouts. |
| Route interactions | `verify-browser.py` passes 12 routes, four viewports and eight interaction checks with no uncaught page errors. |
| Resource interactions | `verify-resources.py` passes eight PDFs, 28 photos, four viewports and 11 checks with no page errors. |
| Static references and packaging | `npm run check` resolves 1,948 references across 71 files; `npm run build` passes. |

The image counts below refer to original-runtime photo elements with a rendered layout box, including content outside the viewport. Logos and the authored homepage resource previews are excluded, so these are audit counts rather than the total number of photographs a visitor can reach.

| Route | Photo elements | Distinct photographs |
| --- | --- | --- |
| Home | 39 | 31 |
| About | 11 | 11 |
| Services | 6 | 6 |
| Solutions | 10 | 9 |
| Contact | 1 | 1 |
| Each of the four product routes | 7 | 7 |
| Homepage lookbook subset | 14 | 14 |

Run `python tools/verify-media.py` to reproduce the image-specific audit. It writes `.qa/image-refresh-verification.json` and bounded image-refresh screenshots, and exits nonzero on errors or issues. The final run on the stable build records zero page errors and zero issues. Targeted slideshow contrast measurements are saved in `.qa/image-refresh-contrast.json`.

The first general route-suite attempt timed out while waiting for external map network idleness. The rerun completed and passed, including the contact map and live tiles. Live map traffic remains an external dependency.

## Recorded resource checks

The saved `.qa/resources-verification.json` report records eight brochures, 28 photos, four viewport checks, PDF integrity and resource interaction checks, and no uncaught page errors.

| Check | Recorded result |
| --- | --- |
| Desktop 1440x1000, tablet 900x1100, mobile 390x844, small mobile 320x740 | Both resource pages return HTTP 200, render one primary heading and have no page-level horizontal overflow |
| Original PDF integrity | All eight PDF signatures, byte lengths, SHA-256 hashes and served PDF content types match the manifest |
| Brochure library | Category filter, search, empty results and reset pass; reset restores focus to search |
| PDF actions | A real PDF download has the expected byte length; the separate preview link opens a new tab |
| Project gallery | Progressive loading shows 12, 24, then 28 photos; categories, empty results and reset pass |
| Photo lightbox | Enter opens; arrow keys change photos; Escape closes and restores focus to the originating link |
| Homepage integration | Four project cards and three brochure cards render; navigation reaches both authored pages |
| Touch interactions | Menu toggle/Escape focus return and lightbox next/close controls pass in the recorded mobile session |
| Short landscape menu | At 740x390, the open menu scrolls all links into view and Escape closes it |
| Modified image clicks | The lightbox leaves modifier-click events uncancelled for native browser actions |

Run `python tools/verify-resources.py` with the local server running. It requires Python Playwright and the Chrome executable configured in the script. Resource screenshots and the JSON report are written to `.qa/`.

## Original adaptation checks

The refreshed `.qa/stridz-verification.json` suite exercises the 12 original-runtime routes. The refreshed resource suite above covers the two additional authored pages. The following results describe those recorded checks.

| Check | Result |
| --- | --- |
| Home, About, Services, Solutions, Contact, Privacy, website information and four product pages | All 11 content routes return HTTP 200 and render one primary heading |
| Designed 404 | Returns HTTP 404 and renders the adapted error page |
| Brand content | Route titles and visible page text contain no inherited salon brand or service content |
| Generated media | Sixteen concepts are supplied as PNG/WebP assets; image-specific path, load and provenance observations are recorded above |
| Desktop 1440x1000, tablet 900x1100, mobile 390x844, small mobile 320x740 | No page-level horizontal overflow |
| Small mobile layout | Short hero labels, shared display token and expanded minimum hero height prevent clipping and card overlap |
| Reduced motion | Headings and content settle visibly; nonessential animation can be paused |
| Mobile navigation | Opens; Escape closes; focus returns to toggle |
| Services and FAQ | Category state changes; FAQ works with Enter and exposes expanded state |
| Design comparisons | Pointer/arrow-key tabs update content; slider Home/End reach 0 and 100 |
| Enquiry preview | Empty-field feedback, solution selection, browser-session save and truthful local confirmation pass |
| Contact | Leaflet tiles load; phone, email, brochures and directions use Stridz destinations |
| Default motion | Runs by default; visible pause control changes its pressed state |
| Resources | All 1,948 references across 71 files resolve in the refreshed resource graph |
| Runtime | No uncaught browser page errors in the route/interaction suite; sampled desktop/mobile home consoles have no warnings or errors |
| Build | npm run check and npm run build pass for the refreshed implementation |

Run `python tools/verify-browser.py` with Python Playwright and Chrome to reproduce the checks. The report is `.qa/stridz-verification.json`; screenshots are in `.qa/`.

Use `python tools/rebrand-stridz.py` after editing the brochure/project manifests or runtime/styles to refresh all route asset versions. Then run `npm run check` and `npm run build`; the static output includes both authored pages and their downloadable assets. `python tools/build_resources.py` also provides a native-page-only iteration command.

## Content provenance and limits

PDF provenance, byte lengths and SHA-256 hashes are stored in `content/stridz-brochures.json`. Project source URLs, original filenames, dimensions and neutral visual captions are stored in `content/stridz-projects.json`. These photos were published on the existing Stridz website. The source Work titles have mismatched images and are retained only as provenance notes; the new page does not assert client names, locations, dates or individual installation specifications.

The reference layout is preserved with adapted content and generated imagery. The static markup remains a readable fallback; the visual runtime mounts its component tree afresh, avoiding hydration mismatches caused by changing animated text spans. Dependency URLs receive a reproducible content version so an earlier salon preview cannot remain cached.

This is not a full WCAG certification. Manual assistive-technology, comprehensive contrast, physical touch-device and cross-browser checks remain required before claiming complete conformance. Enquiry delivery is not connected. The form stores the latest entry in browser session storage and clearly states that it has not been sent. The sixteen concept images are illustrative and do not establish exact product specifications, completed installations, or actual Stridz staff/client identities. The six-image refresh prompt manifest retains its explicit disclosure.
