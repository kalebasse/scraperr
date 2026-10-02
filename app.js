/**
 * SCRAPERR — Benin Tourism Intelligence Dashboard
 * Main application logic: data loading, filtering, rendering, bookmarking.
 */

(function () {
  'use strict';

  // ─── STATE ──────────────────────────────────────────────────
  const state = {
    feed: null,             // Full dashboard_feed.json
    items: [],              // All items
    filteredItems: [],      // Currently visible items
    savedIds: new Set(),    // Bookmarked item IDs
    activeSource: 'all',
    activeCategory: 'all',
    searchQuery: '',
    sortOrder: 'newest',
    displayCount: 12,       // Cards shown (pagination)
    CARDS_PER_PAGE: 12,
  };

  // ─── SOURCE CONFIG ──────────────────────────────────────────
  const SOURCE_CONFIG = {
    google_news_fr: { color: '#4285F4', icon: '🇫🇷', label: 'Google News (FR)' },
    google_news_en: { color: '#4285F4', icon: '🇬🇧', label: 'Google News (EN)' },
    benin_tourisme: { color: '#C99A44', icon: '🇧🇯', label: 'Bénin Tourisme' },
    reddit:         { color: '#FF4500', icon: '💬', label: 'Reddit' },
    youtube:        { color: '#FF0000', icon: '▶️', label: 'YouTube' },
    newsdata:       { color: '#8B5CF6', icon: '📰', label: 'NewsData' },
  };

  const CATEGORY_EMOJI = {
    policy: '🏛️', hotel: '🏨', restaurant: '🍽️', lounge: '🛋️',
    bar: '🍸', tour_guide: '🧭', agency: '✈️', festival: '🎭',
    transport: '🚗', culture: '🏺', general: '📰',
  };

  const PLACEHOLDER_ICONS = ['🌍', '🗺️', '🌴', '🏖️', '🛕', '🎶', '🍍', '🌺'];

  // ─── DOM REFS ───────────────────────────────────────────────
  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => document.querySelectorAll(sel);

  const els = {
    cardGrid:       $('#card-grid'),
    emptyState:     $('#empty-state'),
    loadMoreContainer: $('#load-more-container'),
    btnLoadMore:    $('#btn-load-more'),
    searchInput:    $('#search-input'),
    feedSort:       $('#feed-sort'),
    feedTitle:      $('#feed-title'),
    ticker:         $('#ticker'),
    toast:          $('#toast'),
    toastMessage:   $('#toast-message'),
    btnRefresh:     $('#btn-refresh'),
    hamburger:      $('#hamburger'),
    sidebar:        $('#sidebar'),
    lastUpdated:    $('#last-updated'),
    // Stat values
    statTotal:      $('#stat-total-value'),
    statTotalSub:   $('#stat-total-sub'),
    statNew:        $('#stat-new-value'),
    statSaved:      $('#stat-saved-value'),
    statSources:    $('#stat-sources-value'),
  };

  // ─── INIT ───────────────────────────────────────────────────
  function init() {
    loadSavedItems();
    loadFeed();
    bindEvents();
  }

  // ─── DATA LOADING ───────────────────────────────────────────
  async function loadFeed() {
    try {
      const resp = await fetch('dashboard_feed.json?t=' + Date.now());
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      state.feed = await resp.json();
      state.items = state.feed.items || [];

      // Restore saved state
      state.items.forEach(item => {
        item._saved = state.savedIds.has(item.id);
      });

      applyFilters();
      renderStats();
      renderTicker();
      updateLastUpdated();
      showToast(`Loaded ${state.items.length} articles`);
    } catch (err) {
      console.error('Failed to load feed:', err);
      showToast('Could not load feed — run scrapers first');
      renderEmptyState();
    }
  }

  // ─── FILTERING ──────────────────────────────────────────────
  function applyFilters() {
    let items = [...state.items];

    // Source filter
    if (state.activeSource !== 'all') {
      items = items.filter(i => i.source === state.activeSource);
    }

    // Category filter
    if (state.activeCategory !== 'all') {
      items = items.filter(i =>
        i.categories && i.categories.includes(state.activeCategory)
      );
    }

    // Search
    if (state.searchQuery) {
      const q = state.searchQuery.toLowerCase();
      items = items.filter(i =>
        (i.title || '').toLowerCase().includes(q) ||
        (i.description || '').toLowerCase().includes(q) ||
        (i.author || '').toLowerCase().includes(q)
      );
    }

    // Sort
    items.sort((a, b) => {
      const da = new Date(a.published_at || 0);
      const db = new Date(b.published_at || 0);
      return state.sortOrder === 'newest' ? db - da : da - db;
    });

    state.filteredItems = items;
    state.displayCount = state.CARDS_PER_PAGE;
    renderCards();
    updateFeedTitle();
  }

  // ─── RENDER: CARDS ──────────────────────────────────────────
  function renderCards() {
    const items = state.filteredItems.slice(0, state.displayCount);

    if (items.length === 0) {
      els.cardGrid.innerHTML = '';
      els.emptyState.style.display = 'block';
      els.loadMoreContainer.style.display = 'none';
      return;
    }

    els.emptyState.style.display = 'none';

    els.cardGrid.innerHTML = items.map((item, idx) => {
      const srcConf = SOURCE_CONFIG[item.source] || { color: '#C99A44', icon: '📰', label: item.source_label || item.source };
      const cat = (item.categories && item.categories[0]) || 'general';
      const catEmoji = CATEGORY_EMOJI[cat] || '📰';
      const timeAgo = getTimeAgo(item.published_at);
      const isSaved = state.savedIds.has(item.id);
      const placeholder = PLACEHOLDER_ICONS[idx % PLACEHOLDER_ICONS.length];

      const imageHtml = item.image_url
        ? `<img class="news-card__image" src="${escHtml(item.image_url)}" alt="" loading="lazy" onerror="this.outerHTML='<div class=\\'news-card__image news-card__image--placeholder\\'>${placeholder}</div>'">`
        : `<div class="news-card__image news-card__image--placeholder">${placeholder}</div>`;

      return `
        <article class="news-card" style="animation-delay: ${idx * 0.04}s">
          ${imageHtml}
          <div class="news-card__body">
            <div class="news-card__meta">
              <span class="news-card__category">${catEmoji} ${cat.replace('_', ' ')}</span>
              <span class="news-card__source">
                <span class="news-card__source-dot" style="background: ${srcConf.color}"></span>
                ${escHtml(srcConf.label)}
              </span>
              <span class="news-card__time">${timeAgo}</span>
              ${item.is_new ? '<span class="news-card__new-badge">New</span>' : ''}
            </div>
            <h3 class="news-card__title">${escHtml(item.title)}</h3>
            <p class="news-card__desc">${escHtml(item.description)}</p>
            <div class="news-card__footer">
              <a href="${escHtml(item.url)}" target="_blank" rel="noopener" class="news-card__read">
                Read article →
              </a>
              <button class="news-card__save ${isSaved ? 'news-card__save--saved' : ''}"
                      data-id="${escHtml(item.id)}"
                      title="${isSaved ? 'Remove bookmark' : 'Save article'}">
                ${isSaved ? '★' : '☆'}
              </button>
            </div>
          </div>
        </article>
      `;
    }).join('');

    // Show/hide load more
    if (state.filteredItems.length > state.displayCount) {
      els.loadMoreContainer.style.display = 'block';
    } else {
      els.loadMoreContainer.style.display = 'none';
    }
  }

  // ─── RENDER: STATS ──────────────────────────────────────────
  function renderStats() {
    const meta = state.feed?.meta || {};
    animateCounter(els.statTotal, meta.total_items || 0);
    animateCounter(els.statNew, meta.new_items_count || 0);
    animateCounter(els.statSaved, state.savedIds.size);
    animateCounter(els.statSources, (meta.sources_scraped || []).length);
    els.statTotalSub.textContent = `from ${(meta.sources_scraped || []).length} sources`;
  }

  function animateCounter(el, target) {
    const duration = 800;
    const start = parseInt(el.textContent) || 0;
    const diff = target - start;
    if (diff === 0) { el.textContent = target; return; }
    const startTime = performance.now();

    function step(now) {
      const elapsed = now - startTime;
      const progress = Math.min(elapsed / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic
      el.textContent = Math.round(start + diff * eased);
      if (progress < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  // ─── RENDER: TICKER ─────────────────────────────────────────
  function renderTicker() {
    const counts = {};
    state.items.forEach(item => {
      counts[item.source] = (counts[item.source] || 0) + 1;
    });

    // Update sidebar counts
    const countAll = $('#count-all');
    if (countAll) countAll.textContent = state.items.length;

    Object.keys(SOURCE_CONFIG).forEach(src => {
      const countEl = $(`#count-${src}`);
      if (countEl) countEl.textContent = counts[src] || 0;
    });

    // Build ticker strip
    els.ticker.innerHTML = Object.entries(SOURCE_CONFIG)
      .map(([key, conf]) => {
        const count = counts[key] || 0;
        return `
          <div class="ticker__item">
            <div class="ticker__icon" style="background: ${conf.color}">${conf.icon}</div>
            <span class="ticker__name">${conf.label}</span>
            <span class="ticker__count">${count}</span>
            ${count > 0 ? '<span class="ticker__trend ticker__trend--up">●</span>' : ''}
          </div>
        `;
      }).join('');
  }

  // ─── RENDER: EMPTY & SAVED TAB ──────────────────────────────
  function renderEmptyState() {
    els.cardGrid.innerHTML = '';
    els.emptyState.style.display = 'block';
    els.loadMoreContainer.style.display = 'none';
  }

  function renderSavedTab() {
    const savedItems = state.items.filter(i => state.savedIds.has(i.id));
    state.filteredItems = savedItems;
    state.displayCount = state.CARDS_PER_PAGE;
    renderCards();
    els.feedTitle.textContent = `Saved Items (${savedItems.length})`;
  }

  // ─── EVENTS ─────────────────────────────────────────────────
  function bindEvents() {
    // Tabs
    $$('.topnav__tab').forEach(tab => {
      tab.addEventListener('click', () => {
        $$('.topnav__tab').forEach(t => t.classList.remove('topnav__tab--active'));
        tab.classList.add('topnav__tab--active');

        const tabName = tab.dataset.tab;
        if (tabName === 'saved') {
          renderSavedTab();
        } else if (tabName === 'dashboard') {
          state.activeSource = 'all';
          state.activeCategory = 'all';
          resetActiveFilters();
          applyFilters();
        } else if (tabName === 'sources') {
          // Focus sidebar
          els.sidebar.classList.add('sidebar--open');
        }
      });
    });

    // Source filters
    $$('#source-filters .filter-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        $$('#source-filters .filter-btn').forEach(b => b.classList.remove('filter-btn--active'));
        btn.classList.add('filter-btn--active');
        state.activeSource = btn.dataset.source;
        applyFilters();
      });
    });

    // Category filters
    $$('#category-filters .filter-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        $$('#category-filters .filter-btn').forEach(b => b.classList.remove('filter-btn--active'));
        btn.classList.add('filter-btn--active');
        state.activeCategory = btn.dataset.category;
        applyFilters();
      });
    });

    // Search
    let searchTimeout;
    els.searchInput.addEventListener('input', () => {
      clearTimeout(searchTimeout);
      searchTimeout = setTimeout(() => {
        state.searchQuery = els.searchInput.value.trim();
        applyFilters();
      }, 250);
    });

    // Sort
    els.feedSort.addEventListener('change', () => {
      state.sortOrder = els.feedSort.value;
      applyFilters();
    });

    // Load more
    els.btnLoadMore.addEventListener('click', () => {
      state.displayCount += state.CARDS_PER_PAGE;
      renderCards();
    });

    // Refresh
    els.btnRefresh.addEventListener('click', () => {
      els.btnRefresh.classList.add('spinning');
      loadFeed().finally(() => {
        setTimeout(() => els.btnRefresh.classList.remove('spinning'), 600);
      });
    });

    // Save/bookmark (delegated)
    els.cardGrid.addEventListener('click', (e) => {
      const saveBtn = e.target.closest('.news-card__save');
      if (!saveBtn) return;
      const id = saveBtn.dataset.id;
      toggleSave(id);
      // Update button
      if (state.savedIds.has(id)) {
        saveBtn.classList.add('news-card__save--saved');
        saveBtn.innerHTML = '★';
        saveBtn.title = 'Remove bookmark';
        showToast('Article saved ★');
      } else {
        saveBtn.classList.remove('news-card__save--saved');
        saveBtn.innerHTML = '☆';
        saveBtn.title = 'Save article';
        showToast('Bookmark removed');
      }
      animateCounter(els.statSaved, state.savedIds.size);
    });

    // Hamburger
    els.hamburger.addEventListener('click', () => {
      els.hamburger.classList.toggle('active');
      els.sidebar.classList.toggle('sidebar--open');
    });

    // Close sidebar on outside click (mobile)
    document.addEventListener('click', (e) => {
      if (window.innerWidth <= 768) {
        if (!els.sidebar.contains(e.target) && !els.hamburger.contains(e.target)) {
          els.sidebar.classList.remove('sidebar--open');
          els.hamburger.classList.remove('active');
        }
      }
    });
  }

  // ─── SAVE/BOOKMARK ──────────────────────────────────────────
  function toggleSave(id) {
    if (state.savedIds.has(id)) {
      state.savedIds.delete(id);
    } else {
      state.savedIds.add(id);
    }
    persistSavedItems();
  }

  function loadSavedItems() {
    try {
      const raw = localStorage.getItem('scraperr_saved');
      if (raw) {
        const arr = JSON.parse(raw);
        arr.forEach(id => state.savedIds.add(id));
      }
    } catch (e) {
      console.warn('Could not load saved items:', e);
    }
  }

  function persistSavedItems() {
    try {
      localStorage.setItem('scraperr_saved', JSON.stringify([...state.savedIds]));
    } catch (e) {
      console.warn('Could not persist saved items:', e);
    }
  }

  // ─── HELPERS ────────────────────────────────────────────────
  function resetActiveFilters() {
    $$('#source-filters .filter-btn').forEach(b => b.classList.remove('filter-btn--active'));
    $$('#category-filters .filter-btn').forEach(b => b.classList.remove('filter-btn--active'));
    const allSrc = document.querySelector('#source-filters .filter-btn[data-source="all"]');
    const allCat = document.querySelector('#category-filters .filter-btn[data-category="all"]');
    if (allSrc) allSrc.classList.add('filter-btn--active');
    if (allCat) allCat.classList.add('filter-btn--active');
  }

  function updateFeedTitle() {
    const parts = [];
    if (state.activeSource !== 'all') {
      const conf = SOURCE_CONFIG[state.activeSource];
      parts.push(conf ? conf.label : state.activeSource);
    }
    if (state.activeCategory !== 'all') {
      parts.push(state.activeCategory.replace('_', ' '));
    }
    if (state.searchQuery) {
      parts.push(`"${state.searchQuery}"`);
    }
    els.feedTitle.textContent = parts.length ? parts.join(' — ') : 'Latest Feed';
  }

  function updateLastUpdated() {
    const genAt = state.feed?.meta?.generated_at;
    if (genAt) {
      els.lastUpdated.textContent = getTimeAgo(genAt);
    }
  }

  function getTimeAgo(dateStr) {
    if (!dateStr) return '';
    const diff = Date.now() - new Date(dateStr).getTime();
    const mins = Math.floor(diff / 60000);
    if (mins < 1) return 'just now';
    if (mins < 60) return `${mins}m ago`;
    const hrs = Math.floor(mins / 60);
    if (hrs < 24) return `${hrs}h ago`;
    const days = Math.floor(hrs / 24);
    return `${days}d ago`;
  }

  function escHtml(str) {
    if (!str) return '';
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  }

  function showToast(message, duration = 3000) {
    els.toastMessage.textContent = message;
    els.toast.classList.add('toast--visible');
    setTimeout(() => els.toast.classList.remove('toast--visible'), duration);
  }

  // ─── BOOT ───────────────────────────────────────────────────
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

})();
