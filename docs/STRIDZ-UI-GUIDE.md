# Stridz Mobility UI implementation guide

## Context and goals

Adapt the reference's warm editorial layout to Stridz Mobility, using a consistent token system, accessible interactions and architectural elevator imagery.

The verified audience is homeowners, families and architects exploring home elevators, stairlifts, modernisation and maintenance. Copy must reflect the existing Stridz business. Unsupported statistics, ratings, customer identities, pricing, installation times and technical promises must be excluded.

Coverage must include Home, About, Services, Solutions, four solution pages, Brochures, Projects & inspiration, Contact, preview Privacy, website information and 404. The homepage must retain the reference hierarchy and effects while using elevator content. Generated imagery must be labelled as design concepts and must not imply completed installations.

## Design tokens and foundations

The source of truth for new components must be [`styles/tokens.css`](../styles/tokens.css). The preserved published CSS uses original Framer tokens; new work must use the semantic aliases below rather than duplicate raw values.

| Foundation | Contract |
| --- | --- |
| Family | `--font-family-primary`: General Sans; `--font-family-stack`: General Sans, General Sans Placeholder, sans-serif |
| Body | `--font-size-base`: 13px; `--font-weight-base`: 500; `--font-line-height-base`: 15.6px |
| Scale | xs 12px, sm 13px, md 14px, lg 16px, xl 18px, 2xl 22px, 3xl 26px, 4xl 30px |
| Display | `--font-size-display`: shared responsive display size; published hero and section display presets must retain their reference-specific hierarchy |
| Space | `--space-1`: 12px, `--space-2`: 16px, `--space-3`: 24px; larger gaps must use documented multiples |
| Radius | `--radius-xs`: 2px |
| Motion | `--motion-duration-instant`: 200ms; `--motion-ease-standard` for shared UI feedback |

| Semantic colour | Foundation mapping | Use |
| --- | --- | --- |
| `--color-page` | text.secondary, #f7f5f0 | Page canvas |
| `--color-panel` | surface.raised, #f5eee6 | Raised warm panels |
| `--color-ink` | text.primary, #302c28 | Main text |
| `--color-muted` | text.tertiary, #6b635b | Supporting text |
| `--color-action` | text.primary | Action fill |
| `--color-on-action` | text.secondary | Text on dark actions |
| `--color-focus` | text.inverse, #0000ee | Focus outline on light surfaces |
| `--color-focus-on-dark` | text.secondary | Focus indication on dark media |
| `--color-media` | surface.base, #000000 | Media backdrop |
| `--color-error` | Central error token | Error text and borders |

Components must reference the semantic column. The supplied black base must serve dark sections and media, while the page canvas must remain warm cream. Text over imagery must have a sufficient overlay to pass contrast throughout image changes.

Font loading must use `font-display: swap` and a usable fallback. Typography and spacing must not gain one-off local exceptions. New recurring values must be introduced centrally. Teams should prefer system consistency over local visual exceptions.

## Component-level rules

### Seven-state contract

Every component must document all seven states. A state with no meaningful application must be explicitly marked not applicable; static content must not simulate disabled or loading states.

| State | Rule |
| --- | --- |
| Default | Content must remain readable; controls must identify their action. |
| Hover | Pointer-capable controls must show feedback without layout shifts. Static content must retain its appearance. |
| Focus-visible | Keyboard targets must show an unobscured, contrasting focus indicator. |
| Active | Presses must show immediate feedback. Persistent selection must use the appropriate ARIA state. |
| Disabled | Unavailable controls must prevent activation and explain the reason when necessary. |
| Loading | Async controls must announce progress, prevent duplicate submissions and retain dimensions. |
| Error | Failed operations must show a specific explanation and a recovery action. |

All components must use `--font-family-stack`, the shared type scale and spacing tokens. Supporting labels should use sm or md; body copy should use base, lg or xl according to the reference hierarchy. Touch form fields must use lg to avoid mobile browser auto-zoom.

### Anatomy, variants and behaviour

