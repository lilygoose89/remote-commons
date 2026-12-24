/* Draft preview copy editor. Public Convex URL and public function names only. */
(function () {
  var CONVEX = 'https://calm-hare-950.convex.cloud';
  var bar = document.querySelector('.draft');
  var main = document.getElementById('main');
  if (!bar || !main) return;

  var editBtn = bar.querySelector('[data-copy-edit]');
  var saveBtn = bar.querySelector('[data-copy-save]');
  var cancelBtn = bar.querySelector('[data-copy-cancel]');
  var statusEl = bar.querySelector('[data-copy-status]');
  var form = bar.querySelector('[data-copy-form]');
  var nameInput = bar.querySelector('[data-copy-writer]');
  if (!editBtn || !saveBtn || !cancelBtn || !statusEl || !form || !nameInput) return;

  var editing = false;
  var touched = false;
  var beforeHtml = '';
  var beforeText = '';
  var locked = [];

  function pagePath() {
    var p = location.pathname || '/';
    var marker = '/remote-commons';
    var i = p.indexOf(marker);
    if (i >= 0) p = p.slice(i + marker.length) || '/';
    if (p.slice(-11) === '/index.html') p = p.slice(0, -10);
    if (p.slice(-5) === '.html') p = p.slice(0, -5);
    if (p.charAt(0) !== '/') p = '/' + p;
    if (p.length > 1 && p.slice(-1) !== '/') p += '/';
    return p;
  }

  function setStatus(text, isError) {
    statusEl.textContent = text || '';
    statusEl.classList.toggle('is-error', !!isError);
  }

  function snapshotText() {
    return (main.innerText || '').replace(/\u00a0/g, ' ').trim();
  }

  var LOCK = '.nci-app, table, form, button, input, select, textarea, svg, .cite-copy, .share, .nci-list, .grid.experts, .shelf, script, .cb, .ct-tiles, .ct-stages, dl.kv, .cite-wrap';
  var BLOCK = 'h1, h2, h3, h4, h5, h6, p, li, blockquote, figcaption, dt, dd, summary';

  // Copy that the build does not mark gets a stable key from its position among
  // the page's text blocks, so a saved edit can be put back on the next visit.
  function tagPlainCopy() {
    var blocks = main.querySelectorAll(BLOCK);
    for (var i = 0; i < blocks.length; i++) {
      var el = blocks[i];
      if (el.hasAttribute('data-copy') || el.closest('[data-copy]')) continue;
      if (el.closest(LOCK) || el.querySelector(LOCK)) continue;
      if (el.parentElement && el.parentElement.closest(BLOCK) && !el.parentElement.closest(LOCK)) continue;
      if (!(el.textContent || '').trim()) continue;
      el.setAttribute('data-copy', 'block:' + i);
    }
  }

  function collectUnits() {
    var units = [];
    main.querySelectorAll('[data-copy]').forEach(function (el) {
      units.push({
        key: el.getAttribute('data-copy') || '',
        html: el.innerHTML,
        text: (el.innerText || '').replace(/\u00a0/g, ' ').trim()
      });
    });
    var html = main.innerHTML;
    var re = /<!--copy:([^>]+)-->([\s\S]*?)<!--\/copy-->/g;
    var m;
    while ((m = re.exec(html))) {
      units.push({
        key: m[1],
        html: m[2],
        text: m[2].replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim()
      });
    }
    return units;
  }

  function lockChrome(on) {
    var sel = LOCK;
    if (on) {
      locked = [];
      main.querySelectorAll(sel).forEach(function (el) {
        locked.push([el, el.getAttribute('contenteditable')]);
        el.setAttribute('contenteditable', 'false');
      });
    } else {
      locked.forEach(function (pair) {
        if (pair[1] == null) pair[0].removeAttribute('contenteditable');
        else pair[0].setAttribute('contenteditable', pair[1]);
      });
      locked = [];
    }
  }

  function setEditing(on) {
    editing = on;
    document.body.classList.toggle('copy-editing', on);
    main.setAttribute('contenteditable', on ? 'true' : 'false');
    lockChrome(on);
    editBtn.hidden = on;
    saveBtn.hidden = !on;
    cancelBtn.hidden = !on;
    form.hidden = true;
    if (on) {
      beforeHtml = main.innerHTML;
      beforeText = snapshotText();
      setStatus('Editing this page. Save keeps a new version.');
      main.focus();
    } else {
      setStatus('');
    }
  }

  function convex(kind, path, args) {
    return fetch(CONVEX + '/api/' + kind, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ path: path, args: args, format: 'json' })
    }).then(function (r) {
      return r.json().then(function (j) {
        return { okHttp: r.ok, body: j };
      });
    });
  }

  editBtn.addEventListener('click', function () {
    touched = true;
    tagPlainCopy();
    setEditing(true);
  });

  cancelBtn.addEventListener('click', function () {
    if (editing) main.innerHTML = beforeHtml;
    setEditing(false);
  });

  saveBtn.addEventListener('click', function () {
    form.hidden = false;
    nameInput.focus();
    setStatus('Who wrote this?');
  });

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var writer = (nameInput.value || '').trim();
    if (!writer) {
      setStatus('Please add your name. Nothing was saved.', true);
      nameInput.focus();
      return;
    }
    var afterHtml = main.innerHTML;
    var htmlLimit = 300000;
    var args = {
      page: pagePath(),
      textBefore: beforeText,
      textAfter: snapshotText(),
      htmlBefore: beforeHtml.length <= htmlLimit ? beforeHtml : '',
      htmlAfter: afterHtml.length <= htmlLimit ? afterHtml : '',
      unitsAfter: collectUnits(),
      writer: writer,
      savedAt: new Date().toISOString()
    };
    saveBtn.disabled = true;
    setStatus('Saving…');
    convex('mutation', 'copy:save', args).then(function (res) {
      saveBtn.disabled = false;
      var j = res.body || {};
      if (j.status === 'success' && j.value) {
        setEditing(false);
        setStatus('Saved a new version.');
        return;
      }
      var msg = (j.errorMessage || '').replace(/^\[Request ID: [^\]]+\]\s*/, '');
      if (!msg || msg === 'Server Error') msg = 'Save failed. The version was not stored.';
      setStatus(msg, true);
    }).catch(function () {
      saveBtn.disabled = false;
      setStatus('Save failed. The version was not stored. The server could not be reached.', true);
    });
  });

  // Show the latest saved version of this page's copy, so a save changes what
  // the page shows without a rebuild. Only marked copy is replaced; data stays as built.
  function applySaved(units) {
    if (!units || !units.length) return;
    var byKey = {};
    main.querySelectorAll('[data-copy]').forEach(function (el) {
      byKey[el.getAttribute('data-copy')] = el;
    });
    units.forEach(function (u) {
      if (!u || !u.key || typeof u.html !== 'string') return;
      var el = byKey[u.key];
      if (el) {
        if (el.innerHTML !== u.html) el.innerHTML = u.html;
        return;
      }
      if (/<(script|link|style)\b/i.test(u.html)) return;
      var html = main.innerHTML;
      var open = '<!--copy:' + u.key + '-->';
      var close = '<!--/copy-->';
      var a = html.indexOf(open);
      if (a < 0) return;
      var b = html.indexOf(close, a + open.length);
      if (b < 0) return;
      var cur = html.slice(a + open.length, b);
      if (cur === u.html || /<(script|link|style)\b/i.test(cur)) return;
      main.innerHTML = html.slice(0, a + open.length) + u.html + html.slice(b);
    });
  }

  function loadSaved() {
    tagPlainCopy();
    convex('query', 'copy:latest', { page: pagePath() }).then(function (res) {
      var j = res.body || {};
      if (touched || editing) return;
      if (j.status === 'success' && j.value && j.value.unitsAfter) applySaved(j.value.unitsAfter);
    }).catch(function () {});
  }

  loadSaved();

  main.addEventListener('click', function (ev) {
    if (!editing) return;
    var a = ev.target.closest && ev.target.closest('a');
    if (a) ev.preventDefault();
  });
})();
