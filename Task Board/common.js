/* =====================================================================
   common.js: code shared by the student, facilitator and admin pages.
   It holds no page logic. Each page has its own file (student.js,
   facilitator.js, admin.js) and loads only what it needs.

   Contents
   1. Helpers and dates
   2. Theme switch, clock and the top bar
   3. Local database (used when the Claude database is not available)
   4. Passwords: hashing and sign-in lookups
   5. Start-up: finding the database and who is viewing
   ===================================================================== */
(function () {
  'use strict';
  var B = window.BTT = { pages: {} };


  /* ---------- 1. helpers and dates ---------- */
  var $ = B.$ = function (s, r) { return (r || document).querySelector(s); };
  B.str = function (v) { return typeof v === 'string' ? v : ''; };
  B.num = function (v) { return typeof v === 'number' && isFinite(v) ? v : 0; };
  var str = B.str, num = B.num;

  // Build a DOM element. All text goes in through textContent, so names and
  // descriptions typed by users can never be read as HTML.
  B.h = function h(tag, props) {
    var el = document.createElement(tag);
    if (props) {
      Object.keys(props).forEach(function (k) {
        var v = props[k];
        if (v === null || v === undefined || v === false) return;
        if (k === 'class') el.className = v;
        else if (k === 'text') el.textContent = v;
        else if (k.slice(0, 2) === 'on') el.addEventListener(k.slice(2), v);
        else el.setAttribute(k, v === true ? '' : String(v));
      });
    }
    for (var i = 2; i < arguments.length; i++) {
      var kid = arguments[i];
      if (kid === null || kid === undefined || kid === false) continue;
      el.append(kid);
    }
    return el;
  };
  var h = B.h;

  function pad(n) { return String(n).padStart(2, '0'); }
  B.iso = function (d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); };
  B.parseISO = function (s) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s || '');
    return m ? new Date(+m[1], +m[2] - 1, +m[3]) : null;
  };
  B.fmtDate = function (s) {
    var d = B.parseISO(s);
    return d ? d.toLocaleDateString(undefined, { day: '2-digit', month: 'short', year: 'numeric' }) : '';
  };
  B.fmtShort = function (s) {
    var d = B.parseISO(s);
    return d ? d.toLocaleDateString(undefined, { day: 'numeric', month: 'short' }) : '';
  };
  B.monthLabel = function (s) {
    var d = B.parseISO(s);
    return d ? d.toLocaleDateString(undefined, { month: 'long', year: 'numeric' }) : '';
  };
  B.dayDiff = function (s, now) {
    var d = B.parseISO(s), t = new Date(now);
    return Math.round((d - new Date(t.getFullYear(), t.getMonth(), t.getDate())) / 86400000);
  };
  B.addDays = function (d, n) { var x = new Date(d.getFullYear(), d.getMonth(), d.getDate()); x.setDate(x.getDate() + n); return x; };
  B.safeHref = function (u) { try { var x = new URL(u); return x.protocol === 'https:' ? x.href : ''; } catch (e) { return ''; } };
  B.cleanUrl = function (s) {
    if (s.length > 300) return '';
    try {
      var u = new URL(s);
      if (u.protocol !== 'https:' || u.hostname.indexOf('.') < 0) return '';
      return u.href;
    } catch (e) { return ''; }
  };

  // Tasks
  B.normTask = function (id, d) {
    d = d || {};
    var res = Array.isArray(d.resources) ? d.resources.map(function (r) { return { title: str(r && r.title), url: str(r && r.url) }; }) : [];
    return { id: id, cohortId: str(d.cohortId), course: str(d.course), title: str(d.title),
      instructor: str(d.instructor), issued: str(d.issued), due: str(d.due),
      description: str(d.description), resources: res, issuedBy: str(d.issuedBy), createdAt: num(d.createdAt) };
  };
  B.dueKey = function (t) { return B.parseISO(t.due) ? t.due : '9999-99-99'; };
  B.taskName = function (t) { return (t.course || 'Untitled course') + (t.title ? ' · ' + t.title : ''); };
  // Always chronological. "course" groups by course name first, then by date issued.
  B.sortTasks = function (list, how) {
    return list.slice().sort(function (x, y) {
      if (how === 'due') return B.dueKey(x).localeCompare(B.dueKey(y)) || x.issued.localeCompare(y.issued) || x.createdAt - y.createdAt;
      if (how === 'course') return x.course.localeCompare(y.course) || x.issued.localeCompare(y.issued) || x.createdAt - y.createdAt;
      return x.issued.localeCompare(y.issued) || B.dueKey(x).localeCompare(B.dueKey(y)) || x.createdAt - y.createdAt;
    });
  };
  B.groupLabel = function (t, how) {
    if (how === 'course') return t.course || 'Untitled course';
    if (how === 'due') return B.parseISO(t.due) ? B.monthLabel(t.due) : 'None issued';
    return B.monthLabel(t.issued) || 'No date';
  };
  B.dueStatus = function (t, now) {
    if (!B.parseISO(t.due)) return { k: 'none', text: 'Open' };
    var n = B.dayDiff(t.due, now);
    if (n < 0) return { k: 'over', text: 'Overdue ' + (-n) + 'd', n: n };
    if (n === 0) return { k: 'soon', text: 'Due today', n: n };
    if (n === 1) return { k: 'soon', text: 'Due tomorrow', n: n };
    if (n === 2) return { k: 'soon', text: 'In 2 days', n: n };
    return { k: 'up', text: 'In ' + n + ' days', n: n };
  };

  B.toast = function (msg) {
    var box = $('#toasts');
    var t = h('div', { class: 'toast', text: msg });
    box.append(t);
    while (box.children.length > 3) box.firstChild.remove();
    setTimeout(function () { t.remove(); }, 6500);
  };
  B.emptyBlock = function (title, text, btn) {
    return h('div', { class: 'empty' }, h('p', { class: 'e-title', text: title }), h('p', { class: 'sub', text: text }), btn || null);
  };
  B.showErr = function (el, text) { el.textContent = text; el.hidden = false; };

  /* ---------- 2. theme, clock, top bar ---------- */
  var root = document.documentElement;
  var sw = $('#themeSwitch');
  function applyTheme(t, save) {
    root.setAttribute('data-theme', t);
    sw.setAttribute('aria-checked', t === 'dark' ? 'true' : 'false');
    if (save) { try { localStorage.setItem('btt-theme', t); } catch (e) {} }
  }
  (function () {
    var saved = null;
    try { saved = localStorage.getItem('btt-theme'); } catch (e) {}
    var attr = root.getAttribute('data-theme');
    var sys = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    applyTheme((saved === 'dark' || saved === 'light') ? saved : ((attr === 'dark' || attr === 'light') ? attr : sys), false);
  })();
  sw.addEventListener('click', function () { applyTheme(sw.getAttribute('aria-checked') === 'true' ? 'light' : 'dark', true); });

  function tick() {
    var d = new Date();
    $('#clockD').textContent = d.toLocaleDateString(undefined, { weekday: 'short', day: 'numeric', month: 'short' }) + ' · ';
    $('#clockT').textContent = d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    $('#clock').setAttribute('datetime', d.toISOString());
  }
  tick(); setInterval(tick, 1000);
  function setBarH() { root.style.setProperty('--bar-h', $('#bar').offsetHeight + 'px'); }
  if (window.ResizeObserver) new ResizeObserver(setBarH).observe($('#bar'));
  setBarH();

  // What a page may do with the top bar.
  B.bar = {
    stats: function (o) {                        // o = { over, soon, all, next } or null to hide
      $('#barStats').hidden = !o; $('#barNext').hidden = !o;
      if (!o) return;
      $('#stOver').textContent = o.over; $('#stSoon').textContent = o.soon; $('#stAll').textContent = o.all;
      $('#barNext').textContent = o.next;
    },
    who: function (text) { var c = $('#whoChip'); c.hidden = !text; c.textContent = text || ''; $('#signOut').hidden = !text; },
    onSignOut: function (fn) { $('#signOut').onclick = fn; }
  };

  // Slow down guessing: after 5 wrong attempts the form waits 30 seconds, longer each time.
  // This only slows a person using this page. It cannot stop someone who skips the page.
  B.throttle = function () {
    var fails = 0, until = 0;
    return {
      wait: function () { var ms = until - Date.now(); return ms > 0 ? Math.ceil(ms / 1000) : 0; },
      fail: function () { fails++; if (fails >= 5) until = Date.now() + 30000 * Math.min(fails - 4, 6); },
      ok: function () { fails = 0; until = 0; }
    };
  };

  // "Stay logged in" lasts for this browser session only (sessionStorage clears when the tab closes).
  B.session = {
    get: function (k) { try { return JSON.parse(sessionStorage.getItem('btt-session-' + k) || 'null'); } catch (e) { return null; } },
    set: function (k, v) { try { sessionStorage.setItem('btt-session-' + k, JSON.stringify(v)); } catch (e) {} },
    clear: function (k) { try { sessionStorage.removeItem('btt-session-' + k); } catch (e) {} }
  };

  /* ---------- 3. local database ---------- */
  // With no Claude database (for example when you open the files from your
  // computer) data is kept in this browser's localStorage. It has the same
  // calls (doc, collection, where, limit, get, set, update, delete, add,
  // onSnapshot) as the real database, so page code does not care which it uses.
  // It enforces NO access rules. It is for trying the app out only.
  function makeLocalDb() {
    var KEY = 'btt-local-db', store = {}, subs = [];
    try { store = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { store = {}; }
    var clone = function (o) { return JSON.parse(JSON.stringify(o)); };
    var colOf = function (p) { return p.split('/').slice(0, -1).join('/'); };
    function save() { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) {} }
    function notify() { save(); subs.slice().forEach(function (f) { f(); }); }
    function later(fn) { return function () { setTimeout(fn, 0); }; }
    function snap(path) {
      var v = store[path];
      return { id: path.split('/').pop(), exists: v !== undefined, data: function () { return v ? clone(v) : undefined; },
        metadata: { fromCache: false, hasPendingWrites: false } };
    }
    function unsub(f) { return function () { var i = subs.indexOf(f); if (i >= 0) subs.splice(i, 1); }; }
    function docRef(path) {
      return {
        id: path.split('/').pop(), path: path,
        get: async function () { return snap(path); },
        set: async function (d) { store[path] = clone(d); notify(); },
        update: async function (d) { if (store[path] === undefined) throw { code: 'invalid_argument' }; store[path] = Object.assign({}, store[path], clone(d)); notify(); },
        delete: async function () { delete store[path]; notify(); },
        onSnapshot: function (cb) { var f = later(function () { cb(snap(path)); }); subs.push(f); f(); return unsub(f); }
      };
    }
    function matches(path, filters, lim) {
      var docs = Object.keys(store).filter(function (k) { return colOf(k) === path; }).map(snap);
      filters.forEach(function (f) { docs = docs.filter(function (d) { return (d.data() || {})[f[0]] === f[2]; }); });
      return lim ? docs.slice(0, lim) : docs;
    }
    function query(path, filters, lim) {
      return {
        where: function (field, op, val) { return query(path, filters.concat([[field, op, val]]), lim); },
        limit: function (n) { return query(path, filters, n); },
        get: async function () { var docs = matches(path, filters, lim); return { docs: docs, size: docs.length, empty: !docs.length, metadata: { fromCache: false } }; },
        onSnapshot: function (cb) {
          var prev = {};
          var f = later(function () {
            var docs = matches(path, filters, lim);
            var changes = docs.filter(function (d) { return !prev[d.id]; }).map(function (d) { return { type: 'added', doc: d }; });
            prev = {}; docs.forEach(function (d) { prev[d.id] = 1; });
            cb({ docs: docs, size: docs.length, empty: !docs.length, metadata: { fromCache: false }, docChanges: function () { return changes; } });
          });
          subs.push(f); f(); return unsub(f);
        }
      };
    }
    function colRef(path) {
      var q = query(path, [], 0);
      q.path = path;
      q.doc = function (id) { return docRef(path + '/' + (id || ('l' + Date.now().toString(36) + Math.random().toString(36).slice(2, 7)))); };
      q.add = async function (d) { var r = q.doc(); await r.set(d); return r; };
      return q;
    }
    window.addEventListener('storage', function (e) {
      if (e.key === KEY) { try { store = JSON.parse(e.newValue || '{}') || {}; } catch (x) {} subs.slice().forEach(function (f) { f(); }); }
    });
    return { doc: docRef, collection: colRef };
  }

  /* ---------- 4. passwords ---------- */
  // Passwords are never stored. Each account keeps a random salt and a
  // PBKDF2-SHA256 hash of the password. IDs and emails are stored in the sign-in
  // lists only as SHA-256 hashes, so the lists do not reveal them.
  var ITER = 120000;
  B.haveCrypto = !!(window.crypto && window.crypto.subtle);
  var enc = new TextEncoder();
  function toB64(buf) { var b = new Uint8Array(buf), s = ''; for (var i = 0; i < b.length; i++) s += String.fromCharCode(b[i]); return btoa(s); }
  function fromB64(s) { var r = atob(s), b = new Uint8Array(r.length); for (var i = 0; i < r.length; i++) b[i] = r.charCodeAt(i); return b; }
  async function sha256hex(s) {
    var d = new Uint8Array(await crypto.subtle.digest('SHA-256', enc.encode(s)));
    return Array.prototype.map.call(d, function (x) { return x.toString(16).padStart(2, '0'); }).join('');
  }
  var derive = B.derive = async function (pw, salt, iter) {
    var k = await crypto.subtle.importKey('raw', enc.encode(pw), 'PBKDF2', false, ['deriveBits']);
    return toB64(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: salt, iterations: iter }, k, 256));
  };
  B.makeSecret = async function (pw) {
    var salt = crypto.getRandomValues(new Uint8Array(16));
    return { salt: toB64(salt), iter: ITER, hash: await derive(pw, salt, ITER) };
  };
  B.checkSecret = async function (pw, acct) {
    var got = await derive(pw, fromB64(acct.salt), acct.iter || ITER), want = acct.hash || '', diff = got.length ^ want.length;
    for (var i = 0; i < got.length; i++) diff |= got.charCodeAt(i) ^ (want.charCodeAt(i) || 0);
    return diff === 0;
  };
  // Run the same amount of work when the account does not exist, so timing does not give it away.
  B.fakeCheck = function (pw) { return derive(pw, new Uint8Array(16), ITER); };
  // kind: s = student ID, e = student email, f = facilitator ID, a = admin name
  B.keyOf = function (kind, v) { return sha256hex(kind + ':' + v.trim().toLowerCase()); };

  // Student sign-in records are in "accounts". Facilitator and admin records are in "staff".
  B.findStudent = async function (db, ident) {
    var d;
    if (ident.indexOf('@') >= 0) {
      var ek = await B.keyOf('e', ident);
      var q = await db.collection('accounts').where('emailKey', '==', ek).limit(1).get();
      return q.empty ? null : Object.assign({ key: q.docs[0].id }, q.docs[0].data());
    }
    var sk = await B.keyOf('s', ident);
    d = await db.doc('accounts/' + sk).get();
    return d.exists ? Object.assign({ key: sk }, d.data()) : null;
  };
  B.findStaff = async function (db, kind, ident) {
    var k = await B.keyOf(kind, ident);
    var d = await db.doc('staff/' + k).get();
    return d.exists ? Object.assign({ key: k }, d.data()) : null;
  };

  /* ---------- 5. start-up ---------- */
  // Resolves who is looking at the page. Inside Claude the page gets the shared
  // database and the viewer's access level. With no Claude at all (files opened
  // from your computer) it uses local storage and treats you as the owner.
  B.boot = async function () {
    var ctx = { db: null, user: null, uid: null, canEdit: false, isOwner: false, canWrite: true, localMode: false, blocked: false };
    var c = window.claude, db = null, user = null;
    if (c && c.use) { var got = await Promise.all([c.use('db'), c.use('user')]); db = got[0]; user = got[1]; }
    if (!db || !user) {
      if (c && c.use) ctx.blocked = true;            // inside Claude but signed out: never fall back to local data
      else {
        ctx.localMode = true; db = makeLocalDb();
        user = { profiles: async function (ids) { var o = {}; ids.forEach(function (i) { o[i] = { id: i, name: '' }; }); return o; } };
      }
    }
    ctx.db = db; ctx.user = user;
    if (db && user && !ctx.localMode) {
      ctx.uid = await user.id();
      ctx.canEdit = await user.canEdit();
      ctx.isOwner = await user.isOwner();
      ctx.canWrite = (await user.can('data.write')) !== false;
    }
    if (ctx.localMode) { ctx.canEdit = true; ctx.isOwner = true; ctx.canWrite = true; }
    return ctx;
  };
})();
