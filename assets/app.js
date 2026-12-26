{
  // On phones, slide the menu to the open page
  const cur = document.querySelector('header nav a[aria-current]');
  if (cur) cur.parentNode.scrollLeft = cur.offsetLeft - 60;
  // Show times in the visitor's own time zone
  const rtf = new Intl.RelativeTimeFormat('en', {numeric: 'auto'});
  for (const t of document.querySelectorAll('time')) {
    const d = new Date(t.dateTime), mins = Math.round((d - Date.now()) / 6e4);
    if (isNaN(d)) continue;
    t.title = d.toLocaleString();
    t.textContent = mins > -60 ? rtf.format(Math.min(mins, 0), 'minute') : mins > -1440 ? rtf.format(Math.round(mins / 60), 'hour')
      : d.toLocaleDateString('en-GB', {day: 'numeric', month: 'short', year: 'numeric'});
  }
  // Topic buttons
  for (const box of document.querySelectorAll('.tools')) {
    const main = box.closest('main');
    for (const b of box.querySelectorAll('button')) b.addEventListener('click', () => {
      for (const x of box.querySelectorAll('button')) x.setAttribute('aria-pressed', x === b);
      for (const a of main.querySelectorAll('.story')) a.hidden = !!b.dataset.t && a.dataset.topic !== b.dataset.t;
      for (const d of main.querySelectorAll('.day')) d.hidden = !d.querySelector('.story:not([hidden])');
    });
  }
}
{
  // Search: this website first, then the web
  const form = document.querySelector('.search'), q = form.querySelector('input'), box = document.getElementById('results');
  const SMALL = new Set('a an the of to in on for and or is are was what who how why when where does do about tell me news latest'.split(' '));
  const plain = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const split = s => plain(s).match(/[\p{L}\p{N}]+/gu) || [];
  const stem = w => w.length < 4 ? w : w.replace(/(ie[sd]|y)$/, '').replace(/(ss|x|ch|sh|us)es$/, '$1').replace(/([^su])s$/, '$1');
  const web = {
    'Google': 'https://www.google.com/search?q=', 'Google News': 'https://news.google.com/search?q=',
    'Wikipedia': 'https://en.wikipedia.org/w/index.php?search=', 'Bing': 'https://www.bing.com/search?q='
  };
  let data, wait;
  const load = () => wait ||= (window.SEARCH ? Promise.resolve(window.SEARCH) : fetch('search.json').then(r => { if (!r.ok) throw r; return r.json(); }))
    .then(d => data = d.map(e => ({...e, title: split(e.t + (e.k === 'Easy word' ? ' ' + e.g : '')), all: split([e.t, e.x, e.g, e.m].join(' '))})))
    .catch(() => { wait = null; data = null; });
  const el = (tag, text, cls) => { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; };
  const find = text => {
    const every = split(text), some = every.filter(w => !SMALL.has(w)), need = (some.length ? some : every).map(stem);
    if (!need.length) return [];
    const has = (list, w) => list.some(x => w.length < 4 ? stem(x) === w || x === w + 's' : x.startsWith(w) || stem(x) === w);
    return data.map((e, i) => [e, i, need.every(w => has(e.all, w)) ? 1 + need.filter(w => has(e.title, w)).length + (e.k === 'Easy word' ? .5 : 0) : 0])
      .filter(x => x[2]).sort((a, b) => b[2] - a[2] || a[1] - b[1]).map(x => x[0]);
  };
  const close = () => { box.hidden = true; document.body.classList.remove('searching'); };
  const show = (text, went) => {
    const found = data ? find(text) : [];
    box.replaceChildren();
    const top = el('div', '', 'rtop'), x = el('button', 'Close search'); x.type = 'button';
    x.addEventListener('click', () => { q.value = ''; close(); q.focus(); });
    top.append(el('h2', found.length ? `${found.length} ${found.length === 1 ? 'result' : 'results'} for “${text}” on this website` : `Nothing on this website for “${text}”`), x);
    box.append(top);
    if (found.length) {
      const grid = el('div', '', 'grid');
      for (const e of found.slice(0, 30)) {
        const a = el('article', '', 'story'), h = el('h3');
        if (/^https?:/.test(e.u)) { const l = el('a', e.t); l.href = e.u; l.target = '_blank'; l.rel = 'noopener'; h.append(l); } else h.textContent = e.t;
        a.append(el('span', e.k, 'topic'), h); if (e.x) a.append(el('p', e.x)); if (e.m) a.append(el('div', e.m, 'meta'));
        grid.append(a);
      }
      box.append(grid);
      if (found.length > 30) box.append(el('p', 'These are the best 30. Add another word to see fewer.', 'hint'));
    } else box.append(el('p', went ? 'We opened a web search in a new tab. If you do not see it, choose a button below.' : 'Press Search to look across the web, or choose a button below.', 'none'));
    box.append(el('h3', found.length ? 'Want more? Search the web' : 'Search the web', 'month'));
    const b = el('div', '', 'btns');
    for (const [n, u] of Object.entries(web)) { const l = el('a'); l.href = u + encodeURIComponent(text); l.target = '_blank'; l.rel = 'noopener'; l.append(el('b', n), el('span', `Find “${text}”`)); b.append(l); }
    box.append(b); box.hidden = false; document.body.classList.add('searching');
    return found.length;
  };
  q.addEventListener('focus', load);
  q.addEventListener('input', async () => { const t = q.value.trim(); if (!t) return close(); await load(); if (q.value.trim() === t) show(t); });
  form.addEventListener('submit', async e => {
    e.preventDefault(); const t = q.value.trim(); if (!t) return q.focus();
    await load();
    if (!show(t)) { window.open(web.Google + encodeURIComponent(t), '_blank', 'noopener'); show(t, true); }
    scrollTo(0, 0);
  });
  for (const a of document.querySelectorAll('header a')) a.addEventListener('click', () => { q.value = ''; close(); });
}
{
  // Quick look: a small window with the picture, the preview and easy words
  const box = document.getElementById('look');
  const el = (tag, text, cls) => { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; };
  let list = [], at = 0;
  const btn = (text, cls, run) => { const b = el('button', text, cls); b.type = 'button'; b.addEventListener('click', run); return b; };
  const draw = () => {
    const a = list[at], link = a.querySelector('h3 a'), note = a.querySelector('.note'), words = a.querySelector('details dl');
    const title = el('h2', link.textContent); title.id = 'look-title';
    const body = el('div', '', 'look-body'), go = el('a', 'Read the full story at ' + a.dataset.source, 'go');
    go.href = link.href; go.target = '_blank'; go.rel = 'noopener';
    body.append(el('span', a.dataset.topic, 'topic'), title, a.querySelector('.meta').cloneNode(true),
      el('p', note ? note.textContent : 'This source does not give a short preview. Open the full story to read more.', 'look-note'));
    if (words) { const w = el('div', '', 'look-words'); w.append(el('h3', 'Easy words'), words.cloneNode(true)); body.append(w); }
    body.append(go);
    const foot = el('div', '', 'look-foot'), back = btn('Previous', '', () => move(-1)), next = btn('Next story', '', () => move(1));
    back.disabled = at === 0; next.disabled = at === list.length - 1;
    foot.append(back, el('span', `${at + 1} of ${list.length}`), next); body.append(foot);
    const x = btn('Close', 'look-x', () => box.close());
    box.replaceChildren(a.querySelector('.pic').cloneNode(true), x, body); box.scrollTop = 0;
  };
  const move = n => { if (list[at + n]) { at += n; draw(); box.querySelector('.look-x').focus(); } };
  const open = a => { list = [...a.closest('main').querySelectorAll('.story:not([hidden])')]; at = list.indexOf(a); draw(); box.showModal(); };
  for (const a of document.querySelectorAll('main .story')) {
    const b = btn('Quick look', 'peek', () => open(a));
    b.setAttribute('aria-label', 'Quick look: ' + a.querySelector('h3').textContent);
    a.querySelector('.txt').append(b); a.querySelector('.pic').addEventListener('click', () => open(a));
  }
  document.documentElement.classList.add('js');
  box.addEventListener('click', e => { if (e.target === box) box.close(); });
  box.addEventListener('keydown', e => { if (e.key === 'ArrowRight') move(1); if (e.key === 'ArrowLeft') move(-1); });
}
{
  // Visitor counter: only works when a GoatCounter code is set in config.json
  const out = document.getElementById('visits');
  if (out) addEventListener('load', () => {
    const base = document.querySelector('script[data-goatcounter]').dataset.goatcounter.replace(/count$/, '');
    fetch(base + 'counter/TOTAL.json').then(r => r.ok ? r.json() : null).then(d => {
      if (d && d.count) { out.textContent = 'Visits so far: ' + d.count; out.hidden = false; }
    }).catch(() => {});
    document.addEventListener('click', e => {
      const a = e.target.closest('a[target=_blank]');
      if (a && window.goatcounter && window.goatcounter.count) window.goatcounter.count({path: 'tap-' + a.hostname, title: 'Tap on a link to ' + a.hostname, event: true});
    });
  });
}
