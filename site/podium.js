/* Подіум на сайті: топ-10 гравців зі знімка гри podium/current.
 * Знімок раз на годину пише сервер гри (функція hourlyPodium, репозиторій mining-game). Правила Firestore відкривають
 * без входу лише цей один документ, тому сторінка читає його звичайним запитом до REST API, без Firebase SDK.
 * У документі тільки місце, нікнейм і капітал (без UID), курси й кількість гравців. */
(() => {
  'use strict';
  const URL = 'https://firestore.googleapis.com/v1/projects/cryp-togame/databases/(default)/documents/podium/current'
    + '?key=AIzaSyAu8x-RIQRlux8pD9ebKPsEwe61OTKE6a4'; // публічний веб-ключ гри (firebase-config.js), доступ вирішують правила
  const REFRESH_MS = 5 * 60 * 1000;
  const $ = (id) => document.getElementById(id);
  const box = $('podium');
  if (!box) return;

  // Значення Firestore REST: { integerValue: "5" }, { doubleValue: 1.5 }, { stringValue }, { arrayValue }, { mapValue } ...
  const plain = (value) => {
    if (!value || typeof value !== 'object') return null;
    if ('stringValue' in value) return value.stringValue;
    if ('integerValue' in value) return Number(value.integerValue);
    if ('doubleValue' in value) return Number(value.doubleValue);
    if ('timestampValue' in value) return new Date(value.timestampValue);
    if ('arrayValue' in value) return (value.arrayValue.values || []).map(plain);
    if ('mapValue' in value) {
      const out = {};
      for (const [key, inner] of Object.entries(value.mapValue.fields || {})) out[key] = plain(inner);
      return out;
    }
    return null;
  };

  const money = (n) => Math.round(n).toLocaleString('uk-UA') + ' ₴';
  const when = (date) => new Intl.DateTimeFormat('uk-UA', { day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' }).format(date);
  const el = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  };

  function show(state, message) {
    box.dataset.state = state;
    $('podiumNote').textContent = message || '';
  }

  function render(doc) {
    const fields = plain({ mapValue: { fields: doc.fields || {} } });
    const entries = (Array.isArray(fields.entries) ? fields.entries : [])
      .filter((entry) => entry && typeof entry === 'object')
      .slice(0, 10)
      .map((entry, index) => ({
        rank: index + 1,
        nickname: String(entry.nickname || 'Гравець').slice(0, 20),
        capital: Math.max(0, Number(entry.totalCapital) || 0)
      }));
    const updated = fields.updatedAt instanceof Date && !Number.isNaN(fields.updatedAt.getTime()) ? fields.updatedAt : null;
    $('podiumUpdated').textContent = updated ? when(updated) : '—';
    if (updated) $('podiumUpdated').dateTime = updated.toISOString();
    $('podiumPlayers').textContent = Number(fields.playerCount) > 0 ? String(fields.playerCount) : '—';
    if (!entries.length) return show('empty', 'Рейтинг з’явиться після найближчого погодинного оновлення.');

    const top = entries[0].capital || 1;
    const stage = $('podiumTop');
    stage.replaceChildren(...entries.slice(0, 3).map((entry) => {
      const card = el('li', 'place p' + entry.rank);
      card.append(el('span', 'medal', String(entry.rank)), el('b', 'nick', entry.nickname), el('span', 'cap', money(entry.capital)));
      card.setAttribute('aria-label', entry.rank + ' місце: ' + entry.nickname + ', ' + money(entry.capital));
      return card;
    }));
    const rows = $('podiumRows');
    rows.replaceChildren(...entries.slice(3).map((entry) => {
      const row = el('tr');
      const bar = el('i');
      bar.style.setProperty('--w', String(Math.max(0.02, entry.capital / top)));
      const capital = el('td', 'cap', money(entry.capital));
      capital.prepend(bar);
      row.append(el('td', 'rank', String(entry.rank)), el('td', 'nick', entry.nickname), capital);
      return row;
    }));
    $('podiumRest').hidden = entries.length <= 3;
    show('ready');
  }

  let busy = false;
  async function load() {
    if (busy) return;
    busy = true;
    try {
      const response = await fetch(URL, { cache: 'no-store' });
      if (response.status === 404) return show('empty', 'Рейтинг з’явиться після найближчого погодинного оновлення.');
      if (!response.ok) throw new Error('HTTP ' + response.status);
      render(await response.json());
    } catch (error) {
      console.error('Подіум не завантажився:', error);
      // Якщо таблиця вже є, лишаємо її: наступна спроба буде за кілька хвилин.
      if (box.dataset.state !== 'ready') show('error', 'Не вдалося завантажити рейтинг. Перевір інтернет і онови сторінку.');
    } finally {
      busy = false;
    }
  }

  load();
  setInterval(() => { if (!document.hidden) load(); }, REFRESH_MS);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) load(); });
})();
