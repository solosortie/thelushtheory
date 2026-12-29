(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const body = document.body, KEY = 'lt-selected';
  const HELLO = 'Hello, I would like to book an appointment at The Lush Theory.';
  const waUrl = text => 'https://wa.me/' + body.dataset.phone + '?text=' + encodeURIComponent(text);

  /* ---- selection, kept across pages ---- */
  let sel = new Set();
  const load = () => { try { const v = JSON.parse(localStorage.getItem(KEY)); sel = new Set(Array.isArray(v) ? v.filter(x => typeof x === 'string').slice(0, 40) : []); } catch (e) {} };
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify([...sel])); } catch (e) {} };
  const message = () => HELLO + (sel.size ? '\nServices: ' + [...sel].join(', ') : '');
  let onChange = () => {};
  function sync() {
    $$('.sv').forEach(b => b.setAttribute('aria-pressed', sel.has(b.dataset.v)));
    $$('a[data-wa]').forEach(a => a.href = waUrl(message()));
    const tray = $('.tray');
    tray.hidden = !sel.size;
    $('.count', tray).textContent = sel.size;
    onChange();
  }
  document.addEventListener('click', e => {
    const s = e.target.closest('.sv'), chip = e.target.closest('.chip'), t = e.target.closest('[data-track]');
    if (s) { sel.has(s.dataset.v) ? sel.delete(s.dataset.v) : sel.add(s.dataset.v); save(); sync(); }
    if (chip) { sel.delete(chip.dataset.v); save(); sync(); }
    if (e.target.closest('[data-clear]')) { sel.clear(); save(); sync(); }
    if (t && window.gtag) window.gtag('event', t.dataset.track);
  });
  addEventListener('storage', () => { load(); sync(); });
  addEventListener('pageshow', () => { load(); sync(); });

  /* ---- menu ---- */
  const menuBtn = $('.menu-btn'), nav = $('#nav');
  const setMenu = open => { nav.classList.toggle('open', open); menuBtn.setAttribute('aria-expanded', open); };
  menuBtn.addEventListener('click', () => setMenu(!nav.classList.contains('open')));
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('open')) { setMenu(false); menuBtn.focus(); } });
  document.addEventListener('click', e => { if (!e.target.closest('.bar')) setMenu(false); });

  /* ---- India time: open now, booking limits ---- */
  const ist = () => {
    const p = Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Kolkata', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(new Date()).map(x => [x.type, x.value]));
    return { date: `${p.year}-${p.month}-${p.day}`, time: `${p.hour}:${p.minute}` };
  };
  const status = () => {
    const t = ist().time, { opens, closes } = body.dataset;
    $$('[data-status]').forEach(el => el.textContent = t >= opens && t < closes ? 'Open now until 9 pm' : t < opens ? 'Closed now. Opens today at 10 am' : 'Closed now. Opens tomorrow at 10 am');
  };
  status(); setInterval(status, 60000);
  $$('[data-year]').forEach(e => e.textContent = ist().date.slice(0, 4));

  /* ---- business card ---- */
  const flip = $('.flip');
  if (flip) {
    const turn = $('.turn', flip), front = $('.front', flip), back = $('.back', flip);
    const set = over => { flip.classList.toggle('over', over); front.inert = over; back.inert = !over; turn.setAttribute('aria-pressed', over); };
    set(false);
    turn.addEventListener('click', () => set(!flip.classList.contains('over')));
    $('.faces', flip).addEventListener('click', e => { if (!e.target.closest('a') && !String(getSelection())) set(!flip.classList.contains('over')); });
  }

  /* ---- copy address ---- */
  $$('[data-copy]').forEach(b => b.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(b.dataset.copy); b.textContent = 'Address copied'; }
    catch (e) { prompt('Copy the address', b.dataset.copy); }
  }));

  /* ---- cards rise in once, only those below the first screen ---- */
  if ('IntersectionObserver' in window && matchMedia('(prefers-reduced-motion: no-preference)').matches) {
    const io = new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { x.target.classList.add('seen'); io.unobserve(x.target); } }), { rootMargin: '0px 0px -30px' });
    $$('.tile,.how li').forEach(el => { if (el.getBoundingClientRect().top > innerHeight) { el.classList.add('rise'); io.observe(el); } });
  }

  /* ---- tabs and search ---- */
  const tabs = $$('[role=tab]');
  if (tabs.length) {
    const input = $('.search input'), box = $('.panels').parentElement, panels = $$('.panel');
    const show = tab => tabs.forEach(t => { const on = t === tab; t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1; $('#' + t.getAttribute('aria-controls')).classList.toggle('on', on); });
    const norm = s => s.toLowerCase().replace(/&/g, ' and ').replace(/[^a-z0-9+]+/g, ' ').trim();
    const stem = w => w.length > 3 && w.endsWith('s') ? w.slice(0, -1) : w;
    const SKIP = new Set(['for', 'the', 'and', 'of', 'in', 'service', 'treatment', 'price', 'cost', 'rate', 'charge']);
    const SAME = { gent: 'men', male: 'men', boy: 'men', ladie: 'women', lady: 'women', female: 'women', girl: 'women', color: 'colour', marriage: 'bridal', wedding: 'bridal', bride: 'bridal', shave: 'shav', groom: 'groom' };
    const distance = (a, b) => { const d = [...Array(b.length + 1).keys()]; for (let i = 1; i <= a.length; i++) { let p = d[0]; d[0] = i; for (let j = 1; j <= b.length; j++) { const t = d[j]; d[j] = Math.min(d[j] + 1, d[j - 1] + 1, p + (a[i - 1] === b[j - 1] ? 0 : 1)); p = t; } } return d[b.length]; };
    const rows = $$('.panel li').map(li => {
      const text = norm([$('.sv', li).dataset.v, li.closest('.group').dataset.group, li.closest('.panel').dataset.name].join(' '));
      return { li, words: text.split(' '), joined: text.replace(/ /g, '') };
    });
    const hit = (row, t) => row.words.some(w => w.startsWith(t) || (t.length >= 4 && w.length >= 4 && Math.abs(w.length - t.length) <= 2 && distance(t, w) <= (t.length >= 8 ? 2 : 1)));
    const filter = () => {
      const raw = norm(input.value).split(' ').filter(Boolean).map(stem);
      const toks = raw.filter(t => t.length > 1 && !SKIP.has(t)).map(t => SAME[t] || t);
      const on = toks.length > 0, joined = toks.join('');
      $('[data-price]').hidden = !raw.some(t => ['price', 'cost', 'rate', 'charge'].includes(t));
      box.classList.toggle('searching', on);
      let found = 0;
      const seen = new Set();
      rows.forEach(r => {
        let m = !on || (joined.length >= 4 && r.joined.includes(joined)) || toks.every(t => hit(r, t));
        const v = $('.sv', r.li).dataset.v;
        if (on && m) { if (seen.has(v)) m = false; else seen.add(v); }
        r.li.hidden = !m; found += m;
      });
      $$('.group').forEach(g => g.hidden = on && !$$('li', g).some(li => !li.hidden));
      $('[data-none]').hidden = !on || found > 0;
    };
    tabs.forEach((t, i) => {
      t.addEventListener('click', () => { show(t); history.replaceState(null, '', '#' + t.id.slice(2)); });
      t.addEventListener('keydown', e => { const n = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (n) { const x = tabs[(i + n + tabs.length) % tabs.length]; x.click(); x.focus(); } });
    });
    show(tabs.find(t => t.id === 't-' + location.hash.slice(1)) || tabs[0]);
    input.addEventListener('input', filter);
    input.addEventListener('keydown', e => { if (e.key === 'Escape') { input.value = ''; filter(); } });
    filter();
  }

  /* ---- booking ---- */
  const form = $('#bf');
  if (form) {
    const send = $('.send'), msg = $('.msg'), error = $('.error'), chips = $('.chips'), empty = $('.empty');
    const { d, t, n, m } = form.elements;
    const problem = () => {
      const now = ist();
      if (d.validity.badInput) return 'That date is incomplete. Pick it again, or leave it empty.';
      if (d.value && d.value < now.date) return 'That day has passed. Pick today or a later date.';
      if (d.value === now.date && now.time >= '20:30') return 'It is too late to book for today. Pick another day, or call the salon.';
      if (d.value === now.date && t.value && t.value <= now.time) return 'That time has passed today. Pick a later time.';
      return '';
    };
    const update = () => {
      const now = ist();
      d.min = now.date;
      [...t.options].forEach(o => o.disabled = !!o.value && d.value === now.date && o.value <= now.time);
      let text = message();
      if (n.value.trim()) text += '\nName: ' + n.value.trim();
      if (d.value) text += '\nDay: ' + new Date(d.value + 'T12:00:00').toLocaleDateString('en-IN', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' });
      if (t.value) text += '\nTime: ' + t.selectedOptions[0].textContent;
      if (m.value.trim()) text += '\nNotes: ' + m.value.trim();
      msg.textContent = text;
      send.href = waUrl(text);
      error.textContent = problem(); error.hidden = !error.textContent;
    };
    onChange = () => {
      chips.replaceChildren(...[...sel].map(v => {
        const b = document.createElement('button');
        b.type = 'button'; b.className = 'chip'; b.dataset.v = v; b.setAttribute('aria-label', 'Remove ' + v);
        b.append(v + ' ×'); return b;
      }));
      empty.hidden = !!sel.size;
      update();
    };
    form.addEventListener('input', update);
    form.addEventListener('submit', e => e.preventDefault());
    send.addEventListener('click', e => { update(); if (problem()) { e.preventDefault(); d.focus(); error.scrollIntoView({ block: 'center' }); } });
  }

  load(); sync();
})();
