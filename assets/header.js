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

  function closeDrawer(drawer) {
    if (drawer && drawer.hasAttribute('open')) {
      drawer.removeAttribute('open');
      var sum = drawer.querySelector('summary');
      if (sum) sum.focus();
    }
  }
  document.addEventListener('keydown', function (ev) {
    if (ev.key !== 'Escape') return;
    document.querySelectorAll('details.nav-drawer[open]').forEach(closeDrawer);
  });
  document.addEventListener('click', function (ev) {
    document.querySelectorAll('details.nav-drawer[open]').forEach(function (drawer) {
      if (!drawer.contains(ev.target)) closeDrawer(drawer);
    });
  });
})();
