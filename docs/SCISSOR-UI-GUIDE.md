# Scissor UI implementation guide

## Context and goals

Recreate Scissor's warm, editorial hair studio website with consistent tokens, accessible interactions, responsive layouts and the reference's visual effects.

The reference presents a Brooklyn hair studio offering cuts, colour, grooming and care. The audience must be treated as prospective salon clients. The supplied extraction's “buyers, teams, and decision-makers” audience must not determine navigation or content without verification.

Coverage must include Home, About, Services, Stylists, four stylist profiles, Contact, Privacy and Terms. The homepage must include the hero, studio, expanding gallery, service accordion, benefits, transformations, team, visit steps, reviews, lookbook, FAQs, booking and footer.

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
| Navigation | Logo, primary links, booking action and mobile toggle must share destinations across variants. Each navigation group must have a descriptive landmark label. The mobile toggle must expose expanded state; Escape must close the menu and restore focus. Layout must switch before links overlap. |
| Links | Text must describe the destination. Enter, click and tap must reach the same valid target. Inline links must remain distinguishable without colour alone. Long labels must wrap. Unavailable destinations must become explanatory text. Disabled/loading/error must be not applicable for ordinary navigation; failed route content must expose recovery. |
| Buttons | Primary, secondary, glass, icon and text variants must share spacing and type tokens. Enter, Space, click and tap must activate once. Icon controls must have accessible names. Loading must preserve the label's meaning and prevent repeat activation. Long action labels must wrap without clipping. |
| Fields and forms | Anatomy must contain persistent label, control, optional hint and associated error. Input, date, textarea and select behaviour must retain keyboard support. Required markers must have a textual equivalent. Validation must preserve values and identify correction. Empty submissions must explain missing requirements. Success must state what happened and what happens next. |
| Cards | Image, title, supporting content and action must form one coherent item. Benefit, service and stylist variants must use shared gaps and heading presets. Interactive cards must have a clear destination; nested actions must remain independently operable. Static cards must mark interactive states not applicable. Missing images must preserve aspect ratio and descriptive content. |
| Lists and visit steps | Ordered steps must use an ordered list; other collections must use semantic lists where appropriate. Reading order must remain meaningful after layout collapse. Long items must grow vertically. Empty collections must show useful text or omit heading and section together. Hover/focus/active/disabled/loading/error must be not applicable for static list content. |
| Service/FAQ accordions | Each heading must have a named button and controlled panel. Enter, Space, click and tap must toggle once. Expanded state and panel relationships must be programmatic. Focus must stay on the trigger. Content must expand without clipping. Disabled/loading/error must be not applicable for the bundled static content. |
| Hero/gallery/reviews | Selected photo/review and navigation controls must have descriptive names and selected states. Pointer and touch must share selection behaviour. Swipe must supplement visible controls. Autoplay must have an accessible pause control and must stop for reduced motion. Single-item collections must remove unnecessary controls; empty or failed collections must provide a fallback. |
| Transformations | Labelled before/after images, selection tabs and slider must form one comparison. Slider arrows must adjust by one point, Shift+arrow by ten, Home to zero and End to one hundred. Drag and touch must update the same value. Tabs must support arrows, Home and End and expose selection. Missing images must show a descriptive fallback. |
| Lookbook | Scroll-driven image motion must preserve a meaningful static reading order. Reduced motion must remove nonessential movement. Keyboard users must reach subsequent content without traversing decorative duplicates. Empty/loading/error must use the gallery contract. |
| Footer | Explore, Visit and Contact groups must retain descriptive destinations at every breakpoint. Long addresses must wrap; phone and email must remain actionable. Link states must follow the shared navigation contract. |

Responsive layouts must retain all essential content and collapse by available space. Cards and galleries must preserve consistent aspect ratios and crops that protect faces and hairstyles. Overflow must wrap or use a labelled local scroll region; whole-page horizontal overflow must not occur at 320px.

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

Copy must be concise, specific and client-focused. Labels must describe outcomes. Service copy must explain duration and starting-price basis where supplied. Unverified availability, fabricated reviews and invented service claims must not be introduced.

| Avoid | Use |
| --- | --- |
| Click here | Explore services |
| Submit | Send booking request |
| Something went wrong | Your request could not be saved. Please try again. |
| Required | Enter your email address |

The local preview must not claim that a salon appointment was confirmed. A connected production booking flow must distinguish a received request from a confirmed appointment.

## Anti-patterns and prohibited implementations

Components must not introduce raw local colours, invisible focus, placeholder-only labels, hover-only content, pointer-only comparisons or uncontrolled autoplay. Generic clickable containers must not replace semantic controls in newly authored components.

Responsive copies must not create duplicate control IDs or hidden keyboard targets. The supplied extraction counts—39 links, 23 buttons, 18 inputs, four cards, four navigation groups and two lists—must be treated as diagnostic inventory. QA must count unique visible controls separately from responsive copies, honeypots and decorative repeats; counts must not become quotas that add meaningless UI.

Migration must replace repeated local values with shared tokens and preserve source content hierarchy. Vendor runtime changes must be documented and verified after reference refreshes. Missing media must retain layout, long content must wrap, optional fields must remain optional and network failures must provide recovery.

## QA checklist

- [ ] Every route and homepage section must match reference hierarchy, layout, imagery and responsive behaviour.
- [ ] Every component must document default, hover, focus-visible, active, disabled, loading and error.
- [ ] Navigation, accordions, dropdowns, tabs, comparisons, galleries and forms must pass keyboard and touch checks.
- [ ] Contrast, focus, labels, errors, required states and announcements must pass measurable criteria.
- [ ] Reduced motion, zoom, long text, empty collections, failed images and network failures must be verified.
- [ ] Booking feedback must truthfully describe loading, success, failure and confirmation status.
- [ ] Desktop, tablet and mobile screenshots must be compared at matching viewport sizes and animation states.
- [ ] Full WCAG conformance must remain unclaimed until manual assistive-technology checks pass.
