/* Catalogue filter and search. No dependencies, no framework.
   One chip at a time, plus a name search. A card is shown when it matches
   the chip AND the search, so every EA stays reachable by every tag it
   carries (platform, family, market). */
(function () {
  var chips = Array.prototype.slice.call(document.querySelectorAll('.chip'));
  var cards = Array.prototype.slice.call(document.querySelectorAll('.card'));
  var search = document.getElementById('ea-search');
  var empty = document.getElementById('ea-empty');
  var picks = document.getElementById('picks');
  var families = Array.prototype.slice.call(document.querySelectorAll('.family'));
  // the line of totals under the page title describes the whole catalogue:
  // 28 for MT4, 7 for MT5. With a filter or a search running it would sit above
  // a list of four and claim 28, so it steps aside while one is active.
  var stats = document.querySelector('.page-head .stats');
  var state = { kind: 'all', value: 'all', q: '' };

  function matches(card) {
    if (state.kind === 'platform' && card.dataset.platform !== state.value) return false;
    if (state.kind === 'family' && card.dataset.family !== state.value) return false;
    if (state.kind === 'tag' && (card.dataset.tags || '').split(' ').indexOf(state.value) === -1) return false;
    if (state.kind === 'market' && (card.dataset.markets || '').split(' ').indexOf(state.value) === -1) return false;
    if (state.q && card.dataset.name.indexOf(state.q) === -1) return false;
    return true;
  }

  // Would this card appear if that chip were the one pressed, with the search
  // as it stands? The number on the chip has to equal what pressing it shows.
  function matchesChip(card, chip) {
    var kind = chip.dataset.kind, value = chip.dataset.value;
    if (kind === 'platform' && card.dataset.platform !== value) return false;
    if (kind === 'family' && card.dataset.family !== value) return false;
    if (kind === 'tag' && (card.dataset.tags || '').split(' ').indexOf(value) === -1) return false;
    if (kind === 'market' && (card.dataset.markets || '').split(' ').indexOf(value) === -1) return false;
    if (state.q && card.dataset.name.indexOf(state.q) === -1) return false;
    return true;
  }

  // A filter shows every product that matches, the featured ones included,
  // and the strip steps aside so nothing is on screen twice. The ten featured
  // products also sit in their family grid, marked grid-pick, and only join
  // the results while a filter is running.
  function filtering() { return !(state.kind === 'all' && !state.q); }

  function countFor(chip) {
    var active = !(chip.dataset.kind === 'all' && !state.q);
    var n = 0;
    cards.forEach(function (card) {
      if (!matchesChip(card, chip)) return;
      if (card.classList.contains('pick')) { if (!active) n++; return; }
      if (card.classList.contains('grid-pick') && !active) return;
      n++;
    });
    return n;
  }

  function relabel() {
    chips.forEach(function (chip) {
      var n = chip.querySelector('.n');
      if (!n) return;
      setNum(n, countFor(chip));
    });
    // a family heading counts the cards on screen beneath it, so a search that
    // thins a family out does not leave the heading claiming the full total
    families.forEach(function (group) {
      var n = group.querySelector('.fam-count');
      if (!n) return;
      var shown = 0;
      Array.prototype.forEach.call(group.querySelectorAll('.card'), function (card) {
        if (card.style.display !== 'none') shown++;
      });
      setNum(n, shown);
    });
  }

  // the Arabic page isolates the digits in a bdi; keep that wrapper
  function setNum(el, v) {
    var bdi = el.querySelector('bdi');
    if (bdi) bdi.textContent = v; else el.textContent = v;
  }

  function apply() {
    var visible = 0;
    var active = filtering();
    cards.forEach(function (card) {
      if (card.classList.contains('pick')) return; // the strip has its own toggle
      var on = matches(card);
      if (on && card.classList.contains('grid-pick') && !active) on = false;
      card.style.display = on ? '' : 'none';
      if (on) visible++;
    });
    families.forEach(function (group) {
      var any = group.querySelectorAll('.card:not([style*="display: none"])').length > 0;
      group.style.display = any ? '' : 'none';
    });
    if (picks) {
      // the featured strip is an introduction, not a result: it steps aside
      // the moment the visitor filters or searches, so results start at the top
      picks.style.display = active ? 'none' : '';
    }
    if (empty) empty.classList.toggle('is-on', visible === 0);
    if (stats) stats.style.display = active ? 'none' : '';
    relabel();
  }

  chips.forEach(function (chip) {
    chip.addEventListener('click', function () {
      chips.forEach(function (c) { c.setAttribute('aria-pressed', 'false'); });
      chip.setAttribute('aria-pressed', 'true');
      state.kind = chip.dataset.kind;
      state.value = chip.dataset.value;
      apply();
    });
  });

  // deep link: ea/#family:gold, ea/#platform:MT5, ea/#market:gold
  function fromHash() {
    var h = (location.hash || '').replace('#', '');
    if (!h) return null;
    var parts = h.split(':');
    if (parts.length !== 2) return null;
    var chip = chips.filter(function (c) {
      return c.dataset.kind === parts[0] && c.dataset.value.toLowerCase() === parts[1].toLowerCase();
    })[0];
    return chip || null;
  }
  var initial = fromHash();
  if (initial) initial.click();
  window.addEventListener('hashchange', function () {
    var chip = fromHash();
    if (chip) chip.click();
  });

  if (search) {
    var timer;
    search.addEventListener('input', function () {
      clearTimeout(timer);
      timer = setTimeout(function () {
        state.q = search.value.trim().toLowerCase();
        apply();
      }, 90);
    });
  }

  // the rest state hides the featured products inside the family grids, so
  // nothing is on screen twice until a filter brings them into the results
  apply();
})();
