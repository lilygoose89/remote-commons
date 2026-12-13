/* Remote Commons header: share (Web Share API, copy-link fallback) and menu enhancements.
   Menu open/close works without this file, via <details>. */
(function () {
  function canonicalUrl(btn) {
    return (
      (btn && btn.getAttribute('data-share-url')) ||
      (document.querySelector('link[rel="canonical"]') || {}).href ||
      location.href
    );
  }
  function shareTitle(btn) {
    return (btn && btn.getAttribute('data-share-title')) || document.title;
  }
  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text).then(function () { return true; }).catch(function () {
        return legacyCopy(text);
      });
    }
    return Promise.resolve(legacyCopy(text));
  }
  function legacyCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.left = '-9999px';
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    return ok;
  }
  function confirmCopied(btn) {
    var status = btn.querySelector('.share-status');
    var prev = btn.getAttribute('aria-label') || 'Share this page';
    btn.setAttribute('data-copied', 'true');
    btn.setAttribute('aria-label', 'Link copied');
    if (status) status.textContent = 'Link copied';
    window.setTimeout(function () {
      btn.removeAttribute('data-copied');
      btn.setAttribute('aria-label', prev);
      if (status) status.textContent = '';
    }, 1800);
  }
  document.addEventListener('click', function (ev) {
    var btn = ev.target.closest && ev.target.closest('[data-share]');
    if (!btn) return;
    ev.preventDefault();
    var url = canonicalUrl(btn);
    var title = shareTitle(btn);
    var payload = { title: title, url: url };
    if (typeof navigator.share === 'function') {
      navigator.share(payload).then(function () {}).catch(function (err) {
        if (err && err.name === 'AbortError') return;
        copyText(url).then(function (ok) { if (ok) confirmCopied(btn); });
      });
      return;
    }
    copyText(url).then(function (ok) { if (ok) confirmCopied(btn); });
  });

  function closeDetails(el, moveFocus) {
    if (el && el.hasAttribute('open')) {
      el.removeAttribute('open');
      if (moveFocus) {
        var sum = el.querySelector('summary');
        if (sum) sum.focus();
      }
    }
  }
  function syncExpanded(el) {
    var sum = el.querySelector('summary');
    if (sum) sum.setAttribute('aria-expanded', el.hasAttribute('open') ? 'true' : 'false');
  }
  document.querySelectorAll('details.nav-drop, details.nav-drawer').forEach(function (el) {
    syncExpanded(el);
    el.addEventListener('toggle', function () { syncExpanded(el); });
  });
  document.addEventListener('keydown', function (ev) {
    if (ev.key !== 'Escape') return;
    document.querySelectorAll('details.nav-drop[open]').forEach(function (el) { closeDetails(el, true); });
    document.querySelectorAll('details.nav-drawer[open]').forEach(function (el) { closeDetails(el, true); });
  });
  document.addEventListener('click', function (ev) {
    document.querySelectorAll('details.nav-drop[open], details.nav-drawer[open]').forEach(function (el) {
      if (!el.contains(ev.target)) closeDetails(el, false);
    });
  });


  /* Sticky header recolors from ink to parchment once the hero leaves the
     area below the 4rem bar. Without this file the header stays dark. */
  var header = document.querySelector('header.top');
  var hero = document.querySelector('main > .hero');
  if (header && hero && 'IntersectionObserver' in window) {
    var headerH = Math.round(header.getBoundingClientRect().height) || 64;
    var io = new IntersectionObserver(function (entries) {
      var entry = entries[0];
      if (!entry) return;
      header.classList.toggle('header--light', !entry.isIntersecting);
    }, { root: null, rootMargin: '-' + headerH + 'px 0px 0px 0px', threshold: 0 });
    io.observe(hero);
  }

  var DOWNLOAD_NOTE = 'Downloads open at launch. Enter your email then to get the PDF.';
  document.querySelectorAll('[data-download-note]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var note = document.getElementById('download-note');
      if (!note) return;
      note.hidden = false;
      note.textContent = DOWNLOAD_NOTE;
    });
  });

})();
