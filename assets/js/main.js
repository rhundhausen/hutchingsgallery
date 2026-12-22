// LaVere Hutchings · small, dependency-free behaviours.

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---- mobile nav --------------------------------------------------------- */
const toggle = $('.nav-toggle');
if (toggle) {
  toggle.addEventListener('click', () => {
    const open = toggle.getAttribute('aria-expanded') !== 'true';
    toggle.setAttribute('aria-expanded', open);
    $('#site-nav').classList.toggle('open', open);
  });
}

/* ---- hero: paintings cross-fade like a slow wash ------------------------ */
const stage = $('[data-rotator]');
if (stage) {
  const slides = $$('.hero-slide', stage);
  const title = $('[data-plate-title]');
  const size = $('[data-plate-size]');
  const medium = $('[data-plate-medium]');
  const plate = $('.hero-plate');
  let i = 0;
  const show = (n) => {
    slides[i].classList.remove('is-on');
    i = (n + slides.length) % slides.length;
    const s = slides[i];
    s.classList.add('is-on');
    const [t, z, m] = s.dataset.plate.split('|');
    plate.classList.add('fade');
    setTimeout(() => {
      title.textContent = t;
      size.textContent = z.replace(/\s*in$/, '');
      if (medium && m) medium.textContent = m;
      plate.classList.remove('fade');
    }, 500);
  };
  if (slides.length > 1 && !calm) {
    let timer = setInterval(() => show(i + 1), 6500);
    stage.addEventListener('mouseenter', () => clearInterval(timer));
    stage.addEventListener('mouseleave', () => { timer = setInterval(() => show(i + 1), 6500); });
  }
}

/* ---- gallery rooms (filters) -------------------------------------------- */
const gallery = $('[data-gallery]');
const filters = $$('[data-filter]');
if (gallery && filters.length) {
  const cards = $$('.card', gallery);
  const note = $('[data-room-note]');
  const apply = (key, push) => {
    let any = false;
    filters.forEach((b) => b.setAttribute('aria-pressed', b.dataset.filter === key));
    cards.forEach((c) => {
      const on = key === 'all' || c.dataset.subject === key;
      c.hidden = !on;
      if (on) any = true;
    });
    if (!any) apply('all');
    const btn = filters.find((b) => b.dataset.filter === key);
    if (note) note.textContent = btn && btn.dataset.blurb ? btn.dataset.blurb : '';
    if (push) history.replaceState(null, '', key === 'all' ? location.pathname : `#${key}`);
  };
  filters.forEach((b) => b.addEventListener('click', () => apply(b.dataset.filter, true)));
  const fromHash = location.hash.slice(1);
  if (fromHash && filters.some((b) => b.dataset.filter === fromHash)) apply(fromHash);
}

