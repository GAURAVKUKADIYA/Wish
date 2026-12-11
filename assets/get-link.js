// Final button: shows "Get Link", creates the link and copies it.
(function () {
  var BUTTONS = '#om-bday-generate-btn, #om-gf-preview-pay';
  var LINKS = '#om-bday-share-url-display, #om-gf-share-url';
  var LABEL = 'Get Link';

  function relabel() {
    document.querySelectorAll(BUTTONS).forEach(function (b) {
      if (b.textContent.trim() !== LABEL) b.textContent = LABEL;
    });
  }
  new MutationObserver(relabel).observe(document.body, { childList: true, subtree: true, characterData: true });
  relabel();

  function toast(text) {
    var t = document.createElement('div');
    t.textContent = text;
    t.style.cssText = 'position:fixed;left:50%;bottom:24px;transform:translateX(-50%);z-index:2147483647;' +
      'background:#222;color:#fff;padding:12px 20px;border-radius:99px;font:600 14px sans-serif';
    document.body.appendChild(t);
    setTimeout(function () { t.remove(); }, 3000);
  }
  function currentLink() {
    var el = document.querySelector(LINKS);
    var found = el && el.textContent.match(/(https?:\/\/)?[^\s]+\/s\/[a-z0-9]+/i);
    if (!found) return '';
    return found[1] ? found[0] : location.protocol + '//' + found[0];
  }
  function copy(link) {
    var fail = function () { toast('Link bani gai. "Copy the link" dabavo.'); };
    if (!navigator.clipboard) return fail();
    navigator.clipboard.writeText(link).then(function () { toast('Link copied ✓'); }, fail);
  }
  var timer;
  document.addEventListener('click', function (e) {
    if (!e.target.closest || !e.target.closest(BUTTONS)) return;
    var tries = 0;
    clearInterval(timer);
    timer = setInterval(function () {
      var link = currentLink();
      if (link) { clearInterval(timer); copy(link); }
      else if (++tries > 100) clearInterval(timer);
    }, 150);
  }, true);
})();
