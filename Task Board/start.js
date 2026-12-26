/* start.js: runs last. Picks which page to run.
   - Separate files: each HTML file says which page it is (<body data-page="...">).
   - Single published file: the page is chosen by the address after the # sign.
     The two staff pages answer only to their random address. Anything else
     shows the student page, which does not link to them. */
(function () {
  'use strict';
  var B = window.BTT, page = document.body.getAttribute('data-page') || 'student';
  if (window.BTT_BUNDLE) {
    var hash = location.hash.slice(1);
    var RT = window.BTT_ROUTES || {};
    page = hash && hash === RT.facilitator ? 'facilitator' : hash && hash === RT.admin ? 'admin' : 'student';
    window.addEventListener('hashchange', function () { location.reload(); });
  }
  // Remove the markup of the pages that are not in use, so they cannot be reached from this one.
  ['student', 'facilitator', 'admin'].forEach(function (n) {
    var el = document.getElementById('page-' + n);
    if (el && n !== page) el.remove();
  });
  if (B.pages[page]) B.pages[page]();
})();