| Component | Rules |
| --- | --- |
| Navigation | Logo, primary links, enquiry action and mobile toggle must share destinations across variants. Each navigation group must have a descriptive landmark label. The mobile toggle must expose expanded state; Escape must close the menu and restore focus. Layout must switch before links overlap. |
| Links | Text must describe the destination. Enter, click and tap must reach the same valid target. Inline links must remain distinguishable without colour alone. Long labels must wrap. Unavailable destinations must become explanatory text. Disabled/loading/error must be not applicable for ordinary navigation; failed route content must expose recovery. |
| Buttons | Primary, secondary, glass, icon and text variants must share spacing and type tokens. Enter, Space, click and tap must activate once. Icon controls must have accessible names. Loading must preserve the label's meaning and prevent repeat activation. Long action labels must wrap without clipping. |
| Fields and forms | Anatomy must contain persistent label, control, optional hint and associated error. Input, date, textarea and select behaviour must retain keyboard support. Required markers must have a textual equivalent. Validation must preserve values and identify correction. Empty submissions must explain missing requirements. Success must state what happened and what happens next. |
| Cards | Image, title, supporting content and action must form one coherent item. Benefit, service and solution variants must use shared gaps and heading presets. Interactive cards must have a clear destination; nested actions must remain independently operable. Static cards must mark interactive states not applicable. Missing images must preserve aspect ratio and descriptive content. |
| Lists and visit steps | Ordered steps must use an ordered list; other collections must use semantic lists where appropriate. Reading order must remain meaningful after layout collapse. Long items must grow vertically. Empty collections must show useful text or omit heading and section together. Hover/focus/active/disabled/loading/error must be not applicable for static list content. |
| Service/FAQ accordions | Each heading must have a named button and controlled panel. Enter, Space, click and tap must toggle once. Expanded state and panel relationships must be programmatic. Focus must stay on the trigger. Content must expand without clipping. Disabled/loading/error must be not applicable for the bundled static content. |
| Hero/gallery/commitments | Selected photo/commitment and navigation controls must have descriptive names and selected states. Pointer and touch must share selection behaviour. Swipe must supplement visible controls. Autoplay must have an accessible pause control and must stop for reduced motion. Single-item collections must remove unnecessary controls; empty or failed collections must provide a fallback. |
| Design comparisons | Labelled before/after images, selection tabs and slider must form one comparison. Slider arrows must adjust by one point, Shift+arrow by ten, Home to zero and End to one hundred. Drag and touch must update the same value. Tabs must support arrows, Home and End and expose selection. Missing images must show a descriptive fallback. |
| Design journal | Scroll-driven image motion must preserve a meaningful static reading order. Reduced motion must remove nonessential movement. Keyboard users must reach subsequent content without traversing decorative duplicates. Empty/loading/error must use the gallery contract. |
| Footer | Explore, Visit and Contact groups must retain descriptive destinations at every breakpoint. Long addresses must wrap; phone and email must remain actionable. Link states must follow the shared navigation contract. |

Responsive layouts must retain all essential content and collapse by available space. Cards and galleries must preserve consistent aspect ratios and crops that protect lift entrances, accessible landings and architectural subjects. Overflow must wrap or use a labelled local scroll region; whole-page horizontal overflow must not occur at 320px.

## Brochure library and project gallery

### Scope, sources and anatomy

The authored `/brochures` and `/projects` pages must extend the warm editorial theme through General Sans, cream surfaces, bronze accents, generous shared spacing and restrained motion. Homepage previews must link to these same local destinations. The build source must remain `tools/build_resources.py`; interactive behaviour must remain in `scripts/resources.js`; presentation must remain in `styles/resources.css`. Content changes must use `content/stridz-brochures.json` and `content/stridz-projects.json`, followed by a resource rebuild. Generated HTML and `scripts/resources-data.js` must not become separate editorial sources.

