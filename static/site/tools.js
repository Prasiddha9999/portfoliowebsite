(() => {
  const $ = (sel) => document.querySelector(sel);

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined && text !== null) n.textContent = text;
    return n;
  }
  function show(box, ...nodes) { box.replaceChildren(...nodes); box.hidden = false; }
  function kv(pairs) {
    const dl = el('dl', 'kv');
    pairs.filter(([, v]) => v !== undefined && v !== null && v !== '').forEach(([k, v]) => {
      const d = el('div'); d.append(el('dt', null, k), el('dd', null, String(v))); dl.append(d);
    });
    return dl;
  }
  const busy = (form, on) => { const b = form.querySelector('button[type=submit]'); if (b) b.disabled = on; };

  // Date converter: POST /api/convert-date/ {date, conversion_type}
  const dateForm = $('#date-form');
  if (dateForm) {
    const input = $('#dateInput'), label = $('#dateInputLabel'), help = $('#dateInputHelp'), out = $('#conversionResult');
    dateForm.querySelectorAll('input[name=conversionType]').forEach((r) => r.addEventListener('change', () => {
      const bs = r.value === 'bs_to_ad' && r.checked;
      label.textContent = bs ? 'Nepali date (BS)' : 'Gregorian date (AD)';
      help.textContent = bs ? 'For example 2082-08-13 (years 2000–2090)' : 'For example 2025-11-29';
      out.hidden = true;
    }));
    dateForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const conversion_type = dateForm.querySelector('input[name=conversionType]:checked').value;
      busy(dateForm, true);
      try {
        const { data } = await window.sitePostJSON('/api/convert-date/', { date: input.value.trim(), conversion_type });
        if (data && data.success) {
          show(out, el('p', 'mono muted', `${data.original_date} ${data.original_format}`), el('p', 'result-big', data.converted_date), el('p', 'muted', data.converted_format), ...(data.note ? [el('p', 'form-note', data.note)] : []));
        } else {
          show(out, el('p', 'alert-error', (data && data.error) || 'Could not convert that date.'));
        }
      } catch {
        show(out, el('p', 'alert-error', 'Network error. Please try again.'));
      } finally { busy(dateForm, false); }
    });
  }

  // Weather: GET /api/weather/?city=
  const weatherForm = $('#weather-form');
  if (weatherForm) {
    const out = $('#weatherDisplay');
    weatherForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const city = $('#cityInput').value.trim();
      if (!city) return;
      busy(weatherForm, true);
      show(out, el('p', 'muted', 'Fetching current conditions…'));
      try {
        const res = await fetch(`/api/weather/?city=${encodeURIComponent(city)}`);
        const d = await res.json();
        if (!d.success) { show(out, el('p', 'alert-error', d.error || 'City not found.')); return; }
        show(out,
          el('p', 'mono muted', [d.city, d.country].filter(Boolean).join(', ')),
          el('p', 'result-big', `${d.temperature}°C`),
          el('p', null, d.description),
          kv([['Feels like', d.feels_like !== undefined ? `${d.feels_like}°C` : ''], ['Humidity', d.humidity !== undefined ? `${d.humidity}%` : ''],
              ['Wind', d.wind_speed !== undefined ? `${d.wind_speed} km/h ${d.wind_direction || ''}`.trim() : ''], ['Visibility', d.visibility !== undefined ? (d.visibility === 'N/A' ? 'N/A' : `${d.visibility} km`) : ''],
              ['Pressure', d.pressure ? `${d.pressure} hPa` : '']]),
          el('p', 'form-note', d.source ? `Source: ${d.source}` : ''));
      } catch {
        show(out, el('p', 'alert-error', 'Network error. Please try again.'));
      } finally { busy(weatherForm, false); }
    });
  }

  // Horoscope: GET /api/horoscope/<sign>/
  const horoForm = $('#horoscope-form');
  if (horoForm) {
    const out = $('#horoscopeDisplay');
    horoForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const sign = $('#zodiacSelect').value;
      if (!sign) return;
      busy(horoForm, true);
      show(out, el('p', 'muted', 'Reading today’s Rasifal…'));
      try {
        const res = await fetch(`/api/horoscope/${sign}/`);
        const d = await res.json();
        if (!res.ok || !d.description) { show(out, el('p', 'alert-error', d.message || d.error || 'Horoscope unavailable right now. Please try later.')); return; }
        const name = $('#zodiacSelect').selectedOptions[0].textContent;
        show(out,
          el('p', 'mono muted', [d.current_date, d.date_range].filter(Boolean).join(' · ')),
          el('p', 'result-big', name),
          el('p', null, d.description),
          kv([['Lucky number', d.lucky_number], ['Lucky colour', d.color], ['Lucky time', d.lucky_time], ['Mood', d.mood], ['Compatibility', d.compatibility]]),
          el('p', 'form-note', d.source ? `Source: ${d.source}` : ''));
      } catch {
        show(out, el('p', 'alert-error', 'Network error. Please try again.'));
      } finally { busy(horoForm, false); }
    });
  }

  // Love calculator (client-side, same scoring as before).
  function loveScore(a, b) {
    const x = a.toLowerCase().replace(/\s/g, ''), y = b.toLowerCase().replace(/\s/g, '');
    const common = new Set([...x].filter((ch) => y.includes(ch))).size;
    let score = (common * 7 + (x.length + y.length) * 3) % 101;
    if (score < 51) score = Math.min(score + 50, 100);
    return score;
  }
  const loveForm = $('#love-form');
  if (loveForm) {
    const out = $('#loveResult');
    loveForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const a = $('#boyName').value.trim(), b = $('#girlName').value.trim();
      if (!a || !b) return;
      const p = loveScore(a, b);
      const [status, msg] = p >= 90 ? ['Perfect match', 'Made for each other.']
        : p >= 80 ? ['Excellent compatibility', 'A wonderful connection.']
        : p >= 70 ? ['Great match', 'Strong compatibility.']
        : p >= 60 ? ['Good compatibility', 'With a little effort, this works beautifully.']
        : ['Room to grow', 'Every great story starts somewhere.'];
      show(out, el('p', 'mono muted', `${a} + ${b}`), el('p', 'result-big', `${p}%`), el('p', null, `${status}. ${msg}`));
    });
  }
})();