/* ---- lightbox ----------------------------------------------------------- */
// Any element with [data-lightbox] groups the links inside it.
const groups = $$('[data-lightbox]');
if (groups.length) {
  const box = document.createElement('div');
  box.className = 'lightbox';
  box.setAttribute('role', 'dialog');
  box.setAttribute('aria-modal', 'true');
  box.setAttribute('aria-label', 'Painting viewer');
  box.innerHTML = `
    <figure><img alt=""></figure>
    <div class="lb-bar"><span class="lb-title"></span><span class="lb-meta"></span><a class="lb-more" href="#">About this painting &rarr;</a></div>
    <button class="lb-close" aria-label="Close">&times;</button>
    <button class="lb-prev" aria-label="Previous">&larr;</button>
    <button class="lb-next" aria-label="Next">&rarr;</button>`;
  document.body.append(box);
  const img = $('img', box);
  let items = [];
  let at = 0;
  let lastFocus = null;

  const render = () => {
    const a = items[at];
    img.classList.add('loading');
    const src = a.dataset.full || a.getAttribute('href');
    const pre = new Image();
    pre.onload = () => { img.src = src; img.classList.remove('loading'); };
    pre.src = src;
    img.alt = a.dataset.title || '';
    $('.lb-title', box).textContent = a.dataset.title || '';
    $('.lb-meta', box).textContent = a.dataset.meta || '';
    const more = $('.lb-more', box);
    const page = a.dataset.page || (a.dataset.full ? a.getAttribute('href') : '');
    more.hidden = !page || page === location.pathname;
    if (page) more.href = page;
    const many = items.length > 1;
    $('.lb-prev', box).hidden = !many;
    $('.lb-next', box).hidden = !many;
  };
  const open = (list, n) => {
    items = list; at = n; lastFocus = document.activeElement;
    render();
    box.classList.add('open');
    document.documentElement.style.overflow = 'hidden';
    $('.lb-close', box).focus();
  };
  const close = () => {
    box.classList.remove('open');
    document.documentElement.style.overflow = '';
    if (lastFocus) lastFocus.focus();
  };
  const step = (d) => { at = (at + d + items.length) % items.length; render(); };

  groups.forEach((g) => {
    g.addEventListener('click', (e) => {
      const a = e.target.closest('a[data-full], a[data-zoom]');
      if (!a || !g.contains(a) || e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      const list = $$('a[data-full], a[data-zoom]', g).filter((x) => !x.closest('[hidden]'));
      open(list, list.indexOf(a));
    });
  });
  $('.lb-close', box).addEventListener('click', close);
  $('.lb-prev', box).addEventListener('click', () => step(-1));
  $('.lb-next', box).addEventListener('click', () => step(1));
  box.addEventListener('click', (e) => { if (e.target === box || e.target.tagName === 'FIGURE') close(); });
  document.addEventListener('keydown', (e) => {
    if (!box.classList.contains('open')) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') step(-1);
    if (e.key === 'ArrowRight') step(1);
  });
  let x0 = null;
  box.addEventListener('touchstart', (e) => { x0 = e.touches[0].clientX; }, { passive: true });
  box.addEventListener('touchend', (e) => {
    if (x0 === null) return;
    const dx = e.changedTouches[0].clientX - x0;
    if (Math.abs(dx) > 50) step(dx < 0 ? 1 : -1);
    x0 = null;
  });
}

/* ---- contact form: send in place, without leaving the page ------------- */
const cform = $('[data-contact]');
if (cform) {
  cform.elements.t.value = Date.now();
  const err = $('[data-cf-error]');
  if (new URLSearchParams(location.search).has('error')) err.hidden = false;
  // Until the form is switched on (contactFormLive in hugo.toml), Send only explains that.
  if (cform.hasAttribute('data-cf-off')) {
    $('button[type=submit]', cform).addEventListener('click', (e) => {
      e.preventDefault();
      $('[data-cf-dialog]').showModal();
    });
  }
  // Cloudflare Turnstile ("not a robot" check). The script is loaded here, after the callback
  // exists; if it is blocked or never loads, the visitor is told why the form cannot send.
  const ts = !cform.hasAttribute('data-cf-off') && $('[data-cf-turnstile]', cform);
  let tsWidget = null;
  const tsFail = (msg) => {
    err.textContent = msg || 'The "not a robot" check could not load, so the form cannot send. Please allow challenges.cloudflare.com (some ad or privacy blockers stop it) and reload the page.';
    err.hidden = false;
  };
  const tsToken = () => (ts ? (cform.elements['cf-turnstile-response'] || {}).value || '' : 'none');
  const tsReset = () => { if (tsWidget !== null && window.turnstile) window.turnstile.reset(tsWidget); };
  if (ts) {
    window.hgTurnstileReady = () => {
      tsWidget = window.turnstile.render(ts, {
        sitekey: ts.dataset.sitekey,
        theme: 'light',
        'error-callback': () => { tsFail('The "not a robot" check ran into a problem. Please reload the page and try again.'); return true; },
        'expired-callback': () => tsReset(),
      });
    };
    const s = document.createElement('script');
    s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=hgTurnstileReady';
    s.async = true;
    s.onerror = () => tsFail();
    document.head.append(s);
    setTimeout(() => { if (!window.turnstile) tsFail(); }, 15000);
  }

  cform.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = $('button[type=submit]', cform);
    if (!tsToken()) {
      if (!window.turnstile) return tsFail();
      err.textContent = 'Please wait a moment for the "not a robot" check to finish (or tick its box), then send again.';
      err.hidden = false;
      return;
    }
    btn.disabled = true;
    err.hidden = true;
    try {
      const res = await fetch(cform.action, { method: 'POST', body: new FormData(cform), headers: { Accept: 'application/json' } });
      const data = await res.json().catch(() => ({}));
      if (!res.ok || !data.ok) throw new Error(data.error || 'failed');
      cform.hidden = true;
      const sent = $('[data-cf-sent]');
      sent.hidden = false;
      sent.focus();
    } catch (x) {
      err.textContent = x.message && x.message !== 'failed' && !x.message.startsWith('Failed')
        ? x.message : 'Sorry, the message could not be sent. Please try again later.';
      err.hidden = false;
      tsReset(); // a Turnstile token works only once
    } finally {
      btn.disabled = false;
    }
  });
}