| Component | Required anatomy and variants |
| --- | --- |
| Resource page shell | Skip link, sticky branded header, labelled primary navigation, breadcrumb, one h1, two-column editorial hero, resource library, enquiry callout and footer must appear in semantic reading order. The active route must use `aria-current="page"`. Mobile navigation must retain every destination. |
| Brochure hero and preview | Overlapping original brochure covers must remain image content with descriptive alternatives. The homepage preview must show three featured brochures and a link to the complete library. The decorative paper movement must not imply that the stack itself is a control. |
| Brochure card | An article must contain a complete cover, category, PDF format and file size, title, short description, Download PDF action, view action and page count. The library view action must open the PDF; the homepage View details action must target the corresponding local library card. New-tab PDF links must disclose that behaviour in their accessible names. |
| Project hero and preview | The hero must use photos from the existing Stridz gallery. The homepage preview must show the four selected manifest items and link to `/projects`. Preview cards must navigate to the gallery; library cards must offer a larger photo. |
| Project card | An article must contain a linked photograph, descriptive title, category and editorial sequence number. Alternative text must describe visible features. The linked photograph must have a specific accessible name such as ?View larger: White framed glass lift?. |
| Library controls | A labelled filter group, pressed-state category buttons, persistently labelled search input, polite result count, card grid, empty result panel and Clear filters button must form one library. Projects must additionally include the incremental Show more photos control. |
| Photo lightbox | A native modal dialog must contain a Close photo button, current position and category, image stage, descriptive caption, previous/next buttons, loading feedback, image error text and a keyboard/swipe hint. The dialog must have an accessible name derived from its caption. |

The brochure manifest must retain the eight original PDF files, source URLs, byte counts, page counts and rendered first-page covers. The card currently labelled DomoFlex must follow the actual linked PDF title; the old site's InDomo label must not be copied onto that file. Titles and descriptions must not add unverified specifications, availability or performance claims. The library must retain the notice that project-specific availability, finishes and specifications require confirmation.

The project manifest must retain each original filename and source URL from `https://stridzmobility.com/gallery/`, together with descriptive titles, image dimensions and `generated: false`. Gallery publication must not be treated as proof of a Stridz installation, customer, location, date or completed contract. Project copy must describe visible forms and details; it must not invent case studies, client identities, addresses, outcomes or installation counts. Exact duplicate content must not be repeated in the visible gallery. The current manifest contains 28 visible photographs; this count should be derived from content rather than hardcoded in UI copy. AI concepts elsewhere on the site must remain distinct from these existing-site photographs and must retain their concept disclosure.

### Type, spacing, surfaces and responsive behaviour

Resource components must use `--font-family-stack` and the existing semantic colour aliases. `--resource-accent` and `--resource-accent-inverse` must alias the shared accent tokens. Borders and shadows must derive from `--color-ink`; a local raw colour must not replace the semantic palette. The document-wide two-pixel focus outline and halo must remain applied to every resource control.

| Element | Token and layout contract |
| --- | --- |
| Page shell | `--resource-max-width` must constrain the shell. Desktop `--resource-gutter` must equal two `--space-3`; at 809px and below it must equal one `--space-3`. |
| Display and body | h1 must use `--font-size-display`; section displays must use `--font-size-editorial`. Brochure titles must use `--font-size-3xl`, project titles must use `--font-size-2xl`, body must use `--font-size-md`, supporting copy should use lg or xl, and metadata must use xs or sm. Mobile search text must use lg. |
| Cards and actions | Grid columns must have a `--space-3` gap and rows must have twice `--space-3`. Card interiors must use `--space-1`, `--space-2` and `--space-3`. Action padding must use `--space-2` and `--space-3`; control borders and media frames must use `--radius-xs`. |
| Brochure covers | Covers must use `object-fit: contain` on `--color-panel` so landscape and portrait originals remain complete. Covers must not crop titles, logos or document edges. |
| Project photographs | Grid images must retain the shared 4:5 frame with subject-aware cropping. The lightbox must use `object-fit: contain` to reveal the complete source photograph. Intrinsic image dimensions must be present to reserve layout space. |
| Responsive grids | Libraries must use three columns on desktop, two at 809px and below, and one at 540px and below. The four-card project homepage preview must become two columns at 1199px and below, then one at 540px and below. The hero must stack at 809px and below. |
| Mobile controls | The menu, filter buttons, downloads and lightbox icon buttons must retain at least the shared 44px touch target. Filters must wrap; the search input must fill its toolbar row at narrower widths. Previous/next photo buttons must move below the image on mobile. |
| Motion | Control feedback must use `--motion-duration-instant`; card reveals must use `--motion-duration-reveal`; cover movement must use `--motion-duration-paper`. Reduced motion and Pause animations must reveal all content and remove nonessential movement. |

