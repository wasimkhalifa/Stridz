/* Local integration layer. Published visual/motion modules live in vendor/framer.
   This file owns accessibility and preview-only form behaviour. */
(() => {
  'use strict';
  const originalMatchMedia = window.matchMedia.bind(window);
  const reducedMotion = originalMatchMedia('(prefers-reduced-motion: reduce)');
  let formSequence = 0;
  let scheduled = false;
  let hydrated = false;
  let paused = reducedMotion.matches;
  const motionQueries = new Map();
  // Supply the same motion preference to the published animation components
  // and the visible pause control. Native CSS media queries keep working too.
  window.matchMedia = query => {
    if (!query.includes('prefers-reduced-motion')) return originalMatchMedia(query);
    if (!motionQueries.has(query)) {
      const result = new EventTarget();
      Object.defineProperties(result, {
        media: { value: query },
        matches: { get: () => query.includes('no-preference') ? !paused : paused },
      });
      result.addListener = listener => result.addEventListener('change', listener);
      result.removeListener = listener => result.removeEventListener('change', listener);
      motionQueries.set(query, result);
    }
    return motionQueries.get(query);
  };
  const errorText = {
    name: 'Enter your full name.',
    phone: 'Enter your phone number.',
    email: 'Enter a valid email address.',
    service: 'Choose a solution.',
  };

  function message(form, text, state) {
    let status = form.querySelector('.local-form-status');
    if (!status) {
      status = document.createElement('p');
      status.className = 'local-form-status';
      status.setAttribute('role', 'status');
      status.setAttribute('aria-live', 'polite');
      form.append(status);
    }
    status.dataset.state = state;
    status.textContent = text;
    return status;
  }

  // Window capture runs before the source's React form handler. This is a local
  // preview: it must never send enquiry details to a third-party service.
  window.addEventListener('submit', async event => {
    const form = event.target;
    if (!(form instanceof HTMLFormElement)) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    if (form.getAttribute('aria-busy') === 'true') return;
    const fields = ['name', 'phone', 'email', 'service'];
    const values = {};
    let firstInvalid;
    for (const name of fields) {
      const field = form.querySelector(`[name="${name}"]`);
      const value = field?.value.trim() || '';
      values[name] = value;
      const invalid = !value || (name === 'email' && field.validity.typeMismatch);
      const control = name === 'service' ? form.querySelector('[aria-haspopup="listbox"]') : field;
      control?.setAttribute('aria-invalid', String(invalid));
      if (invalid) firstInvalid ||= control;
    }
    if (firstInvalid) {
      const summary = message(form, 'Please enter your name, phone, email and solution before saving your preview enquiry.', 'error');
      summary.id ||= `enquiry-error-${++formSequence}`;
      firstInvalid.setAttribute('aria-describedby', summary.id);
      firstInvalid.focus();
      return;
    }
    const submit = form.querySelector('[type="submit"]');
    form.setAttribute('aria-busy', 'true');
    if (submit) submit.disabled = true;
    message(form, 'Saving your preview enquiry…', 'loading');
    try {
      const request = {
        ...values,
        date: form.querySelector('[name="preferred-date"]')?.value || '',
        projectStage: form.querySelector('[name="stylist"]')?.value || '',
        message: form.querySelector('textarea')?.value || '',
        savedAt: new Date().toISOString(),
      };
      // No contact details leave the device. One most recent request is stored.
      sessionStorage.setItem('stridz-preview-enquiry', JSON.stringify(request));
      await new Promise(resolve => requestAnimationFrame(resolve));
      message(form, 'Saved in this browser preview only. Your enquiry has not been sent. Call +91 98209 99715 or email enquiry@stridzmobility.com to contact Stridz.', 'success');
    } catch {
      message(form, 'Your preview entry could not be saved. Please try again or call +91 98209 99715.', 'error');
    } finally {
      form.removeAttribute('aria-busy');
      if (submit) submit.disabled = false;
    }
  }, true);

  window.addEventListener('invalid', event => {
    const field = event.target;
    if (!(field instanceof HTMLElement) || !field.closest('form')) return;
    field.setAttribute('aria-invalid', 'true');
    const form = field.closest('form');
    const status = message(form, errorText[field.getAttribute('name')] || 'Please check the highlighted field.', 'error');
    status.id ||= `enquiry-error-${++formSequence}`;
    field.setAttribute('aria-describedby', status.id);
  }, true);
  window.addEventListener('input', event => {
    event.target.removeAttribute?.('aria-invalid');
  });

  function setMotion(value) {
    const changed = paused !== value;
    paused = value;
    document.documentElement.classList.toggle('motion-paused', value);
    if (window.lenis?.options) window.lenis.options.smoothWheel = !value;
    if (changed) motionQueries.forEach(result => {
      const event = new Event('change');
      Object.defineProperties(event, { matches: { value: result.matches }, media: { value: result.media } });
      result.dispatchEvent(event);
      result.onchange?.(event);
    });
    document.getAnimations().forEach(animation => {
      if (value) settleAnimation(animation);
      else if (animation.scissorPaused) { animation.play(); animation.scissorPaused = false; }
    });
    document.querySelectorAll('video').forEach(video => value ? video.pause() : undefined);
    const button = document.querySelector('.motion-control');
    if (button) {
      button.setAttribute('aria-pressed', String(value));
      button.setAttribute('aria-label', value ? 'Resume animations' : 'Pause animations');
      button.title = value ? 'Resume animations' : 'Pause animations';
      button.textContent = value ? '▶' : 'Ⅱ';
    }
    window.dispatchEvent(new CustomEvent('scissor:motion', { detail: { paused: value } }));
  }

  function settleAnimation(animation) {
    const timing = animation.effect?.getComputedTiming();
    if (timing && Number.isFinite(timing.endTime)) {
      try {
        animation.finish();
        animation.commitStyles?.();
        animation.cancel();
        return;
      } catch { /* An unfinished external timeline can still be paused. */ }
    }
    animation.pause();
    animation.scissorPaused = true;
  }

  function enhance() {
    scheduled = false;
    const main = document.getElementById('main');
    if (main) {
      main.setAttribute('role', 'main');
      main.tabIndex = -1;
    }
    document.querySelectorAll('form').forEach(form => {
      if (!form.querySelector('.preview-form-note')) {
        const note = document.createElement('p');
        note.className = 'concept-note preview-form-note';
        note.textContent = 'Preview form — please call or email Stridz to send your enquiry.';
        form.prepend(note);
      }
    });
    const hero = document.querySelector('#hero');
    if (hero && !hero.querySelector('.hero-concept-note')) {
      const note = document.createElement('p');
      note.className = 'hero-concept-note';
      note.textContent = 'AI-generated architectural concept';
      hero.append(note);
    }
    const contentStart = document.querySelector('#hero, #header');
    const skipLink = document.querySelector('.skip-link');
    if (contentStart && skipLink) {
      contentStart.tabIndex = -1;
      skipLink.setAttribute('href', '#' + contentStart.id);
    }
    document.querySelectorAll('a[href^="./"]').forEach(link => {
      link.setAttribute('href', '/' + link.getAttribute('href').slice(2));
    });
    document.querySelectorAll('button[data-framer-name="Menu Toggle"]').forEach(button => {
      button.setAttribute('aria-expanded', String(button.getAttribute('aria-label') === 'Close menu'));
      const links = button.closest('nav')?.querySelector('[data-framer-name="Links"]');
      if (links) {
        links.id ||= 'scissor-navigation-links';
        button.setAttribute('aria-controls', links.id);
      }
    });
    // Give each responsive form its own label/control IDs, without changing
    // visual styling or the original field event handlers.
    document.querySelectorAll('form:not([data-local-ready])').forEach(form => {
      form.dataset.localReady = 'true';
      const prefix = `booking-${++formSequence}-`;
      form.querySelectorAll('[id]').forEach(control => {
        const oldId = control.id;
        form.querySelectorAll('label').forEach(label => {
          if (label.htmlFor === oldId) label.htmlFor = prefix + oldId;
        });
        control.id = prefix + oldId;
      });
      const phone = form.querySelector('[name="phone"]');
      if (phone) { phone.setAttribute('type', 'tel'); phone.setAttribute('inputmode', 'tel'); }
      form.querySelectorAll('[aria-hidden="true"]').forEach(field => field.tabIndex = -1);
      const date = form.querySelector('[type="date"]');
      if (date) {
        const now = new Date();
        date.min = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`;
      }
    });
    // The reference's toggle buttons only have generic icon labels. Give each
    // one its visible heading so they remain understandable out of context.
    document.querySelectorAll('button[data-framer-name="Toggle"]').forEach(button => {
      const group = button.closest('[data-framer-name="Header"]') || button.parentElement;
      const heading = group?.querySelector('h2,h3,h4');
      if (heading?.textContent.trim()) button.setAttribute('aria-label', heading.textContent.trim());
      const item = group.parentElement;
      const open = item?.getAttribute('data-framer-name')?.startsWith('Open');
      button.setAttribute('aria-expanded', String(Boolean(open)));
      // The original Header is also clickable. Keep one keyboard stop.
      group.tabIndex = -1;
      let panel = item?.querySelector('[data-framer-name="Details"], [data-framer-name="Answer"]');
      button.dataset.localPanelId ||= `accordion-panel-${++formSequence}`;
      const placeholder = item?.querySelector('[data-local-empty-panel]');
      if (panel && placeholder) placeholder.remove();
      if (!panel && !placeholder) {
        panel = document.createElement('div');
        panel.dataset.localEmptyPanel = 'true';
        panel.hidden = true;
        item.append(panel);
      } else if (!panel) panel = placeholder;
      if (panel) {
        panel.id = button.dataset.localPanelId;
        button.id ||= `accordion-toggle-${++formSequence}`;
        button.setAttribute('aria-controls', panel.id);
        panel.setAttribute('role', 'region');
        panel.setAttribute('aria-labelledby', button.id);
      }
    });
    const comparison = document.querySelector('#transformations');
    if (comparison) {
      const tabs = [...comparison.querySelectorAll('button')].filter(button => button.textContent.trim());
      if (tabs.length === 3) {
        tabs[0].parentElement.setAttribute('role', 'tablist');
        tabs[0].parentElement.setAttribute('aria-label', 'Home design concepts');
        tabs.forEach((tab, index) => {
          const selected = tab.dataset.localSelected === 'true' ||
            (tab.dataset.localSelected === undefined && tab.getAttribute('data-framer-name') === 'Active');
          tab.setAttribute('role', 'tab');
          tab.setAttribute('aria-selected', String(selected));
          tab.tabIndex = selected ? 0 : -1;
          tab.id ||= `transformation-tab-${index}`;
          if (!tab.dataset.keyboardReady) {
            tab.dataset.keyboardReady = 'true';
            tab.addEventListener('click', () => tabs.forEach(item => {
              item.dataset.localSelected = String(item === tab);
              item.setAttribute('aria-selected', String(item === tab));
              item.tabIndex = item === tab ? 0 : -1;
            }));
            tab.addEventListener('keydown', event => {
              let next;
              if (event.key === 'ArrowRight') next = (index + 1) % tabs.length;
              else if (event.key === 'ArrowLeft') next = (index + tabs.length - 1) % tabs.length;
              else if (event.key === 'Home') next = 0;
              else if (event.key === 'End') next = tabs.length - 1;
              else return;
              event.preventDefault();
              tabs[next].click();
              tabs[next].focus();
            });
          }
        });
      }
    }
    document.querySelectorAll('[data-framer-name="Before After Slider"] [tabindex="0"]').forEach(handle => {
      handle.setAttribute('role', 'slider');
      handle.setAttribute('aria-label', 'Compare space and design concepts');
      handle.setAttribute('aria-valuemin', '0');
      handle.setAttribute('aria-valuemax', '100');
      const currentValue = parseFloat(handle.parentElement.style.left);
      handle.setAttribute('aria-valuenow', String(Math.round(Number.isFinite(currentValue) ? currentValue : 50)));
      if (!handle.dataset.keyboardReady) {
        handle.dataset.keyboardReady = 'true';
        handle.addEventListener('keydown', event => {
          let value = parseFloat(handle.parentElement.style.left);
          if (!Number.isFinite(value)) value = 50;
          const step = event.shiftKey ? 10 : 1;
          if (event.key === 'ArrowLeft' || event.key === 'ArrowDown') value -= step;
          else if (event.key === 'ArrowRight' || event.key === 'ArrowUp') value += step;
          else if (event.key === 'Home') value = 0;
          else if (event.key === 'End') value = 100;
          else return;
          event.preventDefault();
          value = Math.max(0, Math.min(100, value));
          const surface = handle.parentElement.parentElement;
          const bounds = surface.getBoundingClientRect();
          // Drive the original React slider so pointer and keyboard share state.
          surface.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, clientX: bounds.left + bounds.width * value / 100, clientY: bounds.top + bounds.height / 2 }));
          window.dispatchEvent(new MouseEvent('mouseup', { bubbles: true }));
          handle.setAttribute('aria-valuenow', String(value));
        });
        new MutationObserver(() => handle.setAttribute('aria-valuenow', String(Math.round(parseFloat(handle.parentElement.style.left) || 0))))
          .observe(handle.parentElement, { attributes: true, attributeFilter: ['style'] });
      }
    });
    if (paused) document.getAnimations().forEach(settleAnimation);
  }

  function queueEnhancement() {
    if (!hydrated) return;
    if (!scheduled) { scheduled = true; requestAnimationFrame(enhance); }
  }
  document.addEventListener('DOMContentLoaded', () => {
    const control = document.createElement('button');
    control.type = 'button';
    control.className = 'motion-control';
    control.setAttribute('aria-label', 'Pause animations');
    control.addEventListener('click', () => setMotion(!paused));
    document.body.append(control);
    setMotion(paused);
    window.addEventListener('popstate', queueEnhancement);
    document.addEventListener('framer:pageview', queueEnhancement);
    reducedMotion.addEventListener('change', event => setMotion(event.matches));
  });
  function activate() {
    if (hydrated) return;
    hydrated = true;
    enhance();
    new MutationObserver(queueEnhancement).observe(document.getElementById('main') || document.body,
      { childList: true, subtree: true, attributes: true, attributeFilter: ['data-framer-name', 'class'] });
  }
  window.addEventListener('scissor:ready', activate, { once: true });
  if (window.__stridzHydrated) activate();
})();
