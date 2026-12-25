/* Unix Vault: menu, picker, suggester, installer and settings. */
(function () {
  const $ = (sel, root) => (root || document).querySelector(sel);
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));
  const api = window.UNI.api;
  const toast = window.UNI.toast;
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g,
    c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  const S = {
    catalog: [], installed: [], expansions: {}, expansionDetails: [], rules: [],
    listingLimit: 100, session: null, context: '',
    selected: new Set(), suggestions: [], page: 0, per: 10, query: '',
    description: '',
  };

  function show(id) {
    $$('[data-view]').forEach(v => { v.hidden = v.id !== id; });
  }

  function guard(fn) {
    return async (...args) => {
      try { await fn(...args); } catch (err) { toast(err.message || String(err), 'bad'); }
    };
  }

  function tone(health) {
    return { ok: 'ok', waiting: 'warn', external: 'acc', failed: 'bad' }[health] || '';
  }

  /* ------------------------------------------------------------- state */
  const loadState = guard(async () => {
    const st = await api('/api/vault/state');
    S.installed = st.installed || [];
    S.expansions = st.expansions || {};
    S.expansionDetails = st.expansion_details || [];
    S.rules = st.rules || [];
    S.listingLimit = st.listing_limit || 100;
    S.session = st.session;
    $('#v-stat-catalog').textContent = st.catalog;
    $('#v-stat-installed').textContent = S.installed.length;
    $('#v-stat-skill').textContent = (st.types && st.types.skill) || 0;
    $('#v-stat-mcp').textContent = (st.types && st.types.mcp) || 0;
    $('#v-stat-limit').textContent = S.listingLimit;
    $('#v-limit').textContent = 'listing capacity ' + S.listingLimit
      + ' · ' + S.rules.length + ' expansion rules';
    $('#v-catalog-label').textContent = st.catalog + ' entries';
    $('#v-session-label').textContent = st.session ? st.session.name : 'none yet';
    renderExpansions();
    renderRules();
  });

  const loadCatalog = guard(async () => {
    S.catalog = await api('/api/vault/catalog');
  });

  function renderExpansions() {
    $('#v-expansions').innerHTML = S.expansionDetails.length
      ? S.expansionDetails.map(x => `<div class="vrow">
          <span class="vname">${esc(x.name)}</span>
          <span class="badge mini">+${x.capacity}</span>
          <span class="vdesc">${x.ids.length} ids${x.rules.length ? ' · ' + x.rules.length + ' rules' : ''}</span>
        </div>`).join('')
      : '<div class="vempty">No expansions yet.</div>';
  }

  function renderRules() {
    $('#v-rules').innerHTML = S.rules.length
      ? S.rules.map(r => `<div class="vrow">
          <span class="badge mini">${esc(r.expansion)}</span>
          <span class="vdesc">${esc(r.rule)}</span>
        </div>`).join('')
      : '<div class="vempty">No rules yet.</div>';
  }

  /* ------------------------------------------------------------ picker */
  function filtered() {
    const q = S.query.toLowerCase();
    if (!q) return S.catalog;
    return S.catalog.filter(e =>
      (e.name + ' ' + e.description + ' ' + e.id + ' ' + e.type).toLowerCase().includes(q));
  }

  function renderPicker() {
    const list = filtered();
    const pages = Math.max(1, Math.ceil(list.length / S.per));
    S.page = Math.min(S.page, pages - 1);
    const chunk = list.slice(S.page * S.per, (S.page + 1) * S.per);
    $('#v-list').innerHTML = chunk.map((e, i) => {
      const n = String(2 + S.page * S.per + i).padStart(2, '0');
      const on = S.selected.has(e.id);
      return `<button class="vrow ${on ? 'on' : ''}" data-id="${esc(e.id)}" role="option" aria-selected="${on}">
        <span class="vnum">${n}</span>
        <span class="vname">${esc(e.name)}</span>
        <span class="badge mini">${esc(e.type)}</span>
        <span class="vdesc">${esc(e.description)}</span>
      </button>`;
    }).join('') || '<div class="vempty">No matches.</div>';
    $('#v-sel-count').textContent = S.selected.size + ' selected';
    $('#v-next').disabled = S.page >= pages - 1;
    $('#v-prev').disabled = S.page === 0;
  }

  function openPicker() {
    S.page = 0;
    renderPicker();
    show('v-picker');
  }

  $('#v-list').addEventListener('click', ev => {
    const row = ev.target.closest('.vrow[data-id]');
    if (!row) return;
    const id = row.dataset.id;
    if (S.selected.has(id)) S.selected.delete(id); else S.selected.add(id);
    renderPicker();
  });
  $('#v-search').addEventListener('input', ev => { S.query = ev.target.value; S.page = 0; renderPicker(); });
  $('#v-prev').addEventListener('click', () => { S.page -= 1; renderPicker(); });
  $('#v-next').addEventListener('click', () => { S.page += 1; renderPicker(); });
  $('#v-back').addEventListener('click', () => show('v-main'));
  $('#v-done').addEventListener('click', () => {
    if (!S.selected.size) return toast('Nothing selected yet');
    renderConfirm([...S.selected].map(id => S.catalog.find(e => e.id === id)).filter(Boolean));
    show('v-confirm');
  });
  $('#v-ai-btn').addEventListener('click', () => show('v-suggest'));
  $('#v-suggest-back').addEventListener('click', () => show('v-picker'));

  /* ----------------------------------------------------------- suggest */
  $('#v-suggest-go').addEventListener('click', guard(async () => {
    const desc = $('#v-desc').value.trim();
    if (!desc) return toast('Describe your project first');
    S.description = desc;
    const picks = await api('/api/vault/suggest', { method: 'POST', body: { description: desc } });
    S.suggestions = picks;
    S.selected = new Set(picks.map(p => p.id));
    renderConfirm(picks);
    show('v-confirm');
  }));

  function renderConfirm(list) {
    S.suggestions = list;
    $('#v-suggest-list').innerHTML = list.map(e => `<div class="vrow" data-id="${esc(e.id)}">
      <span class="vname">${esc(e.name)}</span>
      <span class="badge mini">${esc(e.type)}</span>
      <span class="vdesc">${esc(e.why || e.description)}</span>
      <button class="btn ghost sm vdrop" data-drop="${esc(e.id)}" title="Remove">Remove</button>
    </div>`).join('') || '<div class="vempty">No suggestions - try the full picker.</div>';
  }

  $('#v-suggest-list').addEventListener('click', ev => {
    const btn = ev.target.closest('[data-drop]');
    if (!btn) return;
    S.selected.delete(btn.dataset.drop);
    renderConfirm(S.suggestions.filter(e => e.id !== btn.dataset.drop));
  });
  $('#v-more').addEventListener('click', openPicker);
  $('#v-less').addEventListener('click', () => toast('Use Remove on a row, or open the picker to deselect'));
  $('#v-custom').addEventListener('click', guard(async () => {
    const msg = window.prompt('Custom message');
    if (!msg) return;
    S.description = (S.description + ' ' + msg).trim();
    const picks = await api('/api/vault/suggest', { method: 'POST', body: { description: S.description } });
    S.suggestions = picks;
    S.selected = new Set(picks.map(p => p.id));
    renderConfirm(picks);
    toast('Re-suggested from your message');
  }));

  /* ----------------------------------------------------------- install */
  const install = guard(async () => {
    const ids = [...S.selected];
    if (!ids.length) return toast('Nothing selected');
    show('v-install');
    $('#v-results').innerHTML = '<div class="vrow"><span class="vdesc">Installing...</span></div>';
    let appResults = [];
    const check = await api('/api/vault/apps', { method: 'POST', body: { ids, install: false } });
    if (check.needed && check.needed.length) {
      const list = check.needed.map(a => `${a.name} (${a.why})`).join('\n');
      if (window.confirm(`This setup can use these companion apps that are not installed yet:\n\n${list}\n\nInstall them now with winget?`)) {
        $('#v-results').innerHTML = '<div class="vrow"><span class="vdesc">Installing companion apps...</span></div>';
        const applied = await api('/api/vault/apps', { method: 'POST', body: { ids, install: true } });
        appResults = applied.results || [];
      }
    }
    const out = await api('/api/vault/install', {
      method: 'POST', body: { ids, description: S.description },
    });
    S.context = out.context || '';
    const appRows = appResults.map(a => `<div class="vrow">
      <span class="vname">${esc(a.name)}</span>
      <span class="badge ${a.ok ? 'ok' : 'bad'} mini">${a.ok ? 'app installed' : 'app skipped'}</span>
      <span class="vdesc">${esc(a.detail || '')} &middot; winget ${esc(a.winget)}</span>
    </div>`).join('');
    $('#v-results').innerHTML = appRows + out.results.map(r => `<div class="vrow">
      <span class="vname">${esc(r.name)}</span>
      <span class="badge ${tone(r.health)} mini">${esc(r.status)}</span>
      <span class="vdesc">${esc(r.detail || '')}${r.prepDetail && r.prepDetail !== 'nothing to prepare' ? ' - deps: ' + esc(r.prepDetail) : ''}${r.requiresKey ? ' - key: ' + esc(r.keyEnv) : ''}</span>
    </div>`).join('');
    const ok = out.results.filter(r => r.health === 'ok' || r.health === 'external').length;
    $('#v-install-sum').textContent = ok + ' ok, ' + (out.results.length - ok) + ' pending';
    if (out.session) toast('Session saved: ' + out.session);
    await loadState();
  });
  $('#v-start').addEventListener('click', install);
  $('#v-install-back').addEventListener('click', () => { show('v-main'); S.selected = new Set(); });

  /* ------------------------------------------------------------ browse */
  function renderBrowse() {
    $('#v-browse-list').innerHTML = S.catalog.map(e => `<div class="vrow">
      <span class="vname">${esc(e.name)}</span>
      <span class="badge mini">${esc(e.type)}</span>
      <span class="vdesc">${esc(e.description)}</span>
      <span class="vnum" title="${esc(e.source)}">${esc(e.id)}</span>
    </div>`).join('');
    $('#v-browse-count').textContent = S.catalog.length + ' entries';
  }
  $$('[data-back]').forEach(b => b.addEventListener('click', () => show('v-main')));

  /* ---------------------------------------------------------- settings */
  function panel(html) {
    $('#v-settings-panel').innerHTML = html;
  }

  function installedRows() {
    if (!S.installed.length) return '<div class="vempty">Nothing installed yet.</div>';
    return S.installed.map(m => `<div class="vrow">
      <span class="vname">${esc(m.name)}</span>
      <span class="badge ${tone(m.health)} mini">${esc(m.health)}</span>
      <span class="badge mini">${esc(m.type)}</span>
      <span class="vdesc">${esc(m.id)}</span>
    </div>`).join('');
  }

  $('#v-settings').addEventListener('click', guard(async ev => {
    const btn = ev.target.closest('.vopt[data-set]');
    if (!btn) return;
    const act = btn.dataset.set;
    if (act === 'back') { panel(''); return show('v-main'); }
    if (act === 'expansion-add') {
      panel(`<label class="f"><span>Expansion name</span><input id="v-exp-name" placeholder="ai-design-studio"></label>
        <label class="f"><span>Plugin ids (comma separated)</span><input id="v-exp-ids" placeholder="taste-skill, playwright-mcp"></label>
        <label class="f"><span>Capacity (extra listing slots)</span><input id="v-exp-cap" type="number" min="0" value="100"></label>
        <label class="f"><span>Rules (one per line, the AI must follow them)</span>
          <textarea id="v-exp-rules" rows="3" placeholder="when a design skill is picked, also offer Playwright MCP"></textarea></label>
        <button class="btn primary sm" id="v-exp-save">Save expansion</button>`);
      $('#v-exp-save').addEventListener('click', guard(async () => {
        const name = $('#v-exp-name').value.trim();
        const ids = $('#v-exp-ids').value.split(',').map(s => s.trim()).filter(Boolean);
        const capacity = Number($('#v-exp-cap').value) || 0;
        const rules = $('#v-exp-rules').value.split('\n').map(s => s.trim()).filter(Boolean);
        await api('/api/vault/expansion', { method: 'POST', body: { name, ids, capacity, rules } });
        toast('Expansion saved');
        await loadState();
      }));
    } else if (act === 'expansion-remove') {
      panel(S.expansionDetails.map(x => `<div class="vrow"><span class="vname">${esc(x.name)}</span>
        <span class="badge mini">+${x.capacity}</span>
        <span class="vdesc">${x.ids.length} ids</span>
        <button class="btn ghost sm" data-exp-del="${esc(x.file)}">Remove</button></div>`).join('')
        || '<div class="vempty">No expansions.</div>');
    } else if (act === 'plugin-add') {
      panel(`<label class="f"><span>id</span><input id="v-p-id" placeholder="my-plugin"></label>
        <label class="f"><span>type</span><select id="v-p-type"><option>skill</option><option>mcp</option><option>plugin</option><option>agent</option></select></label>
        <label class="f"><span>name</span><input id="v-p-name" placeholder="My Plugin"></label>
        <label class="f"><span>source</span><input id="v-p-src" placeholder="github.com/owner/repo or npx pkg"></label>
        <label class="f"><span>what it does</span><input id="v-p-desc"></label>
        <button class="btn primary sm" id="v-p-save">Add to catalog</button>`);
      $('#v-p-save').addEventListener('click', guard(async () => {
        await api('/api/vault/catalog', { method: 'POST', body: {
          id: $('#v-p-id').value.trim(), type: $('#v-p-type').value,
          name: $('#v-p-name').value.trim(), source: $('#v-p-src').value.trim(),
          description: $('#v-p-desc').value.trim(),
        } });
        toast('Plugin added');
        await loadCatalog(); await loadState();
      }));
    } else if (act === 'plugin-remove') {
      panel(`<label class="f"><span>id</span><input id="v-rm-id"></label>
        <label class="f"><span>Also delete installed files</span>
          <input type="checkbox" id="v-rm-files"></label>
        <button class="btn danger sm" id="v-rm-save">Remove</button>`);
      $('#v-rm-save').addEventListener('click', guard(async () => {
        const id = $('#v-rm-id').value.trim();
        const q = $('#v-rm-files').checked ? '?installed=1' : '';
        await api('/api/vault/catalog/' + encodeURIComponent(id) + q, { method: 'DELETE' });
        toast('Removed ' + id);
        await loadCatalog(); await loadState();
      }));
    } else if (act === 'installed') {
      panel(S.installed.map(m => `<div class="vrow"><span class="vname">${esc(m.name)}</span>
        <span class="badge ${tone(m.health)} mini">${esc(m.health)}</span>
        <button class="btn ghost sm" data-toggle="${esc(m.id)}">${m.enabled ? 'Disable' : 'Enable'}</button></div>`).join('')
        || '<div class="vempty">Nothing installed yet.</div>');
    } else if (act === 'keys') {
      const need = S.installed.filter(m => m.requiresKey);
      panel(need.length ? need.map(m => `<div class="vrow"><span class="vname">${esc(m.name)}</span>
        <span class="vdesc mono">setx ${esc(m.keyEnv || 'UNIX_VAULT_KEY')} "your-key"</span></div>`).join('')
        + '<p class="hint-b">Keys live in environment variables, never in catalog or registry files.</p>'
        : '<div class="vempty">No plugin needs a key right now.</div>');
    } else if (act === 'health') {
      const metas = await api('/api/vault/health', { method: 'POST' });
      S.installed = metas;
      panel(metas.map(m => `<div class="vrow"><span class="vname">${esc(m.name)}</span>
        <span class="badge ${tone(m.health)} mini">${esc(m.health)}</span></div>`).join('')
        || '<div class="vempty">Nothing installed yet.</div>');
      await loadState();
    } else if (act === 'view') {
      panel(installedRows());
    } else if (act === 'expansion-edit') {
      panel(S.expansionDetails.map(x => `<div class="vrow">
        <span class="vname">${esc(x.name)}</span>
        <span class="badge mini">+${x.capacity}</span>
        <span class="vdesc">${x.rules.length} rules · ${x.ids.length} ids</span>
        <button class="btn ghost sm" data-exp-edit="${esc(x.file)}">Edit</button>
      </div>`).join('') || '<div class="vempty">No expansions.</div>');
    } else if (act === 'import') {
      panel(`<label class="f"><span>Paste catalog lines (id | type | name | source | what it does) or an mcp.json</span>
        <textarea id="v-import-text" rows="6" placeholder="my-mcp | mcp | My MCP | npx my-mcp | does things"></textarea></label>
        <button class="btn primary sm" id="v-import-go">Import</button>`);
      $('#v-import-go').addEventListener('click', guard(async () => {
        const out = await api('/api/vault/import', { method: 'POST', body: { text: $('#v-import-text').value } });
        toast('Imported ' + out.added + ' entries');
        await loadCatalog(); await loadState();
      }));
    } else if (act === 'backup') {
      panel(`<div class="vfoot">
        <button class="btn primary sm" data-backup="now">Backup now</button>
        <button class="btn ghost sm" data-backup="restore">Restore latest</button>
        <button class="btn danger sm" data-backup="reset">Reset installed data</button>
      </div>`);
    }
  }));

  $('#v-settings-panel').addEventListener('click', guard(async ev => {
    const edit = ev.target.closest('[data-exp-edit]');
    if (edit) {
      const info = S.expansionDetails.find(x => x.file === edit.dataset.expEdit);
      if (!info) return;
      panel(`<label class="f"><span>Display name</span><input id="v-ee-name" value="${esc(info.name)}"></label>
        <label class="f"><span>Capacity (extra listing slots)</span><input id="v-ee-cap" type="number" min="0" value="${info.capacity}"></label>
        <label class="f"><span>Ids (comma separated)</span><input id="v-ee-ids" value="${esc(info.ids.join(', '))}"></label>
        <label class="f"><span>Rules (one per line)</span><textarea id="v-ee-rules" rows="3">${esc(info.rules.join('\n'))}</textarea></label>
        <button class="btn primary sm" id="v-ee-save">Save</button>`);
      $('#v-ee-save').addEventListener('click', guard(async () => {
        await api('/api/vault/expansion/' + encodeURIComponent(info.file), { method: 'PUT', body: {
          ids: $('#v-ee-ids').value.split(',').map(s => s.trim()).filter(Boolean),
          capacity: Number($('#v-ee-cap').value) || 0,
          rules: $('#v-ee-rules').value.split('\n').map(s => s.trim()).filter(Boolean),
          description: info.description,
        } });
        toast('Expansion updated');
        await loadState();
      }));
      return;
    }
    const bk = ev.target.closest('[data-backup]');
    if (bk) {
      const kind = bk.dataset.backup;
      if (kind === 'reset') {
        if (!window.confirm('Delete downloaded plugins, registry and cache?')) return;
        await api('/api/vault/reset', { method: 'POST', body: { confirm: 'RESET' } });
        toast('Reset done');
      } else if (kind === 'restore') {
        const out = await api('/api/vault/restore', { method: 'POST' });
        toast('Restored ' + out.restored);
      } else {
        const out = await api('/api/vault/backup', { method: 'POST' });
        toast('Backup: ' + out.backup);
      }
      await loadState();
      return;
    }
    const del = ev.target.closest('[data-exp-del]');
    if (del) {
      await api('/api/vault/expansion/' + encodeURIComponent(del.dataset.expDel), { method: 'DELETE' });
      toast('Expansion removed');
      await loadState();
      panel('');
      return;
    }
    const tog = ev.target.closest('[data-toggle]');
    if (tog) {
      const meta = await api('/api/vault/toggle', { method: 'POST', body: { id: tog.dataset.toggle } });
      const idx = S.installed.findIndex(m => m.id === meta.id);
      if (idx >= 0) S.installed[idx] = meta;
      tog.textContent = meta.enabled ? 'Disable' : 'Enable';
      toast(meta.name + (meta.enabled ? ' enabled' : ' disabled'));
    }
  }));

  /* ------------------------------------------------------------ main menu */
  document.addEventListener('click', guard(async ev => {
    const btn = ev.target.closest('.vopt[data-act]');
    if (!btn) return;
    const act = btn.dataset.act;
    if (act === 'start') { if (!S.catalog.length) await loadCatalog(); S.selected = new Set(); openPicker(); }
    else if (act === 'resume') {
      if (!S.session) return toast('No session yet');
      if (!window.confirm('Continue with these plugins?\n\n' + S.session.ids.join(', '))) return;
      S.selected = new Set(S.session.ids);
      await install();
    }
    else if (act === 'browse') { if (!S.catalog.length) await loadCatalog(); renderBrowse(); show('v-browse'); }
    else if (act === 'settings') { panel(''); show('v-settings'); }
    else if (act === 'add') { show('v-settings'); $('[data-set="plugin-add"]').click(); }
    else if (act === 'export') {
      const out = await api('/api/vault/backup', { method: 'POST' });
      toast('Exported: ' + out.backup);
    }
    else if (act === 'search') { if (!S.catalog.length) await loadCatalog(); openPicker(); $('#v-search').focus(); }
    else if (act === 'help') show('v-help');
    else if (act === 'refresh') { await loadCatalog(); await loadState(); toast('Catalog reloaded'); }
    else if (act === 'close') { window.location.href = '/'; }
  }));

  /* ---------------------------------------------------------------- boot */
  $('#v-copy-context').addEventListener('click', async () => {
    if (!S.context) return toast('Run an install first');
    try {
      await navigator.clipboard.writeText(S.context);
      toast('Session context copied');
    } catch (e) {
      toast('Clipboard blocked by the browser');
    }
  });

  (async function boot() {
    await loadCatalog();
    await loadState();
  })();
})();
