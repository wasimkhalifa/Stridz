/* Authored resource pages and homepage additions. Original visual runtime stays intact. */
(() => {
  'use strict';
  const data = window.STRIDZ_RESOURCES;
  if (!data) return;
  const esc = value => String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const arrow = '<span aria-hidden="true">↗</span>';
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  let revealObserver;
  function reveal(root = document) {
    if (reduced.matches || document.documentElement.classList.contains('motion-paused')) return;
    document.documentElement.classList.add('r-motion-ready');
    revealObserver ||= new IntersectionObserver(entries => entries.forEach(entry => {
      if (entry.isIntersecting) { entry.target.classList.add('is-visible'); revealObserver.unobserve(entry.target); }
    }), {threshold: .08});
    root.querySelectorAll('.r-reveal:not([data-reveal-ready])').forEach(card => {
      card.dataset.revealReady = 'true';
      revealObserver.observe(card);
    });
  }
  function brochureCard(b) {
    const size = (b.bytes / 1024 / 1024).toFixed(1) + ' MB';
    return `<article class="r-brochure-card r-reveal"><a class="r-cover" href="${esc(b.pdfpath)}" target="_blank" rel="noopener" aria-label="View ${esc(b.title)} PDF (opens in a new tab)"><img src="${esc(b.coverpath)}" alt="${esc(b.title)} brochure cover" width="${b.coverWidth}" height="${b.coverHeight}" loading="lazy" decoding="async">${arrow}</a><div class="r-card-meta"><span>${esc(b.category)}</span><span>PDF · ${size}</span></div><h3>${esc(b.title)}</h3><p>${esc(b.description)}</p><div class="r-card-actions"><a class="r-download" href="${esc(b.pdfpath)}" download aria-label="Download ${esc(b.title)} PDF, ${size}">Download PDF <span aria-hidden="true">↓</span></a><a class="r-text-link" href="/brochures#${esc(b.id)}">View details ${arrow}</a></div><span class="r-page-count">${b.pages} pages</span></article>`;
  }
  function projectCard(p, index) {
    return `<article class="r-project-card r-reveal"><a class="r-project-image" href="/projects" aria-label="Explore ${esc(p.title)} in the project gallery"><img src="${esc(p.image)}" alt="${esc(p.alt)}" width="${p.width}" height="${p.height}" loading="lazy" decoding="async">${arrow}</a><div class="r-card-meta"><span>${esc(p.category)}</span><span>${String(index + 1).padStart(2, '0')}</span></div><h3>${esc(p.title)}</h3></article>`;
  }
  function navigation() {
    document.querySelectorAll('nav[name="Nav"], nav[aria-label="Footer navigation"]').forEach(nav => {
      nav.querySelectorAll('a').forEach(a => {
        if (a.textContent.trim() === 'Approach') { a.textContent = 'Projects'; a.setAttribute('href', '/projects'); }
        if (a.textContent.trim() === 'Brochures' && a.getAttribute('href') !== '/brochures') a.setAttribute('href', '/brochures');
      });
      if (nav.getAttribute('name') !== 'Nav') return;
      const links = nav.querySelector('[data-framer-name="Links"]');
      if (!links || [...links.querySelectorAll('a')].some(a => a.textContent.trim() === 'Brochures')) return;
      const contact = [...links.querySelectorAll('a')].find(a => a.textContent.trim() === 'Contact');
      if (!contact) return;
      let template = contact;
      while (template.parentElement !== links) template = template.parentElement;
      const clone = template.cloneNode(true);
      clone.classList.add('r-added-navigation');
      clone.querySelectorAll('[id]').forEach(el => el.removeAttribute('id'));
      clone.querySelectorAll('a').forEach(a => { a.textContent = 'Brochures'; a.setAttribute('href', '/brochures'); });
      links.insertBefore(clone, template);
    });
    // The original footer's standalone brochure link now opens the local library.
    document.querySelectorAll('a').forEach(a => {
      if (a.textContent.trim() === 'Brochures' && a.getAttribute('href') !== '/brochures') a.setAttribute('href', '/brochures');
    });
  }
  function addHomepageSections() {
    if (location.pathname !== '/') { document.querySelectorAll('.r-home-extra').forEach(el => el.remove()); return; }
    const solutions = document.getElementById('stylists');
    if (solutions && !document.getElementById('projects')) {
      const section = document.createElement('section');
      section.className = 'resource-section r-home-extra';
      section.id = 'projects';
      section.setAttribute('aria-labelledby', 'home-projects-title');
      section.innerHTML = `<div class="r-shell"><div class="r-section-heading"><div><span class="r-kicker">Projects & inspiration</span><h2 id="home-projects-title">Every space.<br><span>Its own story.</span></h2><p>Glass forms, considered interiors and everyday accessibility. A closer look at the Stridz collection.</p></div><a class="r-button r-button--outline" href="/projects">Explore projects ${arrow}</a></div><div class="r-project-grid is-featured">${data.featured.map(projectCard).join('')}</div></div>`;
      solutions.insertAdjacentElement('afterend', section);
      reveal(section);
    }
    const faq = document.getElementById('faq');
    if (faq && !document.getElementById('brochures')) {
      const section = document.createElement('section');
      section.className = 'resource-section r-home-extra';
      section.id = 'brochures';
      section.setAttribute('aria-labelledby', 'home-brochures-title');
      const featured = [data.brochures[0], data.brochures[1], data.brochures[3]];
      section.innerHTML = `<div class="r-shell"><div class="r-section-heading"><div><span class="r-kicker">The brochure library</span><h2 id="home-brochures-title">Find your next level,<br><span>in detail.</span></h2><p>Explore the collections, compare the possibilities and keep the details that matter to your home.</p></div><a class="r-button r-button--outline" href="/brochures">View all ${data.brochures.length} brochures ${arrow}</a></div><div class="r-brochure-grid">${featured.map(brochureCard).join('')}</div></div>`;
      faq.insertAdjacentElement('beforebegin', section);
      reveal(section);
    }
  }
  // These authored pages use normal browser navigation outside the bundled router.
  document.addEventListener('click', event => {
    const a = event.target.closest('a');
    if (!a || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || a.target === '_blank') return;
    const url = new URL(a.href, location.origin);
    if (url.origin === location.origin && ['/projects', '/brochures'].includes(url.pathname)) {
      event.preventDefault(); event.stopImmediatePropagation(); location.assign(url.href);
    }
  }, true);
  function initMenu() {
    const toggle = document.querySelector('.r-menu-toggle');
    const nav = document.querySelector('.r-primary-nav');
    if (!toggle || !nav) return;
    const close = () => {
      toggle.setAttribute('aria-expanded', 'false'); toggle.setAttribute('aria-label', 'Open menu');
      document.body.classList.remove('r-menu-open'); document.body.style.overflow = '';
    };
    toggle.addEventListener('click', () => {
      const open = toggle.getAttribute('aria-expanded') !== 'true';
      toggle.setAttribute('aria-expanded', String(open)); toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
      document.body.classList.toggle('r-menu-open', open); document.body.style.overflow = open ? 'hidden' : '';
    });
    document.addEventListener('keydown', event => {
      if (toggle.getAttribute('aria-expanded') !== 'true') return;
      if (event.key === 'Escape') { close(); toggle.focus(); }
      if (event.key === 'Tab') {
        const targets = [toggle, ...nav.querySelectorAll('a')];
        if (!event.shiftKey && document.activeElement === targets.at(-1)) { event.preventDefault(); toggle.focus(); }
        else if (event.shiftKey && document.activeElement === toggle) { event.preventDefault(); targets.at(-1).focus(); }
      }
    });
    nav.addEventListener('click', event => { if (event.target.closest('a')) close(); });
    window.matchMedia('(min-width: 810px)').addEventListener('change', e => { if (e.matches) close(); });
  }
  function initLibrary() {
    const library = document.querySelector('[data-library]');
    if (!library) return;
    document.body.classList.add('r-ready');
    const cards = [...library.querySelectorAll('[data-resource-card]')];
    const buttons = [...library.querySelectorAll('[data-filter]')];
    const search = library.querySelector('input[type="search"]');
    const more = library.querySelector('.r-more');
    let category = 'All', limit = 12;
    const filter = () => {
      const query = search.value.trim().toLocaleLowerCase();
      let matches = 0, shown = 0;
      cards.forEach(card => {
        const match = (category === 'All' || card.dataset.category === category) && card.dataset.search.toLocaleLowerCase().includes(query);
        card.dataset.matches = String(match);
        if (match) matches++;
        const visible = match && (!more || matches <= limit);
        card.hidden = !visible;
        if (visible) { shown++; if (reduced.matches) card.classList.add('is-visible'); }
      });
      const noun = library.dataset.library === 'brochures' ? 'brochure' : 'photo';
      library.querySelector('[data-result-count]').textContent = more && shown < matches ? `Showing ${shown} of ${matches} photos` : `${matches} ${noun}${matches === 1 ? '' : 's'}`;
      library.querySelector('.r-empty').hidden = matches > 0;
      if (more) { more.hidden = shown >= matches; more.textContent = `Show ${Math.min(12, matches - shown)} more photos ↓`; }
      reveal(library);
    };
    buttons.forEach(button => button.addEventListener('click', () => {
      category = button.dataset.filter; limit = 12;
      buttons.forEach(b => b.setAttribute('aria-pressed', String(b === button))); filter();
    }));
    search.addEventListener('input', () => { limit = 12; filter(); });
    library.querySelector('.r-reset').addEventListener('click', () => {
      category = 'All'; search.value = ''; limit = 12;
      buttons.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.filter === 'All'))); filter(); search.focus();
    });
    more?.addEventListener('click', () => {
      const previousLimit = limit;
      limit += 12; filter();
      const shown = cards.filter(card => !card.hidden);
      shown[previousLimit]?.querySelector('a')?.focus();
    });
    filter();
  }
  function initLightbox() {
    const dialog = document.querySelector('.r-lightbox');
    if (!dialog) return;
    const image = dialog.querySelector('img'), stage = dialog.querySelector('.r-lightbox-stage');
    const title = dialog.querySelector('figcaption'), count = dialog.querySelector('[data-lightbox-count]');
    title.setAttribute('aria-live', 'polite'); title.setAttribute('aria-atomic', 'true');
    const error = dialog.querySelector('.r-image-error');
    let photos = [], position = 0, returnTo, startX, startY;
    const show = index => {
      position = (index + photos.length) % photos.length;
      const photo = photos[position];
      stage.setAttribute('aria-busy', 'true'); error.hidden = true; image.hidden = false;
      title.textContent = photo.title; image.alt = photo.alt;
      count.textContent = `${String(position + 1).padStart(2, '0')} / ${String(photos.length).padStart(2, '0')} · ${photo.category}`;
      image.src = photo.image;
      if (image.complete && image.naturalWidth) stage.setAttribute('aria-busy', 'false');
    };
    image.addEventListener('load', () => stage.setAttribute('aria-busy', 'false'));
    image.addEventListener('error', () => { stage.setAttribute('aria-busy', 'false'); error.hidden = false; image.hidden = true; });
    document.addEventListener('click', event => {
      const link = event.target.closest('[data-project-id]');
      if (!link || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault(); returnTo = link;
      photos = [...document.querySelectorAll('[data-resource-card][data-matches="true"] [data-project-id]')].map(a => data.projects.find(p => p.id === a.dataset.projectId)).filter(Boolean);
      const index = photos.findIndex(p => p.id === link.dataset.projectId);
      show(index); dialog.showModal(); document.body.style.overflow = 'hidden'; dialog.querySelector('.r-lightbox-close').focus();
    });
    dialog.querySelector('.r-lightbox-close').addEventListener('click', () => dialog.close());
    dialog.querySelector('.r-lightbox-previous').addEventListener('click', () => show(position - 1));
    dialog.querySelector('.r-lightbox-next').addEventListener('click', () => show(position + 1));
    dialog.addEventListener('keydown', event => {
      if (event.key === 'ArrowRight') { event.preventDefault(); show(position + 1); }
      else if (event.key === 'ArrowLeft') { event.preventDefault(); show(position - 1); }
    });
    dialog.addEventListener('click', event => {
      if (event.target === dialog) { const r = dialog.getBoundingClientRect(); if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) dialog.close(); }
    });
    dialog.addEventListener('close', () => { document.body.style.overflow = ''; returnTo?.focus(); });
    image.addEventListener('touchstart', event => { startX = event.changedTouches[0].clientX; startY = event.changedTouches[0].clientY; }, {passive: true});
    image.addEventListener('touchend', event => {
      if (startX === undefined) return;
      const delta = event.changedTouches[0].clientX - startX;
      const vertical = event.changedTouches[0].clientY - startY;
      if (Math.abs(delta) > 50 && Math.abs(delta) > Math.abs(vertical) * 1.2) show(position + (delta < 0 ? 1 : -1));
      startX = startY = undefined;
    }, {passive: true});
  }
  function initNativeMotion() {
    const control = document.createElement('button'); control.className = 'motion-control'; control.type = 'button';
    const update = paused => {
      document.documentElement.classList.toggle('motion-paused', paused);
      control.setAttribute('aria-pressed', String(paused)); control.setAttribute('aria-label', paused ? 'Resume animations' : 'Pause animations');
      control.textContent = paused ? '▶' : 'Ⅱ';
    };
    update(reduced.matches); control.addEventListener('click', () => update(!document.documentElement.classList.contains('motion-paused')));
    reduced.addEventListener('change', event => update(event.matches)); document.body.append(control);
  }
  function start() {
    if (document.body.dataset.resourcePage) { initMenu(); initLibrary(); initLightbox(); initNativeMotion(); reveal(); return; }
    let scheduled = false;
    const enhance = () => { scheduled = false; if (!window.__stridzHydrated) return; navigation(); addHomepageSections(); };
    const queue = () => { if (!scheduled) { scheduled = true; requestAnimationFrame(enhance); } };
    window.addEventListener('scissor:ready', queue); document.addEventListener('framer:pageview', queue);
    new MutationObserver(queue).observe(document.getElementById('main') || document.body, {childList: true, subtree: true});
    queue();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, {once: true}); else start();
})();
