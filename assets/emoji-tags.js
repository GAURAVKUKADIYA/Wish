// Turn every emoji on the page into an <img class="emoji">, including ones added while the app runs.
(function () {
  if (!window.twemoji) return;
  var options = {
    base: 'https://s.w.org/images/core/emoji/17.0.2/', folder: 'svg', ext: '.svg', className: 'emoji',
    attributes: function () { return { role: 'img' }; }
  };
  var skip = 'script,style,textarea,input,option,svg';
  function parse(node) {
    var el = node.nodeType === 3 ? node.parentElement : node;
    if (el && el.nodeType === 1 && !el.closest(skip)) window.twemoji.parse(el, options);
  }
  var watch = { childList: true, subtree: true, characterData: true };
  var observer = new MutationObserver(function (changes) {
    observer.disconnect();
    changes.forEach(function (c) {
      if (c.type === 'characterData') parse(c.target);
      else c.addedNodes.forEach(parse);
    });
    observer.observe(document.body, watch);
  });
  parse(document.body);
  observer.observe(document.body, watch);
})();
