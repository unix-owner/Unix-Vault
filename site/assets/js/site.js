/* Unix Vault site interactions — no dependencies. */
(function () {
  'use strict';

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const esc = (str) => String(str).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  /* ------------------------------------------------------------------ *
   * Header, progress, mobile nav, back to top
   * ------------------------------------------------------------------ */
  const header = $('#site-header');
  const progress = $('#scroll-progress');
  const toTop = $('#to-top');

  function onScroll() {
    const y = window.scrollY || document.documentElement.scrollTop;
    if (header) header.classList.toggle('is-scrolled', y > 14);
    if (progress) {
      const max = document.documentElement.scrollHeight - window.innerHeight;
      progress.style.transform = `scaleX(${max > 0 ? Math.min(1, y / max) : 0})`;
    }
    if (toTop) toTop.classList.toggle('is-visible', y > 680);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  if (toTop) {
    toTop.addEventListener('click', () => {
      window.scrollTo({ top: 0, behavior: reduceMotion ? 'auto' : 'smooth' });
    });
  }

  const navToggle = $('#nav-toggle');
  const navLinks = $('#nav-links');
  if (navToggle && navLinks) {
    navToggle.addEventListener('click', () => {
      const open = navLinks.classList.toggle('is-open');
      navToggle.setAttribute('aria-expanded', String(open));
    });
    navLinks.addEventListener('click', (e) => {
      if (e.target.closest('a')) {
        navLinks.classList.remove('is-open');
        navToggle.setAttribute('aria-expanded', 'false');
      }
    });
    document.addEventListener('click', (e) => {
      if (!e.target.closest('.nav-shell')) {
        navLinks.classList.remove('is-open');
        navToggle.setAttribute('aria-expanded', 'false');
      }
    });
  }

  /* ------------------------------------------------------------------ *
   * Reveal on scroll + counters + bento spotlight + card tilt
   * ------------------------------------------------------------------ */
  const revealEls = $$('.reveal');
  if ('IntersectionObserver' in window && !reduceMotion) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
    revealEls.forEach((el) => io.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add('is-visible'));
  }

  // animated stat counters
  const counters = $$('[data-count]');
  function runCounter(el) {
    const target = parseFloat(el.getAttribute('data-count'));
    const suffix = el.getAttribute('data-suffix') || '';
    const duration = 1300;
    if (reduceMotion || !isFinite(target)) { el.textContent = target + suffix; return; }
    const start = performance.now();
    const decimals = (el.getAttribute('data-decimals') | 0);
    function tick(now) {
      const p = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - p, 3);
      const val = target * eased;
      el.textContent = (decimals ? val.toFixed(decimals) : Math.round(val).toLocaleString('en-US')) + suffix;
      if (p < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }
  if (counters.length) {
    if ('IntersectionObserver' in window && !reduceMotion) {
      const co = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) { runCounter(entry.target); co.unobserve(entry.target); }
        });
      }, { threshold: 0.5 });
      counters.forEach((el) => co.observe(el));
    } else {
      counters.forEach(runCounter);
    }
  }

  $$('.b-card').forEach((card) => {
    card.addEventListener('pointermove', (e) => {
      const r = card.getBoundingClientRect();
      card.style.setProperty('--mx', `${((e.clientX - r.left) / r.width) * 100}%`);
      card.style.setProperty('--my', `${((e.clientY - r.top) / r.height) * 100}%`);
    });
  });

  const vaultCard = $('#vault-card');
  if (vaultCard && !reduceMotion && window.matchMedia('(hover: hover)').matches) {
    let raf = null;
    vaultCard.addEventListener('pointermove', (e) => {
      if (raf) return;
      raf = requestAnimationFrame(() => {
        const r = vaultCard.getBoundingClientRect();
        const px = (e.clientX - r.left) / r.width - 0.5;
        const py = (e.clientY - r.top) / r.height - 0.5;
        vaultCard.style.transform = `perspective(1100px) rotateY(${px * 7}deg) rotateX(${-py * 6}deg) translateY(-3px)`;
        raf = null;
      });
    });
    vaultCard.addEventListener('pointerleave', () => {
      vaultCard.style.transform = '';
    });
  }

  /* ------------------------------------------------------------------ *
   * FAQ accordion
   * ------------------------------------------------------------------ */
  $$('.faq-item').forEach((item, idx) => {
    const btn = $('.faq-q', item);
    const panel = $('.faq-a', item);
    if (!btn || !panel) return;
    const open = idx === 0;
    item.classList.toggle('is-open', open);
    btn.setAttribute('aria-expanded', String(open));
    panel.style.maxHeight = open ? panel.scrollHeight + 'px' : '0px';
    btn.addEventListener('click', () => {
      const isOpen = item.classList.contains('is-open');
      // close siblings for a tidy accordion (optional, keeps layout calm)
      $$('.faq-item', item.parentElement).forEach((other) => {
        if (other === item) return;
        other.classList.remove('is-open');
        const ob = $('.faq-q', other); const op = $('.faq-a', other);
        if (ob) ob.setAttribute('aria-expanded', 'false');
        if (op) op.style.maxHeight = '0px';
      });
      item.classList.toggle('is-open', !isOpen);
      btn.setAttribute('aria-expanded', String(!isOpen));
      panel.style.maxHeight = !isOpen ? panel.scrollHeight + 'px' : '0px';
    });
    panel.addEventListener('transitionend', () => {
      if (item.classList.contains('is-open')) panel.style.maxHeight = 'none';
    }, { once: false });
  });
  // Recalculate open panel on resize
  let faqTimer = null;
  window.addEventListener('resize', () => {
    clearTimeout(faqTimer);
    faqTimer = setTimeout(() => {
      $$('.faq-item.is-open .faq-a').forEach((p) => { p.style.maxHeight = 'none'; });
    }, 150);
  });

  /* ------------------------------------------------------------------ *
   * Copy buttons: command pills + code blocks
   * ------------------------------------------------------------------ */
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).catch(() => legacyCopy(text));
    }
    return Promise.resolve(legacyCopy(text));
  }
  function legacyCopy(text) {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); } catch (_) {}
    document.body.removeChild(ta);
  }
  $$('[data-copy]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const targetSel = btn.getAttribute('data-copy');
      const target = targetSel ? $(targetSel) : null;
      const text = target ? target.textContent : (btn.getAttribute('data-copy-text') || '');
      await copyText(text.trim());
      const original = btn.getAttribute('data-label') || btn.textContent;
      btn.setAttribute('data-label', original);
      btn.textContent = 'Copied ✓';
      setTimeout(() => { btn.textContent = original; }, 1500);
    });
  });

  // Wrap rich prose code blocks with a copy button
  $$('.prose pre').forEach((pre) => {
    const wrap = document.createElement('div');
    wrap.className = 'pre-wrap';
    pre.parentNode.insertBefore(wrap, pre);
    wrap.appendChild(pre);
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'copy-code';
    btn.textContent = 'Copy';
    btn.addEventListener('click', async () => {
      const code = pre.querySelector('code');
      await copyText((code || pre).innerText.replace(/\s+$/, ''));
      btn.textContent = 'Copied ✓';
      setTimeout(() => { btn.textContent = 'Copy'; }, 1400);
    });
    wrap.appendChild(btn);
  });

  /* ------------------------------------------------------------------ *
   * Catalog explorer (landing)
   * ------------------------------------------------------------------ */
  const catalogGrid = $('#catalog-grid');
  const CATALOG = Array.isArray(window.UNIX_VAULT_CATALOG) ? window.UNIX_VAULT_CATALOG : [];
  if (catalogGrid && CATALOG.length) {
    const searchInput = $('#catalog-search');
    const tabs = $$('[data-filter]');
    const countEl = $('#catalog-count');
    const moreBtn = $('#catalog-more');
    const totalEl = $('#catalog-total');
    const state = { type: 'all', q: '', limit: 12 };

    const typeTotals = CATALOG.reduce((acc, e) => { acc[e.type] = (acc[e.type] || 0) + 1; return acc; }, {});
    if (totalEl) totalEl.textContent = String(CATALOG.length);

    function filtered() {
      const q = state.q.trim().toLowerCase();
      return CATALOG.filter((e) => {
        if (state.type !== 'all' && e.type !== state.type) return false;
        if (!q) return true;
        return (e.name + ' ' + e.description + ' ' + e.id + ' ' + e.type).toLowerCase().includes(q);
      });
    }

    function shortSource(src) {
      return src.replace(/^https?:\/\//, '').replace(/^github\.com\//, '');
    }

    function card(e, i) {
      return `<article class="tool-card" data-type="${esc(e.type)}" style="animation-delay:${Math.min(i, 12) * 28}ms" title="Source: ${esc(e.source)}">
        <div class="tool-top">
          <span class="tool-type">${esc(e.type)}</span>
          <span class="tool-id">${esc(e.id)}</span>
        </div>
        <h3 class="tool-name">${esc(e.name)}</h3>
        <p class="tool-desc">${esc(e.description)}</p>
        <div class="tool-src">
          <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>
          <span>${esc(shortSource(e.source))}</span>
        </div>
      </article>`;
    }

    function render() {
      const list = filtered();
      const visible = list.slice(0, state.limit);
      if (!visible.length) {
        catalogGrid.innerHTML = '<div class="catalog-empty" style="grid-column:1/-1">Nothing matches that search. Try "browser", "memory", "design" or "3d".</div>';
      } else {
        catalogGrid.innerHTML = visible.map(card).join('');
      }
      if (countEl) countEl.textContent = `Showing ${visible.length} of ${list.length} ${list.length === 1 ? 'entry' : 'entries'}`;
      if (moreBtn) {
        moreBtn.style.display = list.length > state.limit ? '' : 'none';
        moreBtn.textContent = `Show more (${list.length - state.limit} left) →`;
      }
    }

    tabs.forEach((tab) => {
      const type = tab.getAttribute('data-filter');
      const badge = $('b', tab);
      if (badge) badge.textContent = type === 'all' ? String(CATALOG.length) : String(typeTotals[type] || 0);
      tab.addEventListener('click', () => {
        tabs.forEach((t) => { t.classList.remove('is-active'); t.setAttribute('aria-pressed', 'false'); });
        tab.classList.add('is-active');
        tab.setAttribute('aria-pressed', 'true');
        state.type = type;
        state.limit = 12;
        render();
      });
    });

    if (searchInput) {
      let t = null;
      searchInput.addEventListener('input', () => {
        clearTimeout(t);
        t = setTimeout(() => { state.q = searchInput.value; state.limit = 12; render(); }, 110);
      });
    }
    if (moreBtn) {
      moreBtn.addEventListener('click', () => { state.limit += 12; render(); });
    }
    render();
  }

  /* ------------------------------------------------------------------ *
   * Chat simulator — a tiny mirror of the strict scripted protocol
   * ------------------------------------------------------------------ */
  const simChat = $('#sim-chat');
  const simChips = $('#sim-chips');
  const simForm = $('#sim-form');
  const simInput = $('#sim-input');
  if (simChat && simChips && simForm && simInput && CATALOG.length) {
    const LOGO = simChat.getAttribute('data-logo') || 'assets/img/logo-mark.svg';
    const S01 = [
      '🧰 Unix Vault activated.', '', 'Hello User!', 'What are we working with?', '',
      ' 1.) Start a project        (pick plugins / skills / MCPs)',
      ' 2.) Resume last session',
      ' 3.) Browse catalog',
      ' 4.) Settings',
      ' 5.) Import setup',
      ' 6.) Export / share setup',
      ' 7.) Search plugins',
      ' 8.) Help',
      ' 9.) Update catalog',
      '10.) Close vault'
    ].join('\n');
    const S16 = [
      '⚙️  Settings',
      ' 1.) Add expansion',
      ' 2.) Edit expansion',
      ' 3.) Remove expansion',
      ' 4.) Add plugins',
      ' 5.) Remove plugins',
      ' 6.) Enable / disable plugins',
      ' 7.) API keys & tokens',
      ' 8.) Health check',
      ' 9.) View installed',
      '10.) Backup / restore / reset',
      ' b.) Back'
    ].join('\n');
    // Exact 59-word stop list from vault.py / agent.md (section 4).
    const STOP = new Set(['about', 'all', 'also', 'and', 'any', 'are', 'best', 'better', 'but', 'can', 'cool', 'for', 'from', 'good', 'had', 'has', 'have', 'here', 'how', 'into', 'its', 'just', 'like', 'make', 'makes', 'more', 'need', 'needs', 'nice', 'not', 'our', 'really', 'should', 'some', 'than', 'that', 'the', 'their', 'them', 'then', 'there', 'they', 'this', 'use', 'using', 'very', 'want', 'was', 'were', 'what', 'when', 'which', 'who', 'why', 'will', 'with', 'would', 'you', 'your']);
    const TRIGGERS = ['activate unix vault', 'activate the unix vault', 'auv', 'open unix vault', '/vault'];
    const DEFAULTS = ['taste-skill', 'superpowers', 'context7', 'playwright-mcp', 'repomix', 'planning-with-files'];
    const KEY_HINTS = ['supabase', 'notion', 'figma', 'firecrawl', 'exa', 'tavily', 'apify', 'github', 'meshy', 'context7', 'openai', 'anthropic'];
    const EXPANSIONS = [
      { name: 'AI Design Studio', ids: ['awesome-design-md', 'impeccable', 'taste-skill', 'web-design-guidelines', 'playwright-mcp'], rules: ['when a design skill is picked, also offer Playwright MCP so the result can be checked in a browser', 'prefer skill-type entries over agents for UI work'] },
      { name: 'Game & 3D Builder', ids: ['blender-mcp', 'roblox-studio', 'unreal-mcp', 'unity-mcp', 'godot-mcp', 'meshy-3d'], rules: ['ask which engine (Roblox, Unity, Unreal, Godot) before installing more than one engine MCP', 'include Meshy 3D only when the user needs new assets, not when editing an existing project'] }
    ];
    // Companion apps an MCP drives, plus the toolchain a command MCP needs (mirrors vault.py).
    const APPS = {
      blender: { name: 'Blender', winget: 'BlenderFoundation.Blender', why: 'drives a running Blender scene' },
      'roblox-studio': { name: 'Roblox Studio', winget: 'Roblox.RobloxStudio', why: 'edits a live Studio place' },
      unity: { name: 'Unity Hub', winget: 'Unity.UnityHub', why: 'opens Unity projects the MCP editor bridge connects to' },
      unreal: { name: 'Epic Games Launcher (Unreal Engine)', winget: 'EpicGames.EpicGamesLauncher', why: 'installs and launches Unreal Engine' },
      godot: { name: 'Godot', winget: 'GodotEngine.GodotEngine', why: 'edits the running Godot project' },
      figma: { name: 'Figma', winget: 'Figma.Figma', why: 'runs the Figma desktop app and its local console' },
      chrome: { name: 'Google Chrome', winget: 'Google.Chrome', why: 'drives a Chrome window' },
      node: { name: 'Node.js LTS', winget: 'OpenJS.NodeJS.LTS', why: 'runs npx / node MCP servers' },
      python: { name: 'Python 3.12', winget: 'Python.Python.3.12', why: 'runs uvx / python MCP servers' },
      uv: { name: 'uv', winget: 'astral-sh.uv', why: 'runs uvx MCP servers' },
      docker: { name: 'Docker Desktop', winget: 'Docker.DockerDesktop', why: 'runs Docker-based MCP servers' },
      deno: { name: 'Deno', winget: 'DenoLand.Deno', why: 'runs Deno MCP servers' },
      bun: { name: 'Bun', winget: 'Oven-sh.Bun', why: 'runs Bun MCP servers' }
    };
    const APP_HINTS = {
      'blender-mcp': ['blender'], 'roblox-studio': ['roblox-studio'], 'unity-mcp': ['unity'],
      'unreal-mcp': ['unreal'], 'godot-mcp': ['godot'], 'figma-console': ['figma'],
      'claude-in-chrome': ['chrome'], 'chrome-devtools': ['chrome']
    };
    const COMMAND_APPS = { npx: ['node'], node: ['node'], uvx: ['uv'], python: ['python'], python3: ['python'], docker: ['docker'], deno: ['deno'], bun: ['bun'] };
    function neededApps(sel) {
      const want = [];
      sel.forEach((e) => {
        const ids = (APP_HINTS[e.id] || []).slice();
        if (e.type === 'mcp') {
          const first = (e.source || '').split(/\s+/)[0];
          (COMMAND_APPS[first] || []).forEach((id) => ids.push(id));
        }
        ids.forEach((id) => { if (!want.includes(id)) want.push(id); });
      });
      return want.map((id) => APPS[id]).filter(Boolean);
    }
    function buildS41(apps) {
      const lines = ['Companion apps for this setup:'];
      apps.forEach((a) => lines.push(` - ${a.name} · ${a.why} · winget id ${a.winget}`));
      lines.push('', 'Install them now with winget? (y/n)');
      return lines.join('\n');
    }
    const byId = new Map(CATALOG.map((e) => [e.id, e]));
    let mode = 'MAIN';
    let picked = new Set();
    let view = CATALOG.slice();
    let description = '';
    let selection = [];
    let installed = [];
    let pendingApps = [];
    let busy = false;

    function stamp() {
      const d = new Date();
      const p = (n) => String(n).padStart(2, '0');
      return `${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}-${p(d.getHours())}${p(d.getMinutes())}${p(d.getSeconds())}`;
    }
    function slug(text) {
      return (text || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40) || 'session';
    }
    function entryLine(e, n, mark) {
      return `${mark ? '✅ ' : ' '}${n}.) ${e.name} · ${e.type} · ${e.description}`;
    }
    function buildS02() {
      const lines = ['What plugins / MCPs would you like to work with?', '', " 1.) ✨ AI will suggest        (describe your project, I'll pick for you)"];
      view.forEach((e, i) => lines.push(entryLine(e, i + 2, picked.has(e.id))));
      lines.push('', ' s.) Search   d.) Done   b.) Back');
      return lines.join('\n');
    }
    function buildS06() {
      const lines = ['Selected:'];
      selection.forEach((e, i) => lines.push(` ${i + 1}.) ${e.name} · ${e.type}`));
      lines.push('', " 1.) Let's start working!", ' 2.) Add more', ' 3.) Remove some', ' 4.) Custom message');
      return lines.join('\n');
    }
    function tokensOf(text) {
      const seen = [];
      for (const w of (text.toLowerCase().match(/[a-z0-9]+/g) || [])) {
        if (w.length > 2 && !STOP.has(w) && !seen.includes(w)) seen.push(w);
      }
      return seen;
    }
    function hasWord(text, w) {
      return new RegExp('\\b' + w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\b').test(text);
    }
    function nameSort(a, b) { return a.name < b.name ? -1 : a.name > b.name ? 1 : 0; }
    // Mirrors vault.py suggest(): scored/fallback initial picks, then apply_expansion_rules().
    function suggestFor(text) {
      const toks = tokensOf(text);
      const scored = [];
      CATALOG.forEach((e) => {
        const hay = `${e.name} ${e.description} ${e.type} ${e.source}`.toLowerCase();
        const hits = toks.reduce((n, w) => n + (hasWord(hay, w) ? 1 : 0), 0);
        if (hits) scored.push({ e, hits });
      });
      scored.sort((a, b) => b.hits - a.hits || nameSort(a.e, b.e));
      const initial = scored.length
        ? scored.slice(0, 6).map((s) => s.e)
        : DEFAULTS.map((id) => byId.get(id)).filter(Boolean).slice(0, 6);
      // Rule binding runs on the current picked ids, expansion by expansion (same order as the files).
      const finalPicks = initial.slice();
      const ids = new Set(finalPicks.map((e) => e.id));
      EXPANSIONS.forEach((x) => {
        if (!x.ids.some((id) => ids.has(id))) return;
        x.rules.forEach((rule) => {
          const r = rule.toLowerCase();
          CATALOG.forEach((e) => {
            if (ids.has(e.id)) return;
            // vault.py checks entry.name.lower() in rule or entry.id in rule (substring for ids).
            if (r.includes(e.name.toLowerCase()) || r.includes(e.id)) { finalPicks.push(e); ids.add(e.id); }
          });
        });
      });
      return { initial, picks: finalPicks, toks };
    }
    function buildS05(text) {
      const { picks, toks } = suggestFor(text);
      const lines = ['Based on your project, I suggest:', ''];
      // agent.md section 4 step 6: both Suggested and Selected show all picks (incl. rule-pulled extras).
      picks.forEach((e, i) => {
        const hay = `${e.name} ${e.description}`.toLowerCase();
        const why = toks.filter((w) => hasWord(hay, w));
        lines.push(` ${i + 1}.) ${e.name} · ${e.type} · ${e.description} · ${why.length ? 'matches: ' + why.slice(0, 3).join(', ') : 'popular default'}`);
      });
      // S05 always lists every rule of every expansion (up to 8), whether or not a pack was touched.
      const rules = EXPANSIONS.flatMap((x) => x.rules.map((r) => [x.name, r])).slice(0, 8);
      if (rules.length) {
        lines.push('', 'Expansion rules in effect (follow them):');
        rules.forEach(([n, r]) => lines.push(` - [${n}] ${r}`));
      }
      lines.push('', 'Selected:');
      picks.forEach((e, i) => lines.push(` ${i + 1}.) ${e.name} · ${e.type}`));
      lines.push('', " 1.) Let's start working!", ' 2.) Add more', ' 3.) Remove some', ' 4.) Custom message');
      return { text: lines.join('\n'), picks };
    }
    function needsKey(e) {
      return e.type === 'mcp' && KEY_HINTS.some((h) => e.id.includes(h));
    }
    function keyEnv(e) { return 'UNIX_VAULT_' + e.id.toUpperCase().replace(/[^A-Z0-9]/g, '_') + '_KEY'; }
    function buildS07() {
      const lines = ['📦 Installing from Unix Vault...', ''];
      let ok = 0, pending = 0;
      const added = [];
      selection.forEach((e) => {
        if (needsKey(e)) {
          pending += 1;
          lines.push(` ⏸ ${e.name} · ${e.type} · needs a key -> env var ${keyEnv(e)}`);
          added.push({ ...e, health: 'waiting', requiresKey: true, keyEnv: keyEnv(e), installedAt: new Date().toISOString() });
        } else {
          ok += 1;
          lines.push(` ✅ ${e.name} · ${e.type} · installed`);
          added.push({ ...e, health: 'ok', requiresKey: false, keyEnv: null, installedAt: new Date().toISOString() });
        }
      });
      // merge into simulated registry by id (reuse existing if already there)
      added.forEach((a) => {
        const idx = installed.findIndex((x) => x.id === a.id);
        if (idx >= 0) installed[idx] = a; else installed.push(a);
      });
      installed.sort((a, b) => a.id.localeCompare(b.id));
      lines.push('', `Health check: ${ok} ok, ${pending} pending`, `Session saved: sessions/${stamp()}-${slug(description)}.md`, '', 'What are we building first?');
      return lines.join('\n');
    }
    function markFor(health) { return health === 'ok' ? '✅' : health === 'external' ? 'ℹ️' : '⏸'; }
    function pushMsg(role, text) {
      const wrap = document.createElement('div');
      wrap.className = `msg msg--${role}`;
      const avatar = role === 'bot' ? `<span class="msg-avatar"><img src="${esc(LOGO)}" alt=""></span>` : '';
      wrap.innerHTML = `${avatar}<div class="msg-bubble"><pre>${esc(text)}</pre></div>`;
      simChat.appendChild(wrap);
      simChat.scrollTop = simChat.scrollHeight;
      return wrap;
    }
    function typingBubble() {
      const wrap = document.createElement('div');
      wrap.className = 'msg msg--bot';
      wrap.innerHTML = `<span class="msg-avatar"><img src="${esc(LOGO)}" alt=""></span><div class="msg-bubble"><span class="typing" aria-label="Unix Vault is typing"><i></i><i></i><i></i></span></div>`;
      simChat.appendChild(wrap);
      simChat.scrollTop = simChat.scrollHeight;
      return wrap;
    }
    function setChips(labels, placeholder) {
      simChips.innerHTML = '<span class="sim-hint">Reply:</span>' + (labels.length ? labels.map((l) => `<button type="button" class="chip-btn${l === 'AUV' || l === "1.) Let's start working!" ? ' chip-btn--primary' : ''}" data-chip="${esc(l)}">${esc(l)}</button>`).join('') : '<span class="sim-hint">Type below ↓</span>');
      if (placeholder) simInput.placeholder = placeholder;
    }
    async function say(text, chips, placeholder) {
      if (reduceMotion) {
        pushMsg('bot', text);
      } else {
        const t = typingBubble();
        const wait = Math.min(780, 260 + text.length * 0.6);
        await new Promise((r) => setTimeout(r, wait));
        t.remove();
        pushMsg('bot', text);
      }
      simChat.scrollTop = simChat.scrollHeight;
      setChips(chips || simChips._next || [], placeholder || simInput.placeholder);
    }
    function setMode(next) { mode = next; }

    async function respond(raw) {
      const text = raw.trim();
      const low = text.toLowerCase();
      // Global trigger: works in every state, ignores case and surrounding punctuation.
      const norm = low.replace(/^[^a-z0-9/]+/, '').replace(/[^a-z0-9]+$/, '');
      if (TRIGGERS.includes(norm)) {
        setMode('MAIN');
        picked = new Set(); view = CATALOG.slice(); selection = []; description = '';
        await say(S01, ['1', '4', '8', '10'], 'Pick 1-10 or q…');
        return;
      }
      if (mode === 'MAIN') {
        if (low === '1') {
          setMode('PICKER'); picked = new Set(); view = CATALOG.slice();
          await say(buildS02(), ['1', '2', 'd', 'b'], 'Reply with a number, s, d or b…');
        } else if (low === '2') {
          setMode('MAIN');
          await say('No sessions yet.\n\n' + S01, ['1', '4', '8', '10'], 'Pick 1-10 or q…');
        } else if (low === '3') {
          setMode('MAIN');
          const lines = [`Catalog: ${CATALOG.length} entries`, ''];
          CATALOG.forEach((e) => lines.push(` ${e.name} · ${e.type} · ${e.description}  [${e.id}]`));
          await say(lines.join('\n') + '\n\n' + S01, ['1', '4', '8', '10'], 'Pick 1-10 or q…');
        } else if (low === '4') {
          setMode('SETTINGS');
          await say(S16, ['7', '8', '9', '10', 'b'], 'Pick 1-10 or b…');
        } else if (low === '5') {
          setMode('IMPORT_PATH');
          await say('Path to file (plugins.txt, plugin list.txt, mcp.json):', [], 'Type a path, then press Enter…');
        } else if (low === '6') {
          setMode('MAIN');
          await say(`Exported: exports/unix-vault-${stamp()}.zip\n\n` + S01, ['1', '4', '8', '10'], 'Pick 1-10 or q…');
        } else if (low === '7') {
          setMode('SEARCH_MAIN');
          await say('Search:', ['browser', 'design', '3d', 'memory'], 'Search plugins…');
        } else if (low === '8') {
          setMode('MAIN');
          await say('How Unix Vault works\n\n- plugins.txt is the master catalog: id | type | name | source | what it does\n- The picker lists entries up to the listing capacity; option 1 is always "AI will suggest".\n- "Let\'s start working!" installs the selection into plugins/downloaded,\n  registers it in plugins/database and health-checks every MCP.\n- agent.md, rules.md and skill.md are injected at session start.\n- Expansions bundle plugin ids into packs (expansions/expansion database).\n- API keys are never stored in catalog or registry files: set the env var\n  shown by Settings -> 7, e.g.  setx UNIX_VAULT_GITHUB_MCP_KEY "..." (Windows).\n\n' + S01, ['1', '4', '8', '10'], 'Pick 1-10 or q…');
        } else if (low === '9') {
          setMode('MAIN');
          await say(`Catalog synced: ${CATALOG.length} entries.\nValidation: OK (${CATALOG.length} entries)\n\n` + S01, ['1', '4', '8', '10'], 'Pick 1-10 or q…');
        } else if (low === '10' || low === 'q') {
          setMode('OFF');
          await say('Vault closed.', ['AUV'], 'Say AUV to reopen the Vault…');
        } else {
          setMode('MAIN');
          await say(S01 + "\n\nI didn't get that. Reply with a number 1-10, or 'q' to quit.", ['1', '4', '8', '10'], 'Pick 1-10 or q…');
        }
        return;
      }

      if (mode === 'PICKER') {
        if (low === '1') {
          setMode('SUGGEST_PROMPT');
          await say('🤖 Please talk with other AI agents to plan your project, so I can suggest plugins accurately.\n\nDescribe your project (a long prompt is fine):', ['A dark-themed portfolio site with 3D art'], 'Describe your project…');
        } else if (low === 's') {
          setMode('PICKER_SEARCH');
          await say('Search:', ['browser', 'design', '3d', 'memory'], 'Search the catalog…');
        } else if (low === 'd') {
          if (!picked.size) {
            await say(buildS02() + '\n\nNothing selected yet.', ['1', '2', 's', 'b'], 'Pick a number, s, d or b…');
          } else {
            selection = CATALOG.filter((e) => picked.has(e.id));
            setMode('SELECTED');
            await say(buildS06(), ['1', '2', '3', '4'], 'Pick 1-4…');
          }
        } else if (low === 'b') {
          view = CATALOG.slice();
          setMode('MAIN');
          await say(S01, ['1', '4', '8', '10'], 'Pick 1-10 or q…');
        } else if (/^\d+$/.test(low)) {
          const n = parseInt(low, 10);
          if (n >= 2 && n <= view.length + 1) {
            const e = view[n - 2];
            if (picked.has(e.id)) picked.delete(e.id); else picked.add(e.id);
            await say(buildS02(), ['1', '2', 'd', 'b'], 'Pick a number, s, d or b…');
          } else {
            await say(buildS02() + '\n\nNo such number.', ['1', '2', 'd', 'b'], 'Pick a number, s, d or b…');
          }
        } else {
          await say(buildS02() + "\n\nI didn't get that. Reply with a number, or s / d / b.", ['1', '2', 'd', 'b'], 'Pick a number, s, d or b…');
        }
        return;
      }

      if (mode === 'PICKER_SEARCH') {
        const q = low;
        view = CATALOG.filter((e) => (e.name + ' ' + e.description + ' ' + e.id).toLowerCase().includes(q));
        setMode('PICKER');
        await say(buildS02() + (view.length ? '' : '\n\nNo matches.'), view.length ? ['1', '2', 'd', 'b'] : ['b', '1'], 'Pick a number, s, d or b…');
        return;
      }

      if (mode === 'SUGGEST_PROMPT') {
        description = text;
        const { text: out, picks } = buildS05(description);
        selection = picks;
        setMode('SELECTED');
        await say(out, ['1', '2', '3', '4'], 'Pick 1-4…');
        return;
      }

      if (mode === 'SELECTED') {
        if (low === '1') {
          const apps = neededApps(selection);
          if (apps.length) {
            pendingApps = apps;
            setMode('APPS_PROMPT');
            await say(buildS41(apps), ['y', 'n'], 'Reply y or n…');
          } else {
            setMode('DONE');
            await say(buildS07(), ['AUV'], 'Reply normally, or say AUV to reopen…');
          }
        } else if (low === '2') {
          picked = new Set(selection.map((e) => e.id)); view = CATALOG.slice();
          setMode('PICKER');
          await say(buildS02(), ['1', '2', 'd', 'b'], 'Pick a number, s, d or b…');
        } else if (low === '3') {
          setMode('SELECTED_REMOVE');
          await say('Remove which numbers (comma separated):', selection.map((_, i) => String(i + 1)), 'e.g. 2 or 1, 3…');
        } else if (low === '4') {
          setMode('SELECTED_CUSTOM');
          await say('Custom message:', ['add a browser testing tool'], 'Tell the Vault what to change…');
        } else {
          await say(buildS06() + '\n\nPick 1-4.', ['1', '2', '3', '4'], 'Pick 1-4…');
        }
        return;
      }

      if (mode === 'APPS_PROMPT') {
        // y or n both continue to the install in the simulator; nothing is executed or written.
        pendingApps = [];
        setMode('DONE');
        await say(buildS07(), ['AUV'], 'Reply normally, or say AUV to reopen…');
        return;
      }

      if (mode === 'SELECTED_REMOVE') {
        const nums = (text.match(/\d+/g) || []).map((n) => parseInt(n, 10));
        if (!nums.length) {
          await say('Remove which numbers (comma separated):', selection.map((_, i) => String(i + 1)), 'e.g. 2 or 1, 3…');
          return;
        }
        selection = selection.filter((_, i) => !nums.includes(i + 1));
        if (!selection.length) {
          picked = new Set();
          setMode('PICKER');
          await say(buildS02(), ['1', '2', 'd', 'b'], 'Pick a number, s, d or b…');
        } else {
          setMode('SELECTED');
          await say(buildS06(), ['1', '2', '3', '4'], 'Pick 1-4…');
        }
        return;
      }

      if (mode === 'SELECTED_CUSTOM') {
        description = description ? `${description}, ${text}` : text;
        const { text: out, picks } = buildS05(description);
        selection = picks;
        setMode('SELECTED');
        await say('Re-suggested from your message.\n\n' + out, ['1', '2', '3', '4'], 'Pick 1-4…');
        return;
      }

      if (mode === 'SETTINGS') {
        if (low === 'b') {
          setMode('MAIN');
          await say(S01, ['1', '4', '8', '10'], 'Pick 1-10 or q…');
        } else if (low === '7') {
          const withKeys = installed.filter((e) => e.requiresKey);
          let out;
          if (!withKeys.length) out = 'No plugin needs a key right now.';
          else out = withKeys.map((e) => ` ${e.name} · setx ${e.keyEnv} "<your-key-here>"`).join('\n') + '\n\nKeys live in environment variables, never in catalog or registry files.';
          await say(out + '\n\n' + S16, ['7', '8', '9', '10', 'b'], 'Pick 1-10 or b…');
        } else if (low === '8') {
          let out;
          if (!installed.length) out = 'Nothing installed yet.';
          else out = installed.map((e) => ` ${markFor(e.health)} ${e.name} · ${e.health}`).join('\n');
          await say(out + '\n\n' + S16, ['7', '8', '9', '10', 'b'], 'Pick 1-10 or b…');
        } else if (low === '9') {
          let out;
          if (!installed.length) out = 'Nothing installed yet.';
          else out = installed.map((e) => ` ${markFor(e.health)} ${e.name} · ${e.type} · ${e.enabled === false ? 'off' : 'on'} · ${e.installedAt}`).join('\n');
          await say(out + '\n\n' + S16, ['7', '8', '9', '10', 'b'], 'Pick 1-10 or b…');
        } else if (low === '10') {
          setMode('BACKUP');
          await say(' 1.) Backup  2.) Restore latest  3.) Reset', ['1', '2', '3'], 'Pick 1-3…');
        } else {
          await say(S16 + '\n\nPick 1-10 or b.', ['7', '8', '9', '10', 'b'], 'Pick 1-10 or b…');
        }
        return;
      }

      if (mode === 'BACKUP') {
        if (low === '1') {
          await say(`Backup: backups/unix-vault-${stamp()}.zip\n\n` + S16, ['7', '8', '9', '10', 'b'], 'Pick 1-10 or b…');
          setMode('SETTINGS');
        } else if (low === '2') {
          await say('No backups.\n\n' + S16, ['7', '8', '9', '10', 'b'], 'Pick 1-10 or b…');
          setMode('SETTINGS');
        } else if (low === '3') {
          setMode('RESET_CONFIRM');
          await say('Type RESET to delete downloaded plugins, registry and cache:', ['RESET'], 'Type RESET to confirm…');
        } else {
          await say(' 1.) Backup  2.) Restore latest  3.) Reset\n\nPick 1-3.', ['1', '2', '3'], 'Pick 1-3…');
        }
        return;
      }

      if (mode === 'RESET_CONFIRM') {
        if (text === 'RESET') {
          installed = [];
          setMode('SETTINGS');
          await say('Reset done.\n\n' + S16, ['7', '8', '9', '10', 'b'], 'Pick 1-10 or b…');
        } else {
          setMode('SETTINGS');
          await say('Cancelled.\n\n' + S16, ['7', '8', '9', '10', 'b'], 'Pick 1-10 or b…');
        }
        return;
      }

      if (mode === 'IMPORT_PATH') {
        setMode('MAIN');
        await say('File not found.\n\n' + S01, ['1', '4', '8', '10'], 'Pick 1-10 or q…');
        return;
      }

      if (mode === 'SEARCH_MAIN') {
        const hits = CATALOG.filter((e) => (e.name + e.description + e.id + e.type).toLowerCase().includes(low));
        setMode('MAIN');
        let out;
        if (!hits.length) out = 'No matches.';
        else out = hits.map((e) => ` ${e.name} · ${e.type} · ${e.description}  [${e.id}]`).join('\n');
        await say(out + '\n\n' + S01, ['1', '4', '8', '10'], 'Pick 1-10 or q…');
        return;
      }

      // DONE / OFF — normal assistant conversation until the trigger
      if (low === 'auv' || low === 'activate unix vault' || low === 'open unix vault' || low === '/vault') {
        setMode('MAIN');
        await say(S01, ['1', '4', '8', '10'], 'Pick 1-10 or q…');
        return;
      }
      setMode('OFF');
      await say(`Got it — I'll keep that in mind while we work on "${(description || 'your project').slice(0, 60)}". Say AUV whenever you want the Vault back.`, ['AUV'], 'Say AUV to reopen the Vault…');
    }

    async function submit(text) {
      if (busy) return;
      const clean = text.trim();
      if (!clean) return;
      busy = true;
      simInput.value = '';
      simForm.classList.add('is-busy');
      pushMsg('user', clean);
      setChips([], simInput.placeholder);
      try {
        await respond(clean);
      } catch (err) {
        pushMsg('bot', 'The simulator hit an unexpected error. Reload the page to restart.');
        console.error(err);
      }
      busy = false;
      simForm.classList.remove('is-busy');
    }

    simForm.addEventListener('submit', (e) => { e.preventDefault(); submit(simInput.value); });
    simChips.addEventListener('click', (e) => {
      const chip = e.target.closest('[data-chip]');
      if (chip) submit(chip.getAttribute('data-chip'));
    });

    // boot
    pushMsg('user', 'AUV');
    say(S01, ['1', '4', '8', '10'], 'Pick 1-10 or q…');
  }

  /* ------------------------------------------------------------------ *
   * Copy install command on landing / cta
   * ------------------------------------------------------------------ */
  $$('[data-copy-repo]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      await copyText('git clone https://github.com/larppear67-alt/Unix-Vault.git');
      const original = btn.textContent;
      btn.textContent = 'Copied ✓';
      setTimeout(() => { btn.textContent = original; }, 1600);
    });
  });

  /* ------------------------------------------------------------------ *
   * Docs: active TOC highlight + code language hints (lightweight)
   * ------------------------------------------------------------------ */
  const tocLinks = $$('.doc-toc a[href^="#"]');
  if (tocLinks.length && 'IntersectionObserver' in window) {
    const headings = tocLinks.map((a) => document.getElementById(a.getAttribute('href').slice(1))).filter(Boolean);
    const map = new Map();
    tocLinks.forEach((a) => { const h = document.getElementById(a.getAttribute('href').slice(1)); if (h) map.set(h, a); });
    const to = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          tocLinks.forEach((a) => a.classList.remove('active'));
          const link = map.get(entry.target);
          if (link) link.classList.add('active');
        }
      });
    }, { rootMargin: '-110px 0px -70% 0px', threshold: 0 });
    headings.forEach((h) => to.observe(h));
  }

  /* ------------------------------------------------------------------ *
   * Docs / Learn mobile nav: close on selection
   * ------------------------------------------------------------------ */
  $$('.mobile-nav a').forEach((a) => a.addEventListener('click', () => {
    const d = a.closest('details'); if (d) d.open = false;
  }));

  /* ------------------------------------------------------------------ *
   * Course progress (localStorage unix-vault-course-v1), plan accordions
   * and lesson search. Shared by learn/index.html and module pages.
   * ------------------------------------------------------------------ */
  (function courseProgress() {
    const KEY = 'unix-vault-course-v1';
    const TOTAL = 100;
    const hasCourse = $('[data-plan-group], .lesson-article, [data-module-bar], [data-module-count]');
    if (!hasCourse) return;

    const modOf = (n) => Math.ceil(n / 10);
    let done = {};

    function load() {
      try {
        const raw = localStorage.getItem(KEY);
        if (!raw) return {};
        const parsed = JSON.parse(raw);
        if (Array.isArray(parsed)) {
          const map = {};
          parsed.forEach((n) => { if (+n >= 1 && +n <= TOTAL) map[+n] = true; });
          return map;
        }
        if (parsed && typeof parsed === 'object') {
          const src = parsed.done && typeof parsed.done === 'object' ? parsed.done : parsed;
          const map = {};
          Object.keys(src).forEach((k) => {
            const n = +k;
            if (n >= 1 && n <= TOTAL && src[k]) map[n] = true;
          });
          return map;
        }
      } catch (e) { /* private mode or corrupt JSON: start fresh */ }
      return {};
    }

    function save() {
      try { localStorage.setItem(KEY, JSON.stringify({ version: 1, done })); } catch (e) { /* ignore */ }
    }

    function moduleCount(m) {
      let c = 0;
      for (let n = (m - 1) * 10 + 1; n <= m * 10; n++) if (done[n]) c++;
      return c;
    }

    function paint() {
      const total = Object.keys(done).filter((k) => done[k]).length;

      // 1. Plan rows
      $$('.plan-lesson[data-lesson]').forEach((row) => {
        const n = +row.getAttribute('data-lesson');
        const isDone = !!done[n];
        row.classList.toggle('done', isDone);
        const num = $('.pl-num', row);
        if (num) {
          const base = String(n % 10 === 0 ? 10 : n % 10).padStart(2, '0');
          // Keep the position within the module from the markup; only add a done mark.
          num.setAttribute('aria-label', isDone ? `Lesson ${n} completed` : `Lesson ${n} not completed`);
        }
        const mark = $('.pl-done-mark', row);
        if (isDone && !mark) {
          const s = document.createElement('span');
          s.className = 'pl-done-mark';
          s.setAttribute('aria-hidden', 'true');
          s.textContent = '✓';
          row.appendChild(s);
        } else if (!isDone && mark) {
          mark.remove();
        }
      });

      // 2. Plan summary
      const planCount = $('[data-plan-count]');
      if (planCount) planCount.textContent = `${total} / ${TOTAL} lessons done`;
      const planBar = $('[data-plan-bar]');
      if (planBar) planBar.style.width = `${total}%`;

      // 3. Module cards and accordion headings
      $$('[data-module-count]').forEach((el) => {
        const c = moduleCount(+el.getAttribute('data-module-count'));
        el.textContent = `${c} / 10 complete`;
        const card = el.closest('[data-module-card]');
        if (card) card.classList.toggle('is-complete', c === 10);
      });
      $$('[data-group-count]').forEach((el) => {
        const c = moduleCount(+el.getAttribute('data-group-count'));
        el.textContent = `${c} / 10 done`;
        const group = el.closest('[data-plan-group]');
        if (group) group.classList.toggle('is-complete', c === 10);
      });

      // 4. Sidebar module bars
      $$('.side-module[data-module]').forEach((a) => {
        const m = +a.getAttribute('data-module');
        const c = moduleCount(m);
        const bar = $('.sm-bar i', a);
        if (bar) bar.style.width = `${c * 10}%`;
        a.classList.toggle('is-complete', c === 10);
      });

      // 5. Module page progress banner + jump links + TOC
      $$('[data-module-bar]').forEach((bar) => {
        bar.style.width = `${moduleCount(+bar.getAttribute('data-module-bar')) * 10}%`;
      });
      $$('[data-module-progress]').forEach((el) => {
        const c = moduleCount(+el.getAttribute('data-module-progress'));
        el.textContent = c === 10 ? '10 / 10 complete · module mastered' : `${c} / 10 complete`;
      });
      $$('.lesson-jump a').forEach((a) => {
        const n = +(a.getAttribute('href') || '').replace('#lesson-', '');
        a.classList.toggle('done', !!done[n]);
        a.setAttribute('aria-label', `Lesson ${n}${done[n] ? ', completed' : ''}`);
      });
      $$('.toc-lesson-list a').forEach((a) => {
        const n = +(a.getAttribute('href') || '').replace('#lesson-', '');
        a.classList.toggle('done', !!done[n]);
      });

      // 6. Lesson articles and done buttons
      $$('.lesson-article[data-lesson]').forEach((article) => {
        const n = +article.getAttribute('data-lesson');
        const isDone = !!done[n];
        article.classList.toggle('is-done', isDone);
        const btn = $('.done-btn', article);
        if (btn) {
          btn.setAttribute('aria-pressed', String(isDone));
          const label = $('span', btn);
          if (label) label.textContent = isDone ? 'Done ✓' : 'Mark done';
          btn.setAttribute('aria-label', isDone ? `Lesson ${n} completed. Click to mark not done.` : `Mark lesson ${n} done`);
        }
      });

      // Search note if a query is active
      const search = $('#plan-search');
      if (search) updateFilter(search.value);
    }

    function setDone(n, isDone) {
      if (isDone) done[n] = true; else delete done[n];
      save();
      paint();
    }

    // Done buttons on module pages
    $$('.done-btn[data-done]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const n = +btn.getAttribute('data-done');
        setDone(n, !done[n]);
      });
    });

    // Plan accordions
    $$('.plan-group').forEach((group) => {
      const head = $('.plan-group-head', group);
      if (!head) return;
      head.addEventListener('click', () => {
        const open = !group.classList.contains('is-open');
        group.classList.toggle('is-open', open);
        head.setAttribute('aria-expanded', String(open));
      });
    });

    // Plan search
    const search = $('#plan-search');
    const note = $('#plan-note');
    const planGroups = $$('.plan-group');
    const planOpenBeforeSearch = new Map();

    function clearSearch() {
      planGroups.forEach((group) => {
        const head = $('.plan-group-head', group);
        group.hidden = false;
        $$('.plan-lesson[data-lesson]', group).forEach((row) => { row.hidden = false; });
        const wasOpen = planOpenBeforeSearch.get(group);
        if (wasOpen !== undefined) {
          group.classList.toggle('is-open', wasOpen);
          if (head) head.setAttribute('aria-expanded', String(wasOpen));
        }
      });
      planOpenBeforeSearch.clear();
      if (note) note.textContent = '10 modules · 100 lessons · progress saved locally';
    }

    function updateFilter(raw) {
      if (!search) return;
      const q = (raw || '').trim().toLowerCase();
      const terms = q.split(/\s+/).filter(Boolean);
      if (!terms.length) {
        if (note) note.textContent = '10 modules · 100 lessons · progress saved locally';
        return;
      }
      let shown = 0;
      let visibleGroups = 0;
      planGroups.forEach((group) => {
        const head = $('.plan-group-head', group);
        let visibleInGroup = 0;
        $$('.plan-lesson[data-lesson]', group).forEach((row) => {
          const hay = row.textContent.toLowerCase();
          const match = terms.every((t) => hay.includes(t));
          row.hidden = !match;
          if (match) visibleInGroup++;
        });
        group.hidden = visibleInGroup === 0;
        const open = visibleInGroup > 0;
        group.classList.toggle('is-open', open);
        if (head) head.setAttribute('aria-expanded', String(open));
        if (visibleInGroup) visibleGroups++;
        shown += visibleInGroup;
      });
      if (note) {
        note.textContent = shown
          ? `${shown} matching lesson${shown === 1 ? '' : 's'} across ${visibleGroups} module${visibleGroups === 1 ? '' : 's'}`
          : 'No lessons match that search — try “keys”, “expansion” or “API”';
      }
    }

    if (search) {
      search.addEventListener('input', () => {
        const q = search.value.trim();
        if (q && !planOpenBeforeSearch.size) {
          // Snapshot which groups were open before the first search keystroke.
          planGroups.forEach((g) => planOpenBeforeSearch.set(g, g.classList.contains('is-open')));
        }
        if (q) updateFilter(search.value);
        else clearSearch();
      });
    }

    // Reset button on the plan page
    const resetBtn = $('#plan-reset');
    if (resetBtn) {
      resetBtn.addEventListener('click', () => {
        if (!Object.keys(done).length) return;
        if (window.confirm('Clear all completed lessons in this browser?')) {
          done = {};
          save();
          paint();
        }
      });
    }

    // Keep multiple open tabs in step
    window.addEventListener('storage', (e) => {
      if (e.key === KEY) { done = load(); paint(); }
    });

    done = load();
    paint();
  })();

  // Quick jump redirect for old in-page FAQ questions etc. handled natively.
})();