Long card titles must wrap without truncation or overlapping metadata. Long descriptions must increase card height; equal-height alignment must not clip text. Search labels, categories and action labels must remain readable at 200% text zoom. New unusually long category names should be shortened editorially rather than reduced below the shared type scale. At 320px the page must not gain horizontal scrolling. A failed thumbnail must preserve its reserved frame and meaningful alternative text; the document title and actions must remain usable.

### Interactions and seven states

Filters and search must run locally without submitting a form. Search must trim surrounding whitespace, match case-insensitively, and combine with the selected category. Brochures must search title, description and category; projects must search descriptive title and category. The selected category must use `aria-pressed`, not tab semantics. Every category button must remain independently reachable with Tab; Enter, Space, click and tap must produce the same result. Changing the query or category must reset the project display limit to 12.

| Component | Default | Hover | Focus-visible | Active | Disabled | Loading | Error |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Header and navigation | Links must show descriptive destinations; the current page must be identified. | Links must change colour or underline without shifting layout. | The shared outline must remain unobscured by the sticky header. | Navigation must activate once; the current-page state must persist. | Disabled must be not applicable to existing routes; a missing destination must become explanatory text. | Local navigation must not simulate async loading. | A failed route must expose recovery through the site's error page. |
| Mobile menu toggle | The closed toggle must name Open menu and expose `aria-expanded="false"`. | The toggle must remain visibly identifiable as a control. | The shared outline must remain visible above the menu panel. | Opening must update its name and expanded state; closing must restore the closed state. | Disabled must be not applicable while navigation is available. | Loading must be not applicable to the bundled menu. | Missing navigation data must not leave a toggle that opens an empty panel. |
| Filter buttons | All must be selected initially. | A panel surface must provide feedback without changing dimensions. | Each button must retain the shared outline. | Selection must update `aria-pressed`, results and the count once. | Disabled must be not applicable for populated local categories; empty results must remain recoverable. | Filtering must be immediate; a fabricated spinner must not appear. | A zero-match result must use the empty panel, not an invalid-field error. |
| Search | An empty query must retain its label and placeholder. | The boundary must remain distinguishable. | The input outline must not be clipped by its wrapper. | Typing and clearing must update results; the input value must remain visible. | Disabled must be not applicable to a loaded local library. | Loading must be not applicable to local text matching. | Arbitrary search text must not be reported as invalid; no matches must expose Clear filters. |
| Brochure card and PDF actions | Title, format, size and page count must remain visible. | Cover lift and action colour feedback must not hide document content. | Cover, download and view links must each have a visible focus indicator. | Enter, click and tap must reach the correct PDF or card anchor once. | A missing PDF must remove its actionable link and explain availability; an anchor must not use a fake disabled state. | Browser download/view progress must remain browser-managed; success must not be claimed by a timer. | An unavailable file must retain the title and a route to Contact; a failed cover must not remove the PDF actions. |
| Project card | The descriptive photo title and category must be visible. | The image may scale within its frame; essential information must not depend on hover. | The image link must retain the shared outline. | An unmodified activation must open the selected photo; modified clicks must retain normal link behaviour. | Disabled must be not applicable for an available photo; unavailable content must not remain a dead control. | Lazy image loading must reserve dimensions and must not hide the title. | A failed thumbnail must retain descriptive text and its layout frame. |
| Clear filters and Show more | Clear filters must appear in the zero-result panel; Show more must appear only while matching photos remain undisplayed. | Shared button feedback must remain visible. | Both controls must use the shared outline. | Reset must restore All, clear search and focus search; Show more must reveal at most 12 additional matches and focus the first newly revealed photo link. | Both controls must be hidden when inapplicable rather than left as unusable buttons. | Loading must be not applicable: these controls reveal already bundled content. | The controls must preserve the current collection after an unsuccessful media load; they must not claim a network fetch occurred. |
| Photo dialog | Image, caption, category and position must refer to the same photo. | Previous, next and close buttons must change panel surface. | Keyboard focus must remain inside the modal; the close control must receive focus on open. | Navigation must wrap through the matching collection; closing must return focus to the opening link. | Disabled must be not applicable for the current multi-photo collection; a future single-photo variant must omit unnecessary previous/next controls. | The stage must use `aria-busy="true"` and visible Loading image feedback until the image settles. | A failed image must clear busy state, show ?We could not load this image. Please try another photo.? and keep navigation and close available. |
| Static labels, captions and empty copy | Text must remain readable and in reading order. | Hover must be not applicable. | Focus-visible must be not applicable unless text contains a real link. | Active must be not applicable. | Disabled must be not applicable. | Loading must be not applicable for bundled text. | Missing required text must fail content validation rather than render an empty heading. |

