/* FizzArcade shared client logic: consent, favorites, recently played,
   client-side lists (search, favorites, recent) and small UI helpers.
   No third-party code. No network calls except the local game index. */
(function () {
  'use strict';

  var CONSENT_KEY = 'fizzarcade-consent-v1';
  var FAV_KEY = 'fizzarcade-favorites-v1';
  var RECENT_KEY = 'fizzarcade-recent-v1';
  var YEAR = 365 * 24 * 60 * 60 * 1000;
  var indexCache = null;
  var toastTimer = null;

  function readJson(key, fallback) {
    try {
      var raw = window.localStorage.getItem(key);
      if (!raw) return fallback;
      var value = JSON.parse(raw);
      return value == null ? fallback : value;
    } catch (error) {
      return fallback;
    }
  }

  function writeJson(key, value) {
    try {
      window.localStorage.setItem(key, JSON.stringify(value));
      return true;
    } catch (error) {
      return false;
    }
  }

  function getChoice() {
    var record = readJson(CONSENT_KEY, null);
    if (!record || record.v !== 1) return null;
    if (!record.t || Date.now() - record.t > YEAR) return null;
    return record.choice === 'accept' || record.choice === 'reject' ? record.choice : null;
  }

  function setChoice(choice) {
    writeJson(CONSENT_KEY, { v: 1, choice: choice, t: Date.now() });
    if (choice === 'reject') {
      try {
        window.localStorage.removeItem(FAV_KEY);
        window.localStorage.removeItem(RECENT_KEY);
      } catch (error) { /* ignore */ }
    }
    emit();
  }

  function granted() { return getChoice() === 'accept'; }

  function emit() {
    try { window.dispatchEvent(new CustomEvent('fizz:change')); } catch (error) { /* old browser */ }
  }

  function toast(message) {
    var el = document.getElementById('fz-toast');
    if (!el) {
      el = document.createElement('div');
      el.id = 'fz-toast';
      el.className = 'toast';
      el.setAttribute('role', 'status');
      el.setAttribute('aria-live', 'polite');
      document.body.appendChild(el);
    }
    el.textContent = message;
    el.classList.add('is-on');
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function () { el.classList.remove('is-on'); }, 2600);
  }

  // ---------- favorites ----------
  // Favorites are read and written only while consent is granted (Accept).
  // When the consent record is missing, rejected or older than a year this
  // returns an empty list and nothing is written.
  function favorites() {
    if (!granted()) return [];
    var list = readJson(FAV_KEY, []);
    return Array.isArray(list) ? list.filter(function (x) { return typeof x === 'string'; }) : [];
  }
  function isFavorite(slug) { return favorites().indexOf(slug) !== -1; }
  function toggleFavorite(slug) {
    if (!granted()) return [];
    var list = favorites();
    var at = list.indexOf(slug);
    if (at === -1) list.push(slug); else list.splice(at, 1);
    writeJson(FAV_KEY, list);
    emit();
    return list;
  }

  // ---------- recently played ----------
  function recent() {
    var list = readJson(RECENT_KEY, []);
    if (!Array.isArray(list)) return [];
    return list.filter(function (x) { return x && typeof x.slug === 'string'; }).slice(0, 16);
  }
  function addRecent(slug) {
    if (!granted() || !slug) return;
    var list = recent().filter(function (x) { return x.slug !== slug; });
    list.unshift({ slug: slug, t: Date.now() });
    writeJson(RECENT_KEY, list.slice(0, 16));
    emit();
  }

  // ---------- game index + cards ----------
  function gameIndex() {
    if (indexCache) return indexCache;
    indexCache = fetch('/arcade-assets/games-index.json', { credentials: 'omit' })
      .then(function (res) {
        if (!res.ok) throw new Error('index ' + res.status);
        return res.json();
      })
      .then(function (data) {
        return Array.isArray(data) ? data : [];
      })
      .catch(function () { return []; });
    return indexCache;
  }

  function esc(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }

  function heartSvg() {
    return '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20.8 5.6a5.2 5.2 0 0 0-7.4 0L12 7l-1.4-1.4a5.2 5.2 0 1 0-7.4 7.4l1.4 1.4L12 21.8l7.4-7.4 1.4-1.4a5.2 5.2 0 0 0 0-7.4z"/></svg>';
  }

  function cardHtml(game) {
    var slug = esc(game.slug);
    var title = esc(game.title);
    var saved = isFavorite(game.slug);
    var flag = game.twoPlayer && game.category !== 'two-player' ? '<span class="thumb__flag">2P</span>' : '';
    return '<article class="game-card">' +
      '<a class="game-card__link" href="/games/' + slug + '/">' +
        '<div class="thumb">' +
          '<img src="' + esc(game.thumb) + '" alt="' + title + ' game cover" width="512" height="384" loading="lazy" decoding="async">' +
          '<span class="thumb__tag">' + esc(game.categoryName) + '</span>' + flag +
        '</div>' +
        '<h3 class="game-card__title">' + title + '</h3>' +
      '</a>' +
      '<button type="button" class="fav-btn" data-fav="' + slug + '" data-fav-name="' + title + '" aria-pressed="' + (saved ? 'true' : 'false') + '" aria-label="' + (saved ? 'Remove ' : 'Save ') + title + (saved ? ' from favorites' : ' to favorites') + '">' + heartSvg() + '</button>' +
    '</article>';
  }

  function renderCards(container, games) {
    container.innerHTML = games.map(cardHtml).join('');
  }

  function syncFavoriteButtons() {
    var buttons = document.querySelectorAll('[data-fav]');
    for (var i = 0; i < buttons.length; i += 1) {
      var btn = buttons[i];
      var slug = btn.getAttribute('data-fav');
      var saved = isFavorite(slug);
      btn.setAttribute('aria-pressed', saved ? 'true' : 'false');
      var text = btn.querySelector('[data-fav-text]');
      if (text) {
        // Player bar button: visible text plus a hidden game title. No
        // aria-label, so the visible text always matches the accessible name.
        text.textContent = saved ? 'Saved' : 'Favorite';
      } else {
        var name = btn.getAttribute('data-fav-name');
        if (name) btn.setAttribute('aria-label', (saved ? 'Remove ' : 'Save ') + name + (saved ? ' from favorites' : ' to favorites'));
      }
    }
  }

  function requireConsentForSave() {
    if (granted()) return true;
    openConsent();
    toast('Choose Accept in the banner to save games on this device.');
    return false;
  }

  // ---------- consent banner ----------
  var banner = null;
  var lastFocus = null;

  function openConsent() {
    banner = document.getElementById('fz-consent');
    if (!banner) return;
    lastFocus = document.activeElement;
    banner.hidden = false;
    var first = banner.querySelector('button');
    if (first && first.focus) first.focus();
  }

  function closeConsent(restore) {
    var el = document.getElementById('fz-consent');
    if (!el) return;
    el.hidden = true;
    if (restore && lastFocus && lastFocus.focus) { try { lastFocus.focus(); } catch (error) { /* ignore */ } }
    lastFocus = null;
  }

  function bootConsent() {
    var el = document.getElementById('fz-consent');
    if (!el) return;
    var choice = getChoice();
    if (!choice) el.hidden = false;
    el.addEventListener('click', function (event) {
      var accept = event.target.closest('[data-consent-accept]');
      var reject = event.target.closest('[data-consent-reject]');
      if (accept) { setChoice('accept'); closeConsent(true); toast('Saved. Favorites and recently played will be kept on this device.'); }
      if (reject) { setChoice('reject'); closeConsent(true); toast('Rejected. Games still play; nothing is saved on this device.'); }
    });
    document.addEventListener('click', function (event) {
      var opener = event.target.closest('[data-consent-open]');
      if (opener) { event.preventDefault(); openConsent(); }
    });
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && !el.hidden && getChoice()) closeConsent(true);
    });
  }

  // ---------- home recent strip ----------
  function renderRecentStrip() {
    var strip = document.querySelector('[data-recent-strip]');
    if (!strip) return;
    var list = granted() ? recent() : [];
    if (!list.length) {
      strip.innerHTML = '<span class="hero__recent-label">Jump back in</span><span class="recent-none">Games you play will show up here.</span>';
      return;
    }
    gameIndex().then(function (index) {
      var bySlug = {};
      index.forEach(function (g) { bySlug[g.slug] = g; });
      var items = list.map(function (x) { return bySlug[x.slug]; }).filter(Boolean).slice(0, 8);
      if (!items.length) return;
      strip.innerHTML = '<span class="hero__recent-label">Jump back in</span>' + items.map(function (g) {
        return '<a class="recent-chip" href="/games/' + esc(g.slug) + '/"><img src="' + esc(g.thumb) + '" alt="" width="34" height="30" loading="lazy" decoding="async"><span>' + esc(g.title) + '</span></a>';
      }).join('');
    });
  }

  // ---------- library pages ----------
  function readQuery() {
    try { return new URLSearchParams(window.location.search).get('q') || ''; } catch (error) { return ''; }
  }

  function setupSearch() {
    var form = document.querySelector('[data-search-page]');
    if (!form) return;
    var input = form.querySelector('input[name="q"]');
    var filters = document.querySelectorAll('[data-filter-cat]');
    var results = document.querySelector('[data-search-results]');
    var count = document.querySelector('[data-search-count]');
    var empty = document.querySelector('[data-search-empty]');
    var activeCat = 'all';
    var initial = readQuery();
    if (input) input.value = initial;

    function match(game, query, cat) {
      if (cat !== 'all' && game.category !== cat) return false;
      if (!query) return true;
      var hay = (game.title + ' ' + game.categoryName + ' ' + (game.tags || []).join(' ') + ' ' + (game.title.indexOf('.io') !== -1 ? '.io' : '')).toLowerCase();
      return query.toLowerCase().split(/\s+/).filter(Boolean).every(function (word) { return hay.indexOf(word) !== -1; });
    }

    function run(pushUrl) {
      var query = (input && input.value || '').trim();
      if (pushUrl) {
        try {
          var url = new URL(window.location.href);
          if (query) url.searchParams.set('q', query); else url.searchParams.delete('q');
          window.history.replaceState(null, '', url.pathname + (url.search || ''));
        } catch (error) { /* ignore */ }
      }
      gameIndex().then(function (index) {
        var found = index.filter(function (g) { return match(g, query, activeCat); });
        found.sort(function (a, b) {
          var q = query.toLowerCase();
          var aT = a.title.toLowerCase().indexOf(q) === 0 ? 0 : (a.title.toLowerCase().indexOf(q) !== -1 ? 1 : 2);
          var bT = b.title.toLowerCase().indexOf(q) === 0 ? 0 : (b.title.toLowerCase().indexOf(q) !== -1 ? 1 : 2);
          return aT - bT;
        });
        if (count) count.textContent = query || activeCat !== 'all'
          ? found.length + (found.length === 1 ? ' game' : ' games') + (query ? ' for "' + query + '"' : '') + (activeCat !== 'all' ? ' in ' + activeCat.replace('-', ' ') : '')
          : 'Browse all ' + found.length + ' games, or type a name, genre or tag.';
        if (results) renderCards(results, found.slice(0, 120));
        if (empty) empty.hidden = found.length !== 0;
        if (results) results.hidden = found.length === 0;
      });
    }

    form.addEventListener('submit', function (event) { event.preventDefault(); run(true); });
    if (input) input.addEventListener('input', function () { run(true); });
    for (var i = 0; i < filters.length; i += 1) {
      filters[i].addEventListener('click', function (event) {
        var btn = event.currentTarget;
        activeCat = btn.getAttribute('data-filter-cat');
        for (var j = 0; j < filters.length; j += 1) filters[j].setAttribute('aria-pressed', filters[j] === btn ? 'true' : 'false');
        run(true);
      });
    }
    run(false);
  }

  function setupFavoritesPage() {
    var grid = document.querySelector('[data-favorites-grid]');
    if (!grid) return;
    var empty = document.querySelector('[data-favorites-empty]');
    var count = document.querySelector('[data-favorites-count]');
    function draw() {
      var list = granted() ? favorites() : [];
      gameIndex().then(function (index) {
        var bySlug = {};
        index.forEach(function (g) { bySlug[g.slug] = g; });
        var items = list.map(function (slug) { return bySlug[slug]; }).filter(Boolean);
        if (count) count.textContent = items.length ? items.length + (items.length === 1 ? ' saved game' : ' saved games') : '';
        if (!items.length) {
          if (grid) grid.innerHTML = '';
          if (empty) empty.hidden = false;
          return;
        }
        if (empty) empty.hidden = true;
        if (grid) grid.hidden = false;
        renderCards(grid, items);
        syncFavoriteButtons();
      });
    }
    window.addEventListener('fizz:change', draw);
    draw();
  }

  function setupRecentPage() {
    var grid = document.querySelector('[data-recent-grid]');
    if (!grid) return;
    var empty = document.querySelector('[data-recent-empty]');
    function draw() {
      var list = granted() ? recent() : [];
      gameIndex().then(function (index) {
        var bySlug = {};
        index.forEach(function (g) { bySlug[g.slug] = g; });
        var items = list.map(function (x) { return bySlug[x.slug]; }).filter(Boolean);
        if (!items.length) {
          grid.innerHTML = '';
          if (empty) empty.hidden = false;
          return;
        }
        if (empty) empty.hidden = true;
        grid.hidden = false;
        renderCards(grid, items);
        syncFavoriteButtons();
      });
    }
    window.addEventListener('fizz:change', draw);
    draw();
  }

  // ---------- global click handling for favorite buttons ----------
  document.addEventListener('click', function (event) {
    var btn = event.target.closest('[data-fav]');
    if (!btn) return;
    event.preventDefault();
    var slug = btn.getAttribute('data-fav');
    if (!granted() && !isFavorite(slug)) {
      if (requireConsentForSave()) {
        toggleFavorite(slug);
        toast('Saved to favorites.');
      }
      return;
    }
    var list = toggleFavorite(slug);
    var saved = list.indexOf(slug) !== -1;
    syncFavoriteButtons();
    if (btn.hasAttribute('data-fav-label')) toast(saved ? 'Saved to favorites.' : 'Removed from favorites.');
  });

  window.FizzArcade = {
    getChoice: getChoice, granted: granted, openConsent: openConsent, toast: toast,
    favorites: favorites, isFavorite: isFavorite, toggleFavorite: toggleFavorite,
    recent: recent, addRecent: addRecent, gameIndex: gameIndex,
    cardHtml: cardHtml, renderCards: renderCards, syncFavoriteButtons: syncFavoriteButtons,
  };

  function init() {
    bootConsent();
    renderRecentStrip();
    setupSearch();
    setupFavoritesPage();
    setupRecentPage();
    syncFavoriteButtons();
    window.addEventListener('fizz:change', function () {
      syncFavoriteButtons();
      renderRecentStrip();
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
