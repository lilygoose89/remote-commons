/* Remote Commons citations: click-to-copy on .cite-wrap.
   Without this file the citation stays ordinary selectable text. */
(function () {
  function selectText(el) {
    var range = document.createRange();
    range.selectNodeContents(el);
    var sel = window.getSelection();
    sel.removeAllRanges();
    sel.addRange(range);
  }
  function copyPlain(text, textEl) {
    function fallback() {
      if (textEl) selectText(textEl);
      var ok = false;
      try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
      return ok;
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text).then(function () { return true; }).catch(function () {
        return fallback();
      });
    }
    return Promise.resolve(fallback());
  }
  function confirmCopied(btn) {
    if (!btn) return;
    var status = btn.querySelector('.cite-status');
    btn.setAttribute('data-copied', 'true');
    if (status) status.textContent = 'Copied';
    window.clearTimeout(btn._citeTimer);
    btn._citeTimer = window.setTimeout(function () {
      btn.removeAttribute('data-copied');
      if (status) status.textContent = '';
    }, 1800);
  }
  document.querySelectorAll('.cite-wrap').forEach(function (wrap) {
    var btn = wrap.querySelector('.cite-copy');
    var textEl = wrap.querySelector('.cite');
    var plain = wrap.getAttribute('data-cite') || (textEl && textEl.textContent) || '';
    wrap.classList.add('is-enhanced');
    var dragging = false;
    wrap.addEventListener('mousedown', function () { dragging = false; });
    wrap.addEventListener('mousemove', function (ev) { if (ev.buttons) dragging = true; });
    if (btn) {
      btn.addEventListener('click', function (ev) {
        ev.preventDefault();
        ev.stopPropagation();
        copyPlain(plain, textEl).then(function (ok) { if (ok) confirmCopied(btn); });
      });
    }
    wrap.addEventListener('click', function (ev) {
      if (dragging) return;
      var sel = window.getSelection();
      if (sel && sel.toString() && textEl && textEl.contains(sel.anchorNode)) return;
      ev.preventDefault();
      copyPlain(plain, textEl).then(function (ok) { if (ok) confirmCopied(btn); });
    });
  });
})();
