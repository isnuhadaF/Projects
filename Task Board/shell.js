BTT.shell = (function () {
  'use strict';

  function init(root) {
    var nav = root.querySelector('.sidenav');
    var views = Array.from(root.querySelectorAll('[data-view]'));
    var buttons = Array.from(root.querySelectorAll('[data-go]'));

    function showView(name) {
      var known = views.some(function (view) { return view.dataset.view === name; });
      if (!known) { name = 'home'; }
      views.forEach(function (view) { view.hidden = view.dataset.view !== name; });
      buttons.forEach(function (btn) {
        if (btn.dataset.go === name) { btn.setAttribute('aria-current', 'page'); }
        else { btn.removeAttribute('aria-current'); }
      });
    }

    nav.addEventListener('click', function (event) {
      var btn = event.target.closest('[data-go]');
      if (!btn) { return; }
      location.hash = btn.dataset.go;
    });

    window.addEventListener('hashchange', function () { showView(location.hash.slice(1)); });
    showView(location.hash.slice(1));
  }

  return { init: init };
})();