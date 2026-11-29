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

  // AI chat (POST /api/chat/ {message} -> {success, response}).
  const chatBtn = $('#chat-icon-btn');
  const chatPanel = $('#chat-panel');
  if (chatBtn && chatPanel) {
    const log = $('#chat-messages');
    const form = $('#chat-form');
    const input = $('#chat-input');
    const send = $('#chat-send-btn');
    const setOpen = (open) => {
      chatPanel.hidden = !open;
      chatBtn.setAttribute('aria-expanded', String(open));
      if (open) input.focus();
    };
    const bubble = (text, who) => {
      const p = document.createElement('p');
      p.className = `bubble ${who}`;
      p.textContent = text;
      log.appendChild(p);
      log.scrollTop = log.scrollHeight;
      return p;
    };
    chatBtn.addEventListener('click', () => setOpen(chatPanel.hidden));
    $('#chat-close-btn').addEventListener('click', () => setOpen(false));
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !chatPanel.hidden) setOpen(false); });
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const message = input.value.trim();
      if (!message) return;
      bubble(message, 'me');
      input.value = '';
      send.disabled = true;
      const typing = bubble('Thinking…', 'bot typing');
      try {
        const { data } = await postJSON('/api/chat/', { message });
        typing.remove();
        bubble((data && (data.response || data.error)) || 'Sorry, I could not answer that right now.', 'bot');
      } catch {
        typing.remove();
        bubble('Network error. Please try again.', 'bot');
      } finally {
        send.disabled = false;
        input.focus();
      }
    });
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