The mobile menu must open and close with Enter, Space, click or tap. While it is open, Tab and Shift+Tab must cycle through the menu toggle and navigation links; Escape must close it and restore toggle focus. Selecting a link or expanding beyond the mobile breakpoint must close the menu and restore normal page scrolling.

The project library must initially show up to 12 matches with JavaScript enabled. Show more photos must reveal the next batch, update the polite result count and disappear when all matches are shown. Empty results must state ?No photos found.? or ?No brochures found.? and provide Clear filters. Empty result content must not suggest that the entire site has no projects. Without JavaScript, the complete static card collection and direct file links must remain usable; JavaScript-only filters and load-more controls must remain hidden.

The lightbox must use the current category-and-search matching photo collection, including matches beyond the current visible batch. Left and Right arrow keys must navigate; native Escape, Close photo and a backdrop click must close it. A horizontal swipe exceeding the documented 50px threshold and exceeding vertical movement by the implemented ratio must navigate once. Vertical panning and pinch zoom must remain available. Swipe must supplement the visible buttons. The caption must announce photo changes politely. No photo autoplay must be introduced.

### Original PDF accessibility boundary

The PDFs must remain unchanged copies of the business's published documents. A WebP cover and an accessible download link must not be described as an accessible PDF conversion. PDF tagging, reading order, selectable text, document language, alternative text, table structure and form semantics have not been certified; the website must not claim that these original files meet WCAG or PDF/UA. The website must offer the product name, category, short description and a Contact route in HTML so a visitor can request assistance without operating a PDF viewer. Teams should provide accessible HTML product details or remediated, tagged PDF alternatives before making document-level accessibility claims. Any replacement document must retain verified source content and must undergo separate document accessibility testing.

### Resource acceptance checks

| Pass/fail check | Required result |
| --- | --- |
| Navigation and reachability | `/brochures` and `/projects` must return the correct pages, must be reachable from the header, footer and homepage previews, and must retain functional back/forward navigation. |
| Brochure integrity | All eight view/download actions must resolve to local files that begin with a PDF signature, match the manifest byte count and page count, and retain their official source checksum. Each cover must match the first page of its linked PDF. |
| Filtering | All plus each category must produce the expected manifest count. A mixed-case, padded query must match its trimmed lower-case equivalent. Category and search must combine. |
| Empty and reset | A query with no matches must expose the empty message and Clear filters. Reset must clear the query, select All, restore results, reset the project limit and place focus in search. |
| Incremental gallery | With more than 12 matches, the first batch must contain 12 visible cards. Each activation must reveal at most 12 more, announce the updated count and move focus to the first newly shown photo. After the final batch the control must be absent. |
| Modal keyboard | Opening any visible project photo must focus Close photo, name the dialog, contain keyboard focus, support Left/Right navigation and Escape, and return focus to the same card link on close. |
| Pointer and touch | Click and tap must match keyboard outcomes. A horizontal swipe must change one photo; vertical pan and pinch must not trigger photo changes. A backdrop click must close without activating the page underneath. |
| Image states | Delaying a large image must expose busy feedback. Forcing a lightbox image request to fail must show the recovery message, clear busy state and retain next/previous/close controls. Failed thumbnails must not collapse card dimensions. |
| Responsive and long copy | 1440px, 900px, 390px and 320px views must show the documented grid collapse with no page overflow. Doubled title/description lengths and 200% text zoom must not clip content or actions. |
| Focus and contrast | Keyboard traversal must expose every interactive target with a visible outline. Text and controls must pass the shared contrast thresholds in default, hover, selected, focus and error states. |
| Motion and enhancement | Reduced motion and Pause animations must leave all cards visible without translation, scale or paper movement. With JavaScript disabled, all static cards and direct downloads must remain reachable. |
| Provenance and claims | Every visible photo must resolve to a manifest source. No caption, title or metadata must invent a customer, site, location, date or completed-project claim. PDFs must not be labelled accessibility-certified without a document audit. |

