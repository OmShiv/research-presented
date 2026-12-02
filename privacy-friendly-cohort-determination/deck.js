/* Slide deck runtime. Plain JavaScript, no dependencies, no network requests.
 * Audience view: index.html#/4. Presenter view: index.html?presenter#/4 (opened with P).
 * Script view: index.html?script, a readable document built from the same notes.
 * The two windows stay in sync through BroadcastChannel, with localStorage events and
 * window.postMessage as fallbacks.
 */
(function () {
  'use strict';

  var doc = document;
  var win = window;
  var body = doc.body;
  var params = new URLSearchParams(win.location.search);
  var isPresenter = params.has('presenter');
  var isScript = params.has('script');
  var printNotes = params.has('print-notes');

  var STAGE_W = 1600;
  var STAGE_H = 900;

  var stage = doc.getElementById('stage');
  var slidesRoot = doc.getElementById('slides');
  var slides = Array.prototype.slice.call(slidesRoot.children).filter(function (n) {
    return n.classList && n.classList.contains('slide');
  });
  var mainCount = slides.filter(function (s) { return !s.hasAttribute('data-backup'); }).length;
  var backupCount = slides.length - mainCount - 1; /* minus the divider */
  var progress = stage.querySelector('.progress');
  var progressBar = progress ? progress.querySelector('i') : null;
  var notesPanel = doc.getElementById('notes-panel');
  var announcer = doc.getElementById('announcer');
  var gotoBox = doc.getElementById('goto');
  var toastBox = doc.getElementById('toast');
  var helpOverlay = doc.getElementById('help');
  var overviewOverlay = doc.getElementById('overview');
  var ovGrid = doc.getElementById('ov-grid');

  var cur = -1;
  var eps = 3;
  var black = false;
  var digitBuffer = '';
  var digitTimer = null;
  var presenterWin = null;

  /* ---------- helpers ---------- */
  function clamp(i) { return Math.max(0, Math.min(slides.length - 1, i)); }
  function targetOf(i) { return parseInt(slides[i].getAttribute('data-time') || '0', 10) || 0; }
  function isBackup(i) { return slides[i].hasAttribute('data-backup'); }
  function titleOf(i) {
    var h = slides[i].querySelector('h1, h2');
    return h ? h.textContent.replace(/\s+/g, ' ').trim() : (slides[i].getAttribute('aria-label') || '');
  }
  function labelOf(i) {
    if (i < mainCount) return (i + 1) + ' / ' + mainCount;
    if (i === mainCount) return 'Backup';
    return 'Backup ' + (i - mainCount) + ' / ' + backupCount + ' \u00b7 slide ' + (i + 1);
  }
  function fmt(sec) {
    sec = Math.max(0, Math.round(sec));
    var m = Math.floor(sec / 60);
    var s = sec % 60;
    return m + ':' + (s < 10 ? '0' : '') + s;
  }
  function fmt2(sec) {
    sec = Math.max(0, Math.floor(sec));
    var m = Math.floor(sec / 60);
    var s = sec % 60;
    return (m < 10 ? '0' : '') + m + ':' + (s < 10 ? '0' : '') + s;
  }
  function toast(msg) {
    if (!toastBox) return;
    toastBox.textContent = msg;
    toastBox.classList.add('show');
    clearTimeout(toast.t);
    toast.t = setTimeout(function () { toastBox.classList.remove('show'); }, 2600);
  }
  function stripIds(node) {
    if (node.removeAttribute) node.removeAttribute('id');
    var all = node.querySelectorAll ? node.querySelectorAll('[id]') : [];
    for (var k = 0; k < all.length; k++) all[k].removeAttribute('id');
    return node;
  }
  function notesHtml(i) {
    var n = slides[i].querySelector('.notes');
    return n ? n.innerHTML : '';
  }

  /* ---------- per-slide footer ---------- */
  slides.forEach(function (s, i) {
    if (s.hasAttribute('data-nofooter')) return;
    var foot = doc.createElement('div');
    foot.className = 'slide-footer';
    foot.setAttribute('aria-hidden', 'true');
    var left = doc.createElement('span');
    left.textContent = 'Privacy-Friendly Cohort Determination · AISSA 2026';
    var right = doc.createElement('span');
    right.textContent = labelOf(i);
    foot.appendChild(left);
    foot.appendChild(right);
    s.appendChild(foot);
  });

  /* ---------- epsilon operating points (slide 7) ---------- */
  /* Full version, Table II: [keep probability p, capacity in bits, linkage advantage]. */
  var TABLE2 = {
    2: { 4: [0.71, 0.68, 0.28], 5: [0.65, 0.68, 0.25], 10: [0.45, 0.59, 0.14], 20: [0.28, 0.41, 0.06] },
    3: { 4: [0.87, 1.24, 0.51], 5: [0.83, 1.34, 0.50], 10: [0.69, 1.45, 0.39], 20: [0.51, 1.26, 0.23] },
    4: { 4: [0.95, 1.62, 0.65], 5: [0.93, 1.83, 0.67], 10: [0.86, 2.29, 0.64], 20: [0.74, 2.40, 0.50] }
  };
  function krr(e, C) {
    var x = Math.exp(e);
    var p = x / (x + C - 1);
    var q = (1 - p) / (C - 1);
    var h = -(p * Math.log2(p) + (C - 1) * q * Math.log2(q));
    return { p: p, q: q, cap: Math.log2(C) - h, adv: (p - q) * (p - q) * (1 - 1 / C) };
  }
  /* Compute every cell, compare it with Table II at two decimals, and fall back to the
     paper's value (with a console warning) if they ever differ. */
  var OP = {};
  var mismatches = [];
  [2, 3, 4].forEach(function (e) {
    OP[e] = { total: 0, rows: {} };
    [4, 5, 10, 20].forEach(function (C) {
      var k = krr(e, C);
      var paper = TABLE2[e][C];
      var vals = [k.p, k.cap, k.adv].map(function (v, j) {
        var r = Number(v.toFixed(2));
        if (Math.abs(r - paper[j]) > 1e-9) {
          mismatches.push('eps=' + e + ' C=' + C + ' col=' + j + ' computed=' + v.toFixed(4) + ' paper=' + paper[j]);
          return { v: paper[j], paper: true };
        }
        return { v: r, paper: false };
      });
      OP[e].rows[C] = vals;
      OP[e].total += k.cap;
    });
  });
  if (mismatches.length && win.console) console.warn('Operating points differ from Table II:', mismatches);
  win.__sifOperatingPoints = { mismatches: mismatches.slice(), totals: { 2: OP[2].total, 3: OP[3].total, 4: OP[4].total } };

  function renderEps() {
    var widgets = doc.querySelectorAll('[data-eps-widget]');
    for (var w = 0; w < widgets.length; w++) {
      var wd = widgets[w];
      var btns = wd.querySelectorAll('[data-eps]');
      for (var b = 0; b < btns.length; b++) {
        btns[b].setAttribute('aria-pressed', String(Number(btns[b].getAttribute('data-eps')) === eps));
      }
      var rows = wd.querySelectorAll('tbody tr[data-c]');
      for (var r = 0; r < rows.length; r++) {
        var C = Number(rows[r].getAttribute('data-c'));
        var v = OP[eps].rows[C];
        var bar = rows[r].querySelector('.bar i');
        var pv = rows[r].querySelector('.pval');
        var cap = rows[r].querySelector('.cap');
        var adv = rows[r].querySelector('.adv');
        if (bar) bar.style.width = Math.round(v[0].v * 100) + '%';
        if (pv) pv.textContent = v[0].v.toFixed(2);
        if (cap) cap.textContent = v[1].v.toFixed(2);
        if (adv) adv.textContent = v[2].v.toFixed(2);
      }
      var tot = wd.querySelector('.tot');
      if (tot) tot.textContent = '≈ ' + OP[eps].total.toFixed(1);
    }
  }
  function setEps(e, opts) {
    e = Number(e);
    if (!OP[e]) return;
    eps = e;
    renderEps();
    if (!(opts && opts.remote)) send({ type: 'state' });
  }
  doc.addEventListener('click', function (ev) {
    var btn = ev.target.closest ? ev.target.closest('[data-eps]') : null;
    if (!btn) return;
    setEps(btn.getAttribute('data-eps'));
    if (ev.detail > 0 && btn.blur) btn.blur(); /* mouse click: give keys back to the deck */
  });

  /* ---------- sync between audience and presenter windows ---------- */
  var CHANNEL = 'sif-aissa2026-deck';
  var myId = Math.random().toString(36).slice(2) + Date.now().toString(36);
  var seq = 0;
  var lastSeen = {};
  var bc = null;
  try {
    if ('BroadcastChannel' in win) {
      bc = new BroadcastChannel(CHANNEL);
      bc.onmessage = function (e) { receive(e.data); };
    }
  } catch (err) { bc = null; }

  function stateMsg() { return { type: 'state', index: cur, eps: eps, black: black }; }
  function send(msg) {
    if (msg.type === 'state') msg = stateMsg();
    msg.__sifDeck = true;
    msg.from = myId;
    msg.seq = ++seq;
    if (bc) { try { bc.postMessage(msg); } catch (e1) { /* ignore */ } }
    try { win.localStorage.setItem(CHANNEL, JSON.stringify(msg)); } catch (e2) { /* storage may be blocked */ }
    try { if (presenterWin && !presenterWin.closed) presenterWin.postMessage(msg, '*'); } catch (e3) { /* ignore */ }
    try { if (win.opener && !win.opener.closed) win.opener.postMessage(msg, '*'); } catch (e4) { /* ignore */ }
  }
  function receive(m) {
    if (isScript || !m || !m.__sifDeck || m.from === myId) return;
    if (lastSeen[m.from] && m.seq <= lastSeen[m.from]) return; /* duplicate from another channel */
    lastSeen[m.from] = m.seq;
    if (m.type === 'hello') { if (isPresenter) send({ type: 'state' }); return; } /* the presenter is the reference */
    if (m.type === 'state') {
      if (typeof m.eps === 'number' && m.eps !== eps) setEps(m.eps, { remote: true });
      if (typeof m.black === 'boolean' && m.black !== black) setBlack(m.black, { remote: true });
      if (typeof m.index === 'number' && m.index !== cur) goto(m.index, { remote: true });
    }
  }
  win.addEventListener('storage', function (e) {
    if (e.key !== CHANNEL || !e.newValue) return;
    try { receive(JSON.parse(e.newValue)); } catch (err) { /* ignore */ }
  });
  win.addEventListener('message', function (e) {
    if (e.source && (e.source === win.opener || e.source === presenterWin)) receive(e.data);
  });

  /* ---------- navigation ---------- */
  function goto(i, opts) {
    opts = opts || {};
    i = clamp(i);
    if (i === cur && !opts.force) return;
    var prev = cur;
    cur = i;
    slides.forEach(function (s, k) {
      var on = k === i;
      s.classList.toggle('active', on);
      s.setAttribute('aria-hidden', on ? 'false' : 'true');
      s.inert = !on;
    });
    if (progressBar) {
      var frac = i < mainCount ? (i + 1) / mainCount : 1;
      progressBar.style.width = (frac * 100).toFixed(2) + '%';
      progress.classList.toggle('backup', i >= mainCount);
    }
    try { win.history.replaceState(null, '', '#/' + (i + 1)); } catch (e) { /* some browsers refuse this for local files */ }
    if (prev !== -1 && announcer) {
      announcer.textContent = (i < mainCount ? 'Slide ' + (i + 1) + ' of ' + mainCount : labelOf(i)) + ': ' + titleOf(i);
    }
    updateNotesPanel();
    if (isPresenter) presenterUpdate(prev !== i);
    markOverview();
    if (!opts.remote) send({ type: 'state' });
  }
  function next() { goto(cur + 1); }
  function prev() { goto(cur - 1); }

  function indexFromHash() {
    var m = /^#\/?(\d+)/.exec(win.location.hash || '');
    return m ? clamp(parseInt(m[1], 10) - 1) : 0;
  }
  win.addEventListener('hashchange', function () { if (!isScript) goto(indexFromHash()); });

  /* ---------- scaling (audience view) ---------- */
  function layout() {
    if (isPresenter) { presenterLayout(); return; }
    var vp = doc.getElementById('viewport');
    var w = vp.clientWidth;
    var h = vp.clientHeight;
    var s = Math.min(w / STAGE_W, h / STAGE_H);
    var x = (w - STAGE_W * s) / 2;
    var y = (h - STAGE_H * s) / 2;
    stage.style.transform = 'translate(' + x.toFixed(2) + 'px,' + y.toFixed(2) + 'px) scale(' + s.toFixed(5) + ')';
  }
  win.addEventListener('resize', layout);

  /* ---------- notes panel (N) ---------- */
  function updateNotesPanel() {
    if (!notesPanel || isPresenter) return;
    var t = targetOf(cur);
    notesPanel.innerHTML = '<h2>Notes · ' + labelOf(cur) + (t ? ' · target ' + fmt(t) : '') + '</h2>' + notesHtml(cur);
  }
  function toggleNotes() {
    if (isPresenter) return;
    body.classList.toggle('notes-open');
    updateNotesPanel();
    layout();
  }

  /* ---------- black screen (B or .) ---------- */
  function setBlack(on, opts) {
    black = !!on;
    body.classList.toggle(isPresenter ? 'black-remote' : 'black', black);
    if (!(opts && opts.remote)) send({ type: 'state' });
  }

  /* ---------- fullscreen (F) ---------- */
  function toggleFullscreen() {
    try {
      if (!doc.fullscreenElement) {
        if (doc.documentElement.requestFullscreen) doc.documentElement.requestFullscreen();
      } else if (doc.exitFullscreen) {
        doc.exitFullscreen();
      }
    } catch (e) { /* not allowed here */ }
  }

  /* ---------- overlays: help (?) and overview (O) ---------- */
  var lastFocus = null;
  function openOverlay(el) {
    closeOverlays();
    lastFocus = doc.activeElement;
    el.classList.add('open');
    var focusEl = el.querySelector('.ov-tile.current') || el.querySelector('[data-close]');
    if (focusEl) focusEl.focus();
  }
  function closeOverlays() {
    var any = false;
    [helpOverlay, overviewOverlay].forEach(function (el) {
      if (el && el.classList.contains('open')) { el.classList.remove('open'); any = true; }
    });
    if (any && lastFocus && lastFocus.focus) { try { lastFocus.focus(); } catch (e) { /* ignore */ } }
    return any;
  }
  function overlayOpen() {
    return (helpOverlay && helpOverlay.classList.contains('open')) ||
      (overviewOverlay && overviewOverlay.classList.contains('open'));
  }
  function toggleHelp() {
    if (helpOverlay.classList.contains('open')) closeOverlays(); else openOverlay(helpOverlay);
  }
  var overviewBuilt = false;
  function buildOverview() {
    if (overviewBuilt) return;
    overviewBuilt = true;
    slides.forEach(function (s, i) {
      var tile = doc.createElement('button');
      tile.type = 'button';
      tile.className = 'ov-tile';
      tile.setAttribute('data-index', String(i));
      tile.setAttribute('aria-label', labelOf(i) + ': ' + titleOf(i));
      var thumb = doc.createElement('div');
      thumb.className = 'ov-thumb';
      thumb.setAttribute('aria-hidden', 'true');
      var scaler = doc.createElement('div');
      scaler.className = 'scaler';
      var clone = stripIds(s.cloneNode(true));
      clone.classList.add('active');
      clone.removeAttribute('aria-hidden');
      clone.inert = true;
      scaler.appendChild(clone);
      thumb.appendChild(scaler);
      var cap = doc.createElement('span');
      cap.className = 'ov-cap';
      cap.textContent = labelOf(i) + ' · ' + (s.getAttribute('aria-label') || '');
      tile.appendChild(thumb);
      tile.appendChild(cap);
      tile.addEventListener('click', function () { closeOverlays(); goto(i); });
      ovGrid.appendChild(tile);
    });
  }
  function scaleOverview() {
    var thumbs = ovGrid.querySelectorAll('.ov-thumb');
    for (var k = 0; k < thumbs.length; k++) {
      var sc = thumbs[k].querySelector('.scaler');
      sc.style.transform = 'scale(' + (thumbs[k].clientWidth / STAGE_W).toFixed(5) + ')';
    }
  }
  function markOverview() {
    if (!overviewBuilt) return;
    var tiles = ovGrid.querySelectorAll('.ov-tile');
    for (var k = 0; k < tiles.length; k++) tiles[k].classList.toggle('current', k === cur);
  }
  function toggleOverview() {
    if (overviewOverlay.classList.contains('open')) { closeOverlays(); return; }
    buildOverview();
    renderEps();
    markOverview();
    openOverlay(overviewOverlay);
    scaleOverview();
  }
  win.addEventListener('resize', function () { if (overviewBuilt) scaleOverview(); });
  doc.addEventListener('click', function (e) {
    var c = e.target.closest ? e.target.closest('[data-close]') : null;
    if (c) closeOverlays();
  });

  /* ---------- presenter window (P) ---------- */
  function openPresenter() {
    if (isPresenter) return;
    var base = win.location.href.split('#')[0].split('?')[0];
    var url = base + '?presenter#/' + (cur + 1);
    try {
      presenterWin = win.open(url, 'sif-deck-presenter', 'popup=yes,width=1400,height=880');
    } catch (e) { presenterWin = null; }
    if (!presenterWin) toast('Allow pop-ups for this page to open the presenter window');
  }

  /* ---------- go to slide by number ---------- */
  function showGoto() {
    gotoBox.textContent = 'Go to slide ' + digitBuffer + ' (Enter)';
    gotoBox.classList.add('show');
    clearTimeout(digitTimer);
    digitTimer = setTimeout(clearGoto, 3000);
  }
  function clearGoto() {
    digitBuffer = '';
    gotoBox.classList.remove('show');
  }

  /* ---------- keyboard ---------- */
  doc.addEventListener('keydown', function (e) {
    if (isScript || e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey) return;
    var t = e.target;
    var tag = t && t.tagName;
    if (t && (t.isContentEditable || tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT')) return;
    var k = e.key;
    var onButton = tag === 'BUTTON';

    if (overlayOpen()) {
      if (k === 'Escape' || (k === '?' && helpOverlay.classList.contains('open')) ||
          ((k === 'o' || k === 'O') && overviewOverlay.classList.contains('open'))) {
        closeOverlays();
        e.preventDefault();
        return;
      }
      if (overviewOverlay.classList.contains('open') && (k === 'ArrowRight' || k === 'ArrowLeft' ||
          k === 'ArrowDown' || k === 'ArrowUp')) {
        var tiles = Array.prototype.slice.call(ovGrid.querySelectorAll('.ov-tile'));
        var at = tiles.indexOf(doc.activeElement);
        if (at < 0) at = cur;
        var cols = Math.max(1, Math.round(ovGrid.clientWidth / (tiles[0].clientWidth + 22)));
        var step = k === 'ArrowRight' ? 1 : k === 'ArrowLeft' ? -1 : k === 'ArrowDown' ? cols : -cols;
        var nx = Math.max(0, Math.min(tiles.length - 1, at + step));
        tiles[nx].focus();
        e.preventDefault();
      }
      return;
    }

    if (/^[0-9]$/.test(k)) {
      digitBuffer = (digitBuffer + k).slice(-3);
      showGoto();
      e.preventDefault();
      return;
    }
    if (k === 'Enter' && digitBuffer) {
      var n = parseInt(digitBuffer, 10);
      clearGoto();
      if (n >= 1) goto(n - 1);
      e.preventDefault();
      return;
    }
    if (onButton && (k === ' ' || k === 'Enter')) return; /* let the focused button act */

    switch (k) {
      case 'ArrowRight': case 'ArrowDown': case 'PageDown': next(); break;
      case 'ArrowLeft': case 'ArrowUp': case 'PageUp': case 'Backspace': prev(); break;
      case ' ': case 'Spacebar': if (e.shiftKey) prev(); else next(); break;
      case 'Home': goto(0); break;
      case 'End': goto(slides.length - 1); break;
      case 'n': case 'N': toggleNotes(); break;
      case 'p': case 'P': openPresenter(); break;
      case 'o': case 'O': toggleOverview(); break;
      case 'f': case 'F': toggleFullscreen(); break;
      case 'b': case 'B': case '.': setBlack(!black); break;
      case '?': toggleHelp(); break;
      case '+': case '=': if (isPresenter) notesFont(2); else return; break;
      case '-': case '_': if (isPresenter) notesFont(-2); else return; break;
      case 'Escape':
        if (digitBuffer) clearGoto();
        else if (black) setBlack(false);
        else return;
        break;
      default: return;
    }
    e.preventDefault();
  });

  /* ---------- click areas and touch ---------- */
  var zPrev = stage.querySelector('.nav-zone.prev');
  var zNext = stage.querySelector('.nav-zone.next');
  if (zPrev) zPrev.addEventListener('click', function (e) { prev(); if (e.detail > 0) zPrev.blur(); });
  if (zNext) zNext.addEventListener('click', function (e) { next(); if (e.detail > 0) zNext.blur(); });
  var tStart = null;
  stage.addEventListener('touchstart', function (e) {
    if (e.touches.length !== 1) { tStart = null; return; }
    tStart = { x: e.touches[0].clientX, y: e.touches[0].clientY };
  }, { passive: true });
  stage.addEventListener('touchend', function (e) {
    if (!tStart || !e.changedTouches.length) return;
    var dx = e.changedTouches[0].clientX - tStart.x;
    var dy = e.changedTouches[0].clientY - tStart.y;
    tStart = null;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.3) { if (dx < 0) next(); else prev(); }
  }, { passive: true });

  /* ---------- presenter view ---------- */
  var pv = null;
  var nextStage = null;
  var timer = { start: Date.now(), paused: false, pausedAt: 0, slideStart: Date.now(), slidePausedMs: 0 };
  var notesSize = 27;

  function el(tag, cls, html) {
    var n = doc.createElement(tag);
    if (cls) n.className = cls;
    if (html != null) n.innerHTML = html;
    return n;
  }
  function buildPresenter() {
    body.classList.add('presenter');
    doc.title = 'Presenter: ' + doc.title;
    try {
      var saved = JSON.parse(win.sessionStorage.getItem('sif-deck-timer') || 'null');
      if (saved && typeof saved.start === 'number') { timer.start = saved.start; }
      var fs = parseInt(win.sessionStorage.getItem('sif-deck-notes-size') || '', 10);
      if (fs >= 16 && fs <= 48) notesSize = fs;
    } catch (e) { /* storage blocked */ }

    pv = el('div', 'pv');
    pv.innerHTML =
      '<header class="pv-bar">' +
        '<span class="num" data-pv="num"></span>' +
        '<span class="ttl" data-pv="ttl"></span>' +
        '<span class="tm"><small>Elapsed</small><b data-pv="elapsed">00:00</b></span>' +
        '<span class="tm"><small>This slide / target</small><b data-pv="slide">0:00</b></span>' +
        '<span class="tm"><small>Plan at end of slide</small><b data-pv="plan">0:00</b></span>' +
        '<span class="blk">Audience screen is black</span>' +
        '<span class="btns">' +
          '<button type="button" data-act="pause">Pause</button>' +
          '<button type="button" data-act="reset">Reset</button>' +
          '<button type="button" data-act="black">Black</button>' +
          '<button type="button" data-act="script">Script</button>' +
          '<button type="button" data-act="smaller" aria-label="Smaller notes">A−</button>' +
          '<button type="button" data-act="bigger" aria-label="Larger notes">A+</button>' +
          '<button type="button" data-act="prev" aria-label="Previous slide">←</button>' +
          '<button type="button" data-act="next" aria-label="Next slide">→</button>' +
        '</span>' +
      '</header>' +
      '<section class="pv-cur" aria-label="Current slide"><p class="pv-label">Current</p><div class="pv-frame" data-pv="curframe"></div></section>' +
      '<section class="pv-next" aria-label="Next slide"><p class="pv-label" data-pv="nextlabel">Next</p><div class="pv-frame" data-pv="nextframe"></div></section>' +
      '<section class="pv-notes" data-pv="notes" aria-label="Speaker notes" tabindex="0"></section>';
    body.appendChild(pv);

    /* the real stage becomes the current-slide view; a clone shows the next slide */
    q('curframe').appendChild(stage);
    nextStage = stripIds(stage.cloneNode(true));
    nextStage.inert = true;
    nextStage.setAttribute('aria-hidden', 'true');
    var nz = nextStage.querySelectorAll('.nav-zone, .progress');
    for (var k = 0; k < nz.length; k++) nz[k].parentNode.removeChild(nz[k]);
    q('nextframe').appendChild(nextStage);
    var endNote = el('div', 'end', 'End of slides');
    endNote.style.display = 'none';
    q('nextframe').appendChild(endNote);

    pv.querySelector('.btns').addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      var act = b.getAttribute('data-act');
      if (act === 'pause') togglePause(b);
      else if (act === 'reset') resetTimer();
      else if (act === 'black') setBlack(!black);
      else if (act === 'script') openScript();
      else if (act === 'smaller') notesFont(-2);
      else if (act === 'bigger') notesFont(2);
      else if (act === 'prev') prev();
      else if (act === 'next') next();
      if (e.detail > 0) b.blur();
    });
    notesFont(0);
    setInterval(tick, 250);
    if ('ResizeObserver' in win) new ResizeObserver(presenterLayout).observe(pv);
  }
  function q(name) { return pv.querySelector('[data-pv="' + name + '"]'); }
  function notesFont(d) {
    notesSize = Math.max(16, Math.min(48, notesSize + d));
    var n = q('notes');
    if (n) n.style.fontSize = notesSize + 'px';
    try { win.sessionStorage.setItem('sif-deck-notes-size', String(notesSize)); } catch (e) { /* ignore */ }
  }
  function fitFrame(frame, st, maxW, maxH) {
    var s = Math.min(maxW / STAGE_W, maxH / STAGE_H);
    frame.style.width = (STAGE_W * s) + 'px';
    frame.style.height = (STAGE_H * s) + 'px';
    st.style.transform = 'scale(' + s.toFixed(5) + ')';
  }
  function presenterLayout() {
    if (!pv) return;
    var c = pv.querySelector('.pv-cur');
    var n = pv.querySelector('.pv-next');
    var lab = 22;
    fitFrame(q('curframe'), stage, c.clientWidth, Math.max(60, c.clientHeight - lab));
    fitFrame(q('nextframe'), nextStage, n.clientWidth * 0.8, Math.max(40, n.clientHeight - lab));
  }
  function presenterUpdate(changed) {
    if (!pv) return;
    var nx = cur + 1 < slides.length ? cur + 1 : -1;
    var ns = nextStage.querySelectorAll('.slide');
    for (var k = 0; k < ns.length; k++) ns[k].classList.toggle('active', k === nx);
    var endNote = q('nextframe').querySelector('.end');
    endNote.style.display = nx === -1 ? 'grid' : 'none';
    q('nextlabel').textContent = nx === -1 ? 'Next: end' : 'Next: ' + labelOf(nx) + ' · ' + (slides[nx].getAttribute('aria-label') || '');
    q('num').textContent = labelOf(cur);
    q('ttl').textContent = titleOf(cur);
    var t = targetOf(cur);
    var notes = q('notes');
    notes.innerHTML = '<div class="tgt">' + labelOf(cur) + (t ? ' · target ' + fmt(t) : ' · backup, untimed') + '</div>' + notesHtml(cur);
    notes.scrollTop = 0;
    if (changed) { timer.slideStart = Date.now(); timer.slidePausedMs = 0; }
    tick();
  }
  function now() { return timer.paused ? timer.pausedAt : Date.now(); }
  function tick() {
    if (!pv || cur < 0) return;
    var el1 = (now() - timer.start) / 1000;
    var sl = (now() - timer.slideStart) / 1000;
    var t = targetOf(cur);
    var plan = 0;
    for (var k = 0; k <= cur && k < mainCount; k++) plan += targetOf(k);
    var be = q('elapsed');
    be.textContent = fmt2(el1);
    var bs = q('slide');
    bs.textContent = fmt(sl) + (t ? ' / ' + fmt(t) : '');
    bs.classList.toggle('over', !!t && sl > t);
    var bp = q('plan');
    bp.textContent = cur < mainCount ? fmt(plan) : 'backup';
    bp.classList.toggle('over', cur < mainCount && el1 > plan);
    bp.classList.toggle('ok', cur < mainCount && el1 <= plan);
  }
  function togglePause(btn) {
    if (!timer.paused) {
      timer.paused = true;
      timer.pausedAt = Date.now();
      if (btn) btn.textContent = 'Resume';
    } else {
      var d = Date.now() - timer.pausedAt;
      timer.start += d;
      timer.slideStart += d;
      timer.paused = false;
      if (btn) btn.textContent = 'Pause';
    }
    saveTimer();
    tick();
  }
  function resetTimer() {
    timer.start = Date.now();
    timer.slideStart = Date.now();
    if (timer.paused) timer.pausedAt = Date.now();
    saveTimer();
    tick();
  }
  function saveTimer() {
    try { win.sessionStorage.setItem('sif-deck-timer', JSON.stringify({ start: timer.start })); } catch (e) { /* ignore */ }
  }

  function openScript() {
    var base = win.location.href.split('#')[0].split('?')[0];
    try { win.open(base + '?script#script-' + (cur + 1), '_blank', 'noopener'); } catch (e) { /* pop-up blocked */ }
  }

  /* ---------- script view (?script) ---------- */
  function spokenWords(html) {
    var box = doc.createElement('div');
    box.innerHTML = html;
    var drop = box.querySelectorAll('.anchor, .cue');
    for (var k = 0; k < drop.length; k++) drop[k].parentNode.removeChild(drop[k]);
    var t = (box.textContent || '').trim();
    return t ? t.split(/\s+/).length : 0;
  }
  function buildScript() {
    doc.documentElement.classList.add('script-mode');
    doc.title = 'Speaker script: Privacy-Friendly Cohort Determination (AISSA 2026)';
    var host = doc.getElementById('script-doc');
    host.hidden = false;
    var words = 0;
    var total = 0;
    for (var k = 0; k < mainCount; k++) { words += spokenWords(notesHtml(k)); total += targetOf(k); }
    host.appendChild(el('header', null,
      '<div class="kick">AISSA 2026 \u00b7 speaker script</div>' +
      '<h1>Privacy-Friendly Cohort Determination</h1>' +
      '<p>' + mainCount + ' main slides, ' + words.toLocaleString('en-US') + ' spoken words, planned at ' + fmt(total) +
      ' (about 145 words a minute). Backup slides follow at the end. The words are the same as the presenter window\'s notes.</p>' +
      '<div class="legend"><span><span class="cue">[in brackets]</span>: an action, not words to say</span>' +
      '<span><b>bold</b>: stress it</span><span>Shaded line: if you lose your place, say it and move on</span></div>'));
    var cum = 0;
    slides.forEach(function (s, i) {
      if (i === mainCount) host.appendChild(el('h2', 'part', 'Backup slides, only if asked'));
      var t = targetOf(i);
      var backup = i >= mainCount;
      if (!backup) cum += t;
      var blk = el('section', 'sblock' + (backup ? ' backup' : ''));
      blk.id = 'script-' + (i + 1);
      var head = el('div', 'shead');
      head.appendChild(el('span', 'snum', backup ? labelOf(i) : 'Slide ' + (i + 1) + ' of ' + mainCount));
      var h = el('h3');
      h.textContent = titleOf(i);
      head.appendChild(h);
      blk.appendChild(head);
      var grid = el('div', 'sgrid');
      var thumb = el('div', 'sthumb');
      thumb.setAttribute('aria-hidden', 'true');
      var scaler = el('div', 'scaler');
      var clone = stripIds(s.cloneNode(true));
      clone.classList.add('active');
      clone.removeAttribute('aria-hidden');
      clone.inert = true;
      scaler.appendChild(clone);
      thumb.appendChild(scaler);
      grid.appendChild(thumb);
      var side = el('div', 'sside');
      side.appendChild(el('p', 'stime', backup ? 'Backup, untimed' :
        '<b>' + fmt(t) + '</b>, ends at <b>' + fmt(cum) + '</b>'));
      var text = el('div', 'stext', notesHtml(i));
      var anchor = text.querySelector('.anchor');
      if (anchor) side.appendChild(anchor);
      grid.appendChild(side);
      blk.appendChild(grid);
      blk.appendChild(text);
      host.appendChild(blk);
    });
    if (win.location.hash) {
      var target = doc.getElementById(win.location.hash.slice(1));
      if (target) target.scrollIntoView();
    }
  }

  /* ---------- print with notes (?print-notes) ---------- */
  function buildPrintPages() {
    var host = doc.getElementById('print-pages');
    if (!host) return;
    doc.documentElement.classList.add('print-notes-mode');
    slides.forEach(function (s, i) {
      var page = el('div', 'print-page');
      var thumb = el('div', 'pthumb');
      var scaler = el('div', 'scaler');
      var clone = stripIds(s.cloneNode(true));
      clone.classList.add('active');
      scaler.appendChild(clone);
      thumb.appendChild(scaler);
      var t = targetOf(i);
      var notes = el('div', 'pnotes', '<h3>' + labelOf(i) + (t ? ' · ' + fmt(t) : '') + '</h3>' + notesHtml(i));
      page.appendChild(thumb);
      page.appendChild(notes);
      host.appendChild(page);
    });
  }

  /* ---------- start ---------- */
  body.classList.add('no-anim');
  renderEps();
  if (isScript) { buildScript(); return; }
  if (isPresenter) buildPresenter();
  if (printNotes) buildPrintPages();
  layout();
  goto(indexFromHash(), { force: true, remote: true });
  if (isPresenter) { presenterLayout(); saveTimer(); }
  requestAnimationFrame(function () {
    requestAnimationFrame(function () { body.classList.remove('no-anim'); });
  });
  send({ type: 'hello' });
})();
