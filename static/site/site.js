(() => {
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
  const root = document.documentElement;

  function csrfToken() {
    const input = $('[name=csrfmiddlewaretoken]');
    if (input) return input.value;
    const m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
    return m ? decodeURIComponent(m[1]) : '';
  }
  window.siteCsrf = csrfToken;

  async function postJSON(url, body) {
    const res = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken() },
      body: JSON.stringify(body),
    });
    let data = null;
    try { data = await res.json(); } catch { /* non-JSON error page */ }
    return { ok: res.ok, data };
  }
  window.sitePostJSON = postJSON;

  // Theme: same storage key as before ("darkMode" = enabled/disabled).
  const themeBtn = $('#theme-switcher');
  if (themeBtn) {
    themeBtn.setAttribute('aria-pressed', String(root.classList.contains('dark-mode')));
    themeBtn.addEventListener('click', () => {
      const dark = root.classList.toggle('dark-mode');
      themeBtn.setAttribute('aria-pressed', String(dark));
      try { localStorage.setItem('darkMode', dark ? 'enabled' : 'disabled'); } catch { /* storage unavailable */ }
    });
  }

  // Header: border on scroll, mobile menu.
  const header = $('#site-header');
  const menuBtn = $('#menu-toggle');
  const onScroll = () => header && header.classList.toggle('scrolled', window.scrollY > 8);
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
  if (menuBtn && header) {
    const setOpen = (open) => {
      header.classList.toggle('open', open);
      menuBtn.setAttribute('aria-expanded', String(open));
      menuBtn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    };
    menuBtn.addEventListener('click', () => setOpen(!header.classList.contains('open')));
    $$('#nav-links a').forEach((a) => a.addEventListener('click', () => setOpen(false)));
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') setOpen(false); });
    document.addEventListener('click', (e) => { if (!header.contains(e.target)) setOpen(false); });
  }

  // Highlight the nav link for the section in view (home page only).
  const sectionLinks = $$('#nav-links a[href*="#"]');
  if ('IntersectionObserver' in window && sectionLinks.length && $('#home')) {
    const byId = new Map(sectionLinks.map((a) => [a.hash.slice(1), a]));
    const spy = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        const link = byId.get(entry.target.id);
        if (link && entry.isIntersecting) {
          sectionLinks.forEach((l) => l.classList.remove('active'));
          link.classList.add('active');
        }
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    byId.forEach((_, id) => { const el = document.getElementById(id); if (el) spy.observe(el); });
  }

  // Reveal on scroll.
  const reveals = $$('.reveal');
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    reveals.forEach((el) => io.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add('in'));
  }

  // Generic dialogs: [data-open="id"] opens, [data-close] closes, backdrop click closes.
  $$('[data-open]').forEach((btn) => btn.addEventListener('click', () => {
    const d = document.getElementById(btn.dataset.open);
    if (d && d.showModal) { d.showModal(); const f = $('input, select', d); if (f) f.focus(); }
  }));
  $$('dialog').forEach((d) => {
    d.addEventListener('click', (e) => { if (e.target === d) d.close(); });
    $$('[data-close]', d).forEach((b) => b.addEventListener('click', () => d.close()));
  });

  // Work index filter.
  const chips = $$('.filters .chip');
  if (chips.length) {
    chips.forEach((chip) => chip.addEventListener('click', () => {
      chips.forEach((c) => c.setAttribute('aria-pressed', String(c === chip)));
      const f = chip.dataset.filter;
      $$('#project-index .index-row').forEach((row) => { row.hidden = f !== 'all' && row.dataset.category !== f; });
    }));
  }

  // AI chat (POST /api/chat/ {message, history} -> {success, response}).
  const chatBtn = $('#chat-icon-btn');
  const chatPanel = $('#chat-panel');
  if (chatBtn && chatPanel) {
    const log = $('#chat-messages');
    const form = $('#chat-form');
    const input = $('#chat-input');
    const send = $('#chat-send-btn');
    const suggest = $('#chat-suggest');
    const history = [];
    const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; };
    const CONTACT = { email: 'i-mail', mail: 'i-mail', phone: 'i-phone', mobile: 'i-phone', linkedin: 'i-linkedin', github: 'i-github', location: 'i-pin', address: 'i-pin' };
    const icon = (id) => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); s.setAttribute('class', id === 'i-github' ? 'icon fill' : 'icon'); const u = document.createElementNS('http://www.w3.org/2000/svg', 'use'); u.setAttribute('href', `#${id}`); s.appendChild(u); return s; };
    const hrefFor = (label, value) => {
      const k = label.toLowerCase();
      if (/^https?:\/\//.test(value)) return value;
      if (k === 'email' || k === 'mail' || /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) return `mailto:${value}`;
      if (k === 'phone' || k === 'mobile') return `tel:${value.replace(/[^\d+]/g, '')}`;
      if (k === 'location' || k === 'address') return `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(value)}`;
      return null;
    };
    const prettyUrl = (u) => u.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '');
    // Inline: **bold**, URLs and emails become links. DOM only, never innerHTML.
    const inline = (parent, text) => {
      const re = /(\*\*[^*]+\*\*|https?:\/\/[^\s)]+|[\w.+-]+@[\w-]+\.[\w.]+)/g;
      let last = 0, m;
      while ((m = re.exec(text))) {
        if (m.index > last) parent.appendChild(document.createTextNode(text.slice(last, m.index)));
        const t = m[0];
        if (t.startsWith('**')) parent.appendChild(el('strong', null, t.slice(2, -2)));
        else {
          const url = t.replace(/[.,]+$/, '');
          const a = el('a', null, t.includes('@') && !t.startsWith('http') ? url : prettyUrl(url));
          a.href = t.startsWith('http') ? url : `mailto:${url}`;
          if (t.startsWith('http')) { a.target = '_blank'; a.rel = 'noopener'; }
          parent.appendChild(a);
          if (url.length < t.length) parent.appendChild(document.createTextNode(t.slice(url.length)));
        }
        last = m.index + t.length;
      }
      if (last < text.length) parent.appendChild(document.createTextNode(text.slice(last)));
    };
    const ITEM = /^\s*(?:[-*•]|\d+[.)])\s+(.*)$/;
    const PAIR = /^\*{0,2}([^:*]{2,48}?)\*{0,2}\s*:\s+(.+)$/;
    const renderReply = (box, text) => {
      const lines = text.replace(/\r/g, '').split('\n');
      let i = 0;
      while (i < lines.length) {
        if (!lines[i].trim()) { i++; continue; }
        if (!ITEM.test(lines[i])) { const p = el('p'); inline(p, lines[i].trim()); box.appendChild(p); i++; continue; }
        const items = [];
        while (i < lines.length && ITEM.test(lines[i])) { items.push(lines[i].match(ITEM)[1].trim()); i++; }
        const pairs = items.map((t) => t.match(PAIR));
        if (pairs.every((p) => p && CONTACT[p[1].trim().toLowerCase()])) {
          const grid = el('div', 'reply-contacts');
          pairs.forEach(([, label, value]) => {
            const href = hrefFor(label.trim(), value.trim());
            const card = el(href ? 'a' : 'div', 'reply-contact');
            if (href) { card.href = href; if (href.startsWith('http')) { card.target = '_blank'; card.rel = 'noopener'; } }
            card.appendChild(icon(CONTACT[label.trim().toLowerCase()]));
            const body = el('span');
            body.append(el('small', null, label.trim()), el('span', null, /^https?:/.test(value.trim()) ? prettyUrl(value.trim()) : value.trim()));
            card.appendChild(body);
            grid.appendChild(card);
          });
          box.appendChild(grid);
        } else if (pairs.filter(Boolean).length >= Math.ceil(items.length / 2)) {
          const list = el('ol', 'reply-items');
          items.forEach((t, n) => {
            const li = el('li');
            const p = t.match(PAIR);
            li.appendChild(el('span', 'reply-num', String(n + 1).padStart(2, '0')));
            const body = el('div');
            if (p) { body.appendChild(el('strong', null, p[1].trim())); const d = el('p'); inline(d, p[2]); body.appendChild(d); } else inline(body, t);
            li.appendChild(body);
            list.appendChild(li);
          });
          box.appendChild(list);
        } else {
          const ul = el('ul', 'reply-list');
          items.forEach((t) => { const li = el('li'); inline(li, t); ul.appendChild(li); });
          box.appendChild(ul);
        }
      }
    };
    const scroll = () => { log.scrollTop = log.scrollHeight; };
    const bubble = (who) => { const b = el('div', `bubble ${who}`); log.appendChild(b); scroll(); return b; };
    const setOpen = (open) => {
      chatPanel.hidden = !open;
      chatBtn.setAttribute('aria-expanded', String(open));
      if (open) input.focus();
    };
    const ask = async (message) => {
      if (!message || send.disabled) return;
      if (suggest) suggest.remove();
      bubble('me').appendChild(el('p', null, message));
      input.value = '';
      send.disabled = true;
      const typing = bubble('bot typing');
      typing.setAttribute('aria-label', 'Typing');
      typing.append(el('span'), el('span'), el('span'));
      const started = performance.now();
      let reply;
      try {
        const { data } = await postJSON('/api/chat/', { message, history: history.slice(-6) });
        reply = (data && (data.response || data.error)) || 'Sorry, I could not answer that right now.';
      } catch {
        reply = 'Network error. Please try again.';
      }
      typing.remove();
      const b = bubble('bot');
      renderReply(b, reply);
      b.appendChild(el('span', 'reply-meta', `${((performance.now() - started) / 1000).toFixed(1)}s`));
      history.push({ role: 'user', text: message }, { role: 'bot', text: reply });
      scroll();
      send.disabled = false;
      input.focus();
    };
    chatBtn.addEventListener('click', () => setOpen(chatPanel.hidden));
    $('#chat-close-btn').addEventListener('click', () => setOpen(false));
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !chatPanel.hidden) setOpen(false); });
    if (suggest) suggest.addEventListener('click', (e) => { const q = e.target.closest('button')?.dataset.q; if (q) ask(q); });
    form.addEventListener('submit', (e) => { e.preventDefault(); ask(input.value.trim()); });
  }

  // Post page: like, comments, lightbox.
  const likeBtn = $('#like-btn');
  if (likeBtn) {
    const id = likeBtn.dataset.postId;
    const count = $('.like-count', likeBtn);
    const label = $('.like-label', likeBtn);
    const render = (liked, n) => {
      likeBtn.setAttribute('aria-pressed', String(liked));
      label.textContent = liked ? 'Liked' : 'Like';
      if (typeof n === 'number') count.textContent = n;
    };
    fetch(`/api/posts/${id}/check-like/`).then((r) => r.json()).then((d) => { if (d.success) render(d.has_liked, d.likes_count); }).catch(() => {});
    const toggle = async (name) => {
      likeBtn.disabled = true;
      const { data } = await postJSON(`/api/posts/${id}/like/`, { name });
      likeBtn.disabled = false;
      if (data && data.success) render(data.liked, data.likes_count);
    };
    const dialog = $('#like-dialog');
    const nameInput = $('#like-name');
    try { nameInput.value = localStorage.getItem('postAuthorName') || ''; } catch { /* ignore */ }
    likeBtn.addEventListener('click', () => {
      if (likeBtn.getAttribute('aria-pressed') === 'true') toggle(nameInput.value.trim() || 'Visitor');
      else dialog.showModal();
    });
    dialog.addEventListener('close', () => {
      const name = nameInput.value.trim();
      if (dialog.returnValue === 'ok' && name) {
        try { localStorage.setItem('postAuthorName', name); } catch { /* ignore */ }
        toggle(name);
      }
    });
  }

  const commentForm = $('#comment-form');
  if (commentForm) {
    const id = commentForm.dataset.postId;
    const list = document.getElementById(`comments-list-${id}`);
    const status = $('#comment-status');
    const nameField = $('#c-name', commentForm);
    try { nameField.value = localStorage.getItem('postAuthorName') || ''; } catch { /* ignore */ }
    commentForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const name = nameField.value.trim();
      const comment = $('#c-text', commentForm).value.trim();
      const email = $('#c-email', commentForm).value.trim();
      if (!name || !comment) return;
      const submit = $('button[type=submit]', commentForm);
      submit.disabled = true;
      status.textContent = 'Posting…';
      const { data } = await postJSON(`/api/posts/${id}/comment/`, email ? { name, comment, email } : { name, comment });
      submit.disabled = false;
      if (!data || !data.success) { status.textContent = (data && data.error) || 'Could not post your comment. Please try again.'; return; }
      try { localStorage.setItem('postAuthorName', name); } catch { /* ignore */ }
      const empty = $('#no-comments'); if (empty) empty.remove();
      const item = document.createElement('div');
      item.className = 'comment';
      const head = document.createElement('div'); head.className = 'comment-head';
      const who = document.createElement('strong'); who.textContent = data.comment.name;
      const when = document.createElement('span'); when.className = 'mono muted'; when.textContent = 'just now';
      const body = document.createElement('p'); body.textContent = data.comment.comment;
      head.append(who, when); item.append(head, body); list.appendChild(item);
      $$('.comment-count').forEach((el) => { el.textContent = Number(el.textContent || 0) + 1; });
      $('#c-text', commentForm).value = '';
      status.textContent = 'Thanks, your comment is live.';
    });
  }

  const lightbox = $('#lightbox');
  if (lightbox) {
    $$('[data-lightbox]').forEach((btn) => btn.addEventListener('click', () => {
      $('img', lightbox).src = btn.dataset.lightbox;
      lightbox.showModal();
    }));
  }
})();