Resource QA must distinguish implemented behaviour from uncompleted manual checks. A working native dialog and visible focus ring must not substitute for screen-reader verification of its accessible name, count announcements, errors and focus restoration.

## Accessibility requirements and testable acceptance criteria

The target must be WCAG 2.2 AA. A visual match alone must not count as an accessibility pass.

- Normal text must measure at least 4.5:1 contrast. Large text must measure at least 3:1. Essential control boundaries and focus indicators must measure at least 3:1 against adjacent colours. Testing must include each hero image and hover/active/error states.
- All actions must work with Tab, Shift+Tab, Enter and Space as appropriate. Accordion, tab, dropdown, slider and menu keyboard tests must pass without a pointer. No focus trap must occur.
- Focus must remain visible and unobscured by sticky headers. An indicator should have at least a two CSS pixel perimeter-equivalent area. Hidden or removed focus outlines must fail QA.
- Targets must meet the WCAG 2.2 24×24 CSS pixel minimum or a documented spacing exception. Primary touch controls should be at least 44×44 CSS pixels.
- At 200% text zoom and at a 320 CSS pixel viewport, content must remain readable without page-level horizontal scrolling. The 400% browser zoom reflow test must pass at its equivalent viewport.
- Every field must expose its name, role, value and required state. Errors must identify the field and correction and must be associated through `aria-describedby` and `aria-invalid`.
- Informative images must have meaningful alternatives. Decorative and repeated carousel imagery must be hidden from assistive technology or use empty alternatives.
- Reduced motion must stop autoplay, parallax, automatic scrolling and decorative reveals while preserving usable content. Motion lasting over five seconds must have pause/stop/hide controls.
- Screen-reader testing must confirm headings, landmarks, expanded and selected states, progress and submission results. Tests must include a desktop and a mobile screen reader before claiming full conformance.

## Content and tone standards

Copy must be concise, specific and client-focused. Labels must describe outcomes. Solution copy must explain its intended context without inventing product specifications or prices. Unverified availability, fabricated reviews and invented service claims must not be introduced.

| Avoid | Use |
| --- | --- |
| Click here | Explore services |
| Submit | Send enquiry |
| Something went wrong | Your request could not be saved. Please try again. |
| Required | Enter your email address |

The local preview must state that enquiries are not sent. Preview-save feedback must describe browser storage only. A connected production flow must show delivery success only after the server confirms receipt.

## Anti-patterns and prohibited implementations

Components must not introduce raw local colours, invisible focus, placeholder-only labels, hover-only content, pointer-only comparisons or uncontrolled autoplay. Generic clickable containers must not replace semantic controls in newly authored components.

Responsive copies must not create duplicate control IDs or hidden keyboard targets. The supplied extraction counts—39 links, 23 buttons, 18 inputs, four cards, four navigation groups and two lists—must be treated as diagnostic inventory. QA must count unique visible controls separately from responsive copies, honeypots and decorative repeats; counts must not become quotas that add meaningless UI.

Migration must replace repeated local values with shared tokens and preserve source content hierarchy. Vendor runtime changes must be documented and verified after reference refreshes. Missing media must retain layout, long content must wrap, optional fields must remain optional and network failures must provide recovery.

## QA checklist

