/* Trials: copy buttons, the register, and the scoring page.

   Scoring saves each change as it's made. A change waits in localStorage
   until the server says it's saved, so losing signal at the pitch, or closing
   the page, loses nothing. Only the latest value of each thing is kept, and
   each entry remembers whose it is, so two assessors sharing a phone never
   send each other's scores. */
(function () {
  'use strict';
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));
  const meta = document.querySelector('meta[name="csrf-token"]');

  $$('[data-copy]').forEach(function (button) {
    button.addEventListener('click', async function () {
      const input = document.getElementById(button.dataset.copy);
      input.select();
      try { await navigator.clipboard.writeText(input.value); button.textContent = 'Copied'; } catch (e) { return; }
      setTimeout(function () { button.textContent = 'Copy'; }, 1500);
    });
  });

  const all = document.querySelector('[data-check-all]');
  if (all) all.addEventListener('change', function () {
    $$('input[name="trialist"]').forEach(function (box) { box.checked = all.checked; });
  });

  // ── Register: tick without reloading (a normal form if this fails) ──────
  $$('form[data-checkin]').forEach(function (form) {
    form.addEventListener('submit', async function (event) {
      event.preventDefault();
      const row = form.closest('.tr-reg'), field = form.elements.attended, here = field.value === '1';
      try {
        const reply = await fetch(form.action, { method: 'POST', body: new FormData(form),
          headers: { 'X-Requested-With': 'XMLHttpRequest' } });
        const data = await reply.json();
        if (reply.status === 403 && data.message) { alert(data.message); return; }  // the read-only demo
        if (!data.ok) throw new Error();
        row.classList.toggle('here', here);
        form.querySelector('button').setAttribute('aria-pressed', here);
        field.value = here ? '0' : '1';
        document.getElementById('here-count').textContent = data.here;
      } catch (e) { alert("That didn't save. Check your signal and try again."); }
    });
  });

  // ── Photos of paper sheets: shrunk here and sent one at a time, so a
  // pile of big phone photos gets through (a normal form without this) ────
  async function shrink(file) {
    if (!file.type.startsWith('image/')) return file;
    try {
      const image = await createImageBitmap(file, { imageOrientation: 'from-image' });
      const scale = Math.min(1, 2200 / Math.max(image.width, image.height));
      const canvas = document.createElement('canvas');
      canvas.width = Math.round(image.width * scale); canvas.height = Math.round(image.height * scale);
      canvas.getContext('2d').drawImage(image, 0, 0, canvas.width, canvas.height);
      const small = await new Promise(done => canvas.toBlob(done, 'image/jpeg', 0.85));
      return small && small.size < file.size ? new File([small], 'sheet.jpg', { type: 'image/jpeg' }) : file;
    } catch (e) { return file; }
  }
  $$('form[data-photos]').forEach(function (form) {
    form.addEventListener('submit', async function (event) {
      event.preventDefault();
      const input = form.elements.photos, button = form.querySelector('button'), say = form.querySelector('[data-photo-status]');
      const files = Array.from(input.files);
      button.disabled = true;
      let sent = 0;
      try {
        for (const file of files) {
          say.textContent = `Adding ${sent + 1} of ${files.length}…`;
          const data = new FormData(form);
          data.delete('photos');
          data.append('photos', await shrink(file), file.name);
          const reply = await fetch(form.action, { method: 'POST', body: data, headers: { 'X-Requested-With': 'XMLHttpRequest' } });
          const answer = await reply.json().catch(() => null);
          if (!reply.ok || !answer || !answer.ok) throw new Error((answer && answer.message) || "That didn't upload. Refresh the page and try again.");
          sent += 1;
        }
        location.reload();
      } catch (e) {
        // Leave only what hasn't gone, so trying again doesn't add any twice
        const left = new DataTransfer();
        files.slice(sent).forEach(f => left.items.add(f));
        input.files = left.files;
        say.textContent = (sent ? `${sent} added. ` : '') + (e instanceof TypeError ? 'No signal. Try again when you have some.' : e.message);
        button.disabled = false;
      }
    });
  });

  // ── Scoring ─────────────────────────────────────────────────────────────
  const sheet = document.getElementById('tr-sheet');
  if (!sheet) return;
  const KEY = 'uc_trial_saves', url = sheet.dataset.url, owner = sheet.dataset.author;
  const status = document.getElementById('tr-save');
  let memory = null;  // used when localStorage is off (private browsing)

  function load() {
    if (memory) return memory;
    try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; }
  }
  function store(all) {
    try { localStorage.setItem(KEY, JSON.stringify(all)); memory = null; } catch (e) { memory = all; }
  }
  const mine = () => Object.entries(load()).filter(([, v]) => v.url === url && v.owner === owner);

  function say(text, kind) { status.textContent = text; status.className = 'tr-save ms-auto ' + (kind || ''); }

  function change(data) {
    const all = load();
    all[[url, owner, data.trialist, data.field, data.id || ''].join('|')] = { url, owner, data, at: Date.now() + Math.random() };
    store(all);
    flush();
  }

  async function send(data) {
    return fetch(url, { method: 'POST', credentials: 'same-origin', body: JSON.stringify(data),
      headers: { 'Content-Type': 'application/json', 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': meta.content } });
  }
  async function freshToken() {
    const reply = await fetch(sheet.dataset.csrfUrl, { credentials: 'same-origin' });
    meta.content = (await reply.json()).token;
  }

  let busy = false, retry = null;
  async function flush() {
    if (busy) return;
    busy = true;
    clearTimeout(retry);
    let problem = null, renewed = false;
    try {
      for (let next = mine()[0]; next; next = mine()[0]) {
        const [key, item] = next;
        say('Saving…');
        let reply = await send(item.data);
        if (reply.status === 400 && !renewed) { renewed = true; await freshToken(); reply = await send(item.data); }
        const answer = await reply.json().catch(() => null);
        if (reply.status === 422) problem = (answer && answer.message) || "That couldn't be saved.";  // never will be: let it go
        else if (!reply.ok || !answer || !answer.ok) {
          const gone = reply.status === 404 || reply.redirected;
          say(gone ? "Not saved: your access has ended or you've been logged out" : 'Not saved yet, trying again', 'failed');
          if (!gone) retry = setTimeout(flush, 10000);
          return;
        }
        const all = load();
        if (all[key] && all[key].at === item.at) { delete all[key]; store(all); }  // unless changed meanwhile
      }
      if (problem) say(problem, 'failed'); else say('Saved', 'saved');
    } catch (e) {  // no signal
      say(mine().length + ' waiting for signal', 'waiting');
      retry = setTimeout(flush, 10000);
    } finally { busy = false; }
  }
  window.addEventListener('online', flush);

  function counts(card) {
    card.querySelector('.tr-done b').textContent = $$('.tr-dots', card).filter(d => d.dataset.field === 'score' && d.querySelector('[aria-pressed=true]')).length;
  }
  const press = (button, on) => button.setAttribute('aria-pressed', on ? 'true' : 'false');
  const timers = new Map();
  function typed(input, data) {  // save shortly after typing stops, or on leaving the box
    const save = function () {
      if (!timers.has(input)) return;
      clearTimeout(timers.get(input)); timers.delete(input);
      change(Object.assign(data, { value: input.value }));
    };
    const wait = function () { clearTimeout(timers.get(input)); timers.set(input, setTimeout(save, 900)); };
    input.addEventListener('input', wait);
    input.addEventListener('blur', save);
    window.addEventListener('pagehide', save);
  }

  $$('[data-trialist]', sheet).forEach(function (card) {
    const trialist = Number(card.dataset.trialist);
    $$('.tr-dots', card).forEach(function (dots) {
      const field = dots.dataset.field, id = Number(dots.dataset.id) || null;
      dots.addEventListener('click', function (event) {
        const button = event.target.closest('button');
        if (!button) return;
        const on = button.getAttribute('aria-pressed') !== 'true';  // tap again to clear
        $$('button', dots).forEach(b => press(b, on && b === button));
        counts(card);
        change({ trialist, field, id, value: on ? (field === 'score' ? Number(button.value) : button.value) : null });
      });
    });
    const star = card.querySelector('.tr-standout');
    if (star) star.addEventListener('click', function () {
      press(star, star.getAttribute('aria-pressed') !== 'true');
      change({ trialist, field: 'standout', value: star.getAttribute('aria-pressed') === 'true' });
    });
    $$('textarea, input', card).forEach(function (input) {
      typed(input, { trialist, field: input.dataset.field, id: Number(input.dataset.id) || null });
    });
  });

  // Changes still waiting from before: show them, then send them
  mine().forEach(function ([, { data }]) {
    const at = `[data-trialist="${data.trialist}"] [data-field="${data.field}"]` + (data.id ? `[data-id="${data.id}"]` : '');
    const el = sheet.querySelector(at);
    if (!el) return;
    if (data.field === 'score' || data.field === 'verdict') $$('button', el).forEach(b => press(b, b.value === String(data.value)));
    else if (data.field === 'standout') press(el, data.value);
    else el.value = data.value;
  });
  $$('.tr-person', sheet).forEach(counts);
  if (mine().length) flush();

  // Find by shirt number or name, by group, and switch between scoring and tests
  const search = document.getElementById('tr-search'), group = document.getElementById('tr-group');
  function filter() {
    const q = search.value.trim().toLowerCase(), g = group ? group.value : '';
    $$('[data-find]', sheet).forEach(function (row) {
      const hit = /^\d+$/.test(q) ? row.dataset.find.split(' ')[0] === q : row.dataset.find.includes(q);
      row.hidden = !(hit || !q) || (g !== '' && !g.split(' ').some(n => row.dataset.groups.split(' ').includes(n)));
    });
  }
  search.addEventListener('input', filter);
  if (group) group.addEventListener('change', filter);
  $$('.tr-tab').forEach(function (tab) {
    tab.addEventListener('click', function () {
      $$('.tr-tab').forEach(t => t.classList.toggle('active', t === tab));
      $$('[data-panel]').forEach(p => { p.hidden = p.dataset.panel !== tab.dataset.view; });
      if (group) group.value = tab.dataset.group || '';  // whoever they're watching for this one
      filter();
    });
  });
  const start = $$('.tr-tab').find(t => t.dataset.view === sheet.dataset.start);
  if (start) start.click();
})();
