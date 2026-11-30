/* Tool blotter wiring: rail, table, search, sort, detail sheet. */
(function () {
  'use strict';

  var TOOLS = window.REVIT_TOOLS || [];
  var GROUPS = window.REVIT_GROUPS || [];
  var MODEL = window.ConsoleModel;

  var ICON_ARROW = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M6 2v8M2.5 6.5 6 10l3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>';
  var ICON_CLOSE = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2 2l8 8M10 2l-8 8" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>';

  var state = { group: 'All', query: '', sortKey: 'n', sortDir: 'asc', selected: null };
  var el = {};

  function cacheDom() {
    el.rail = document.getElementById('railList');
    el.rows = document.getElementById('rows');
    el.search = document.getElementById('q');
    el.shown = document.getElementById('shown');
    el.readN = document.getElementById('readN');
    el.detail = document.getElementById('detail');
    el.scrim = document.getElementById('scrim');
    el.headers = Array.prototype.slice.call(document.querySelectorAll('.tbl thead th[data-key]'));
  }

  function renderRail() {
    var counts = MODEL.groupCounts(TOOLS);
    var names = ['All'].concat(GROUPS);
    el.rail.innerHTML = names.map(function (name) {
      var pressed = state.group === name ? 'true' : 'false';
      return '<button class="rail__btn" type="button" data-group="' + name + '" aria-pressed="' + pressed + '">' +
        '<span>' + name + '</span><span class="rail__count">' + (counts[name] || 0) + '</span></button>';
    }).join('');
  }

  function currentRows() {
    var filtered = MODEL.filterTools(TOOLS, state.group, state.query);
    return MODEL.sortTools(filtered, state.sortKey, state.sortDir);
  }

  function renderRows() {
    var rows = currentRows();
    el.shown.textContent = rows.length;
    el.readN.textContent = rows.filter(function (t) { return t.s === 'READ'; }).length;

    if (!rows.length) {
      var emptyRow = document.createElement('tr');
      var emptyCell = document.createElement('td');
      var emptyBox = document.createElement('div');
      var emptyTitle = document.createElement('div');
      var emptyText = document.createElement('div');

      emptyCell.colSpan = 5;
      emptyBox.className = 'empty';
      emptyTitle.className = 'empty__title';
      emptyTitle.textContent = 'Nulla pariatur';
      emptyText.className = 'empty__text';
      emptyText.textContent = state.query
        ? 'NO SYMBOL MATCHES "' + state.query + '". CLEAR THE FILTER OR PICK ANOTHER BOOK.'
        : 'NO SYMBOL IN THIS BOOK.';

      emptyBox.appendChild(emptyTitle);
      emptyBox.appendChild(emptyText);
      emptyCell.appendChild(emptyBox);
      emptyRow.appendChild(emptyCell);
      el.rows.innerHTML = '';
      el.rows.appendChild(emptyRow);
      return;
    }

    el.rows.innerHTML = rows.map(function (tool) {
      var selected = state.selected === tool.n ? 'true' : 'false';
      return '<tr tabindex="0" role="button" data-name="' + tool.n + '" aria-selected="' + selected + '">' +
        '<td class="c-sym">' + tool.n + '</td>' +
        '<td class="c-group">' + tool.g + '</td>' +
        '<td class="c-method">' + tool.s + '</td>' +
        '<td class="c-ep col-method">' + tool.m + '</td>' +
        '<td><span class="badge' + (tool.d ? '' : ' badge--dim') + '"><i></i>' + (tool.d ? 'YES' : 'NO') + '</span></td>' +
        '</tr>';
    }).join('');
  }

  function findTool(name) {
    return TOOLS.filter(function (t) { return t.n === name; })[0];
  }

  function renderDetail(tool) {
    if (!tool) {
      el.detail.innerHTML =
        '<div class="detail__head"><div class="detail__top"><div class="detail__sym">NO SYMBOL</div>' +
        '<button class="detail__close" type="button" data-close aria-label="Close">' + ICON_CLOSE + '</button></div>' +
        '<div class="eyebrow">BLOTTER IDLE</div></div>' +
        '<div class="empty"><div class="empty__title">Select a symbol</div>' +
        '<div class="empty__text">Pick a row to see its module, scope and the exact MCP call.</div></div>';
      return;
    }

    el.detail.innerHTML =
      '<div class="detail__head">' +
        '<div class="detail__top"><div class="detail__sym">' + tool.n + '</div>' +
        '<button class="detail__close" type="button" data-close aria-label="Close">' + ICON_CLOSE + '</button></div>' +
        '<div class="eyebrow">' + tool.g + ' · ' + tool.s + ' · ' + (tool.d ? 'DOCUMENTED' : 'UNDOCUMENTED') + '</div>' +
      '</div>' +
      '<div class="detail__body">' +
        '<p class="detail__desc">' + tool.t + '</p>' +
        '<dl class="kv">' +
          '<dt>Module</dt><dd>tools/' + tool.m + '</dd>' +
          '<dt>Scope</dt><dd>' + tool.s + '</dd>' +
          '<dt>Book</dt><dd>' + tool.g + '</dd>' +
          '<dt>README</dt><dd>' + (tool.d ? 'listed' : 'not listed') + '</dd>' +
          '<dt>Transport</dt><dd>stdio · sse · streamable-http</dd>' +
        '</dl>' +
        '<div>' +
          '<div class="detail__label" style="margin-bottom:8px">MCP call</div>' +
          '<div class="code" data-call></div>' +
        '</div>' +
        '<div class="detail__actions">' +
          '<button class="btn btn--block" type="button" data-copy>Copy call</button>' +
          '<a class="btn btn--ghost btn--block" href="index.html#install">Install steps</a>' +
        '</div>' +
          '</div>';

    el.detail.querySelector('[data-call]').textContent = MODEL.mcpCall(tool);
  }

  function select(name) {
    state.selected = name;
    renderRows();
    renderDetail(findTool(name));
    el.detail.dataset.open = 'true';
    el.scrim.dataset.open = 'true';
  }

  function closeSheet() {
    el.detail.dataset.open = 'false';
    el.scrim.dataset.open = 'false';
  }

  function bindEvents() {
    el.rail.addEventListener('click', function (event) {
      var btn = event.target.closest('[data-group]');
      if (!btn) return;
      state.group = btn.dataset.group;
      renderRail();
      renderRows();
    });

    el.search.addEventListener('input', function () {
      state.query = el.search.value.trim();
      renderRows();
    });

    el.rows.addEventListener('click', function (event) {
      var row = event.target.closest('tr[data-name]');
      if (row) select(row.dataset.name);
    });

    el.rows.addEventListener('keydown', function (event) {
      var row = event.target.closest('tr[data-name]');
      if (!row) return;
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        select(row.dataset.name);
      }
    });

    el.headers.forEach(function (th) {
      th.querySelector('button').addEventListener('click', function () {
        var key = th.dataset.key;
        state.sortDir = state.sortKey === key && state.sortDir === 'asc' ? 'desc' : 'asc';
        state.sortKey = key;
        el.headers.forEach(function (other) { other.removeAttribute('aria-sort'); });
        th.setAttribute('aria-sort', state.sortDir === 'asc' ? 'ascending' : 'descending');
        var svg = th.querySelector('svg');
        if (svg) svg.style.transform = state.sortDir === 'asc' ? 'rotate(180deg)' : 'none';
        renderRows();
      });
    });

    el.detail.addEventListener('click', function (event) {
      if (event.target.closest('[data-close]')) { closeSheet(); return; }
      if (event.target.closest('[data-copy]')) {
        var tool = findTool(state.selected);
        if (tool && navigator.clipboard) {
          navigator.clipboard.writeText(MODEL.mcpCall(tool));
          event.target.closest('[data-copy]').textContent = 'Copied';
        }
      }
    });

    el.scrim.addEventListener('click', closeSheet);

    document.addEventListener('keydown', function (event) {
      if (event.key === '/' && document.activeElement !== el.search) {
        event.preventDefault();
        el.search.focus();
      }
      if (event.key === 'Escape') closeSheet();
    });
  }

  cacheDom();
  renderRail();
  renderRows();
  renderDetail(null);
  if (el.headers[0]) el.headers[0].setAttribute('aria-sort', 'ascending');
  bindEvents();
})();