- [ ] Every route and homepage section must match reference hierarchy, layout and responsive behaviour, with the approved Stridz content and concept imagery.
- [ ] Every component must document default, hover, focus-visible, active, disabled, loading and error.
- [ ] Navigation, accordions, dropdowns, tabs, comparisons, galleries and forms must pass keyboard and touch checks.
- [ ] Contrast, focus, labels, errors, required states and announcements must pass measurable criteria.
- [ ] Reduced motion, zoom, long text, empty collections, failed images and network failures must be verified.
- [ ] Enquiry feedback must truthfully describe loading, success, failure and confirmation status.
- [ ] Desktop, tablet and mobile screenshots must be compared at matching viewport sizes and animation states.
- [ ] Image-refresh checks must cover per-slot static/runtime/CMS consistency, distinct page heroes, 14 distinct source lookbook photos, preserved product identities/comparison pairs and the official footer wordmark.
- [ ] Brochure file integrity, all eight source/cover pairs, categories, search, zero results and PDF new-tab/download behaviour must pass resource acceptance checks.
- [ ] Project provenance, all visible photos, incremental batches, modal keyboard/swipe/error states and focus restoration must pass resource acceptance checks.
- [ ] Resource pages must retain usable static content when JavaScript is unavailable.
- [ ] Original PDF accessibility limitations must be recorded; PDF conformance must remain unclaimed until a separate document audit passes.
- [ ] Full WCAG conformance must remain unclaimed until manual assistive-technology checks pass.

## Stridz content and image handoff

- Business identity must use Stridz Mobility. Products must cover circular glass, hydraulic, compact gearless and stairlift solutions. Services must cover installation, modernisation and maintenance.
- Contact links must use +91 98209 99715 and enquiry@stridzmobility.com. Address details must match the recorded existing-site source. Unverified opening hours and geographical coverage must not be invented.
- The sixteen generated images must be labelled as AI-generated design concepts. Planning and service imagery must not imply actual Stridz staff, clients or documented consultations. Comparisons must distinguish space concepts from design concepts. Images and captions must not claim completed projects.
- Product suitability, scope, specification and quotation must depend on the selected solution and a property-specific assessment.
- Prompts and source PNGs must remain available alongside optimized WebP assets in `assets/stridz/generated`. The original ten prompts must remain in `assets/stridz/generated/prompts.json`; the six refresh prompts, exact file mapping, concept disclosure and built-in generation mode must remain in `content/stridz-image-refresh-prompts.json`. Media replacements must use `content/stridz-media.json`, `content/stridz-media-overrides.json` and the reproducible compiler.
- Before public launch, the live enquiry processor and actual privacy arrangements must be documented and tested. Preview information must not be presented as an approved business privacy policy.

### Image curation and refresh contract

The six refreshed concepts must remain identifiable as `exterior-dusk`, `black-frame-atrium`, `cabin-walnut`, `control-detail`, `planning` and `curved-stairlift`. They must complement the original ten concepts rather than replace the four product identity images or break matched before/after compositions. Related product thumbnails may repeat their product image intentionally; a matched comparison must retain the same camera and space between its paired images.

Per-slot assignments must be maintained in `content/stridz-media-overrides.json`. The compiler must apply the same assignment to initial static HTML, the compiled visual runtime and CMS media records so a photo must not revert after the page mounts or a tab changes. New overrides must include an accurate alternative description whenever the subject changes. Existing-site photos must retain their source provenance and must not acquire an AI label; generated content must retain its concept disclosure.

Each main page hero must have a distinct assignment appropriate to its subject. The 14 homepage lookbook positions must use 14 distinct source photographs. Featured project selections should vary the form, viewpoint, material, setting and function rather than presenting several front-on lift doors together. Supporting imagery should include architecture, cabins, controls, planning and stairlifts where the accompanying copy supports them. The same photograph should not be repeated in adjacent sections solely to fill space. Brochure covers and original source gallery files must remain unchanged by concept refreshes.

The footer wordmark must use the official white Stridz logo on the dark footer surface. Its intrinsic proportions must be preserved and its alternative text must identify Stridz Mobility. Generated marks, the inherited salon wordmark and stretched logo images must not appear.

Image-refresh QA must compare the static fallback and mounted page at matching viewports, confirm that every curated media path resolves, check the 14 distinct lookbook assignments, verify the distinct main-page heroes, and confirm the original four product identities and all comparison pairs. Mobile crops must protect the relevant lift entrance, chair, control or architectural subject. The source set must retain 29 photo assets and the gallery must retain 28 photos. These acceptance checks must be marked pending until the refreshed implementation has been exercised; earlier passing reports must not be described as verification of the refresh.
